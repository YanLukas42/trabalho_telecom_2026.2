"""Testes do faturamento por escola (fixed vs usage), chave Gemini por tenant, suspensão e CLI."""

import io
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException, UploadFile
from fastapi.routing import APIRoute
from starlette.requests import Request

from telecom.accounts.billing import (
    BillingInactiveError,
    TenantKeyMissingError,
    resolve_tenant_gemini_key,
    validate_billing_config,
)
from telecom.accounts.models import Principal, Tenant, User
from telecom.diarization.pipeline import DiarizationOutputs
from telecom.lessons.materials import LessonMaterials, validated_materials
from telecom.storage.db import MIGRATIONS, Database
from telecom.storage.repositories import SessionRepository, UsageRepository, UserRepository
from telecom.web.app import create_app
from telecom.web.auth import AuthManager
from telecom.web.jobs import JobOptions, JobService
from telecom.web.schemas import LessonRequestBody, ParticipantBody
from tests.test_web_jobs import ImmediateExecutor


def test_validate_billing_config_rejects_raw_api_key_and_bad_values():
    assert validate_billing_config("usage", "active", "GEMINI_API_KEY_ESCOLA_A") == "GEMINI_API_KEY_ESCOLA_A"
    assert validate_billing_config("fixed", "suspended", None) is None

    with pytest.raises(ValueError, match="nunca o segredo"):
        validate_billing_config("usage", "active", "AIzaSyFakeKeyValue123456")
    with pytest.raises(ValueError, match="Modo de cobrança inválido"):
        validate_billing_config("gratis", "active", None)
    with pytest.raises(ValueError, match="Status de faturamento inválido"):
        validate_billing_config("fixed", "pendente", None)
    with pytest.raises(ValueError, match="Nome de variável"):
        validate_billing_config("usage", "active", "chave-minuscula")


def test_resolve_tenant_gemini_key_isolates_usage_and_blocks_suspended():
    env = {"GEMINI_API_KEY_ESCOLA_B": "key-b", "GEMINI_API_KEY_CUSTOM": "key-custom"}

    # Modo usage exige variável configurada e nunca cai na chave global
    usage_ok = Tenant("t-b", "Escola B", 0, billing_mode="usage", billing_status="active", gemini_api_key_env="GEMINI_API_KEY_ESCOLA_B")
    assert resolve_tenant_gemini_key(usage_ok, "global-key", env.get) == "key-b"

    usage_no_var = Tenant("t-c", "Escola C", 0, billing_mode="usage", billing_status="active", gemini_api_key_env=None)
    with pytest.raises(TenantKeyMissingError, match="variável de chave Gemini"):
        resolve_tenant_gemini_key(usage_no_var, "global-key", env.get)

    usage_empty_env = Tenant("t-d", "Escola D", 0, billing_mode="usage", billing_status="active", gemini_api_key_env="VAR_INEXISTENTE")
    with pytest.raises(TenantKeyMissingError, match="VAR_INEXISTENTE"):
        resolve_tenant_gemini_key(usage_empty_env, "global-key", env.get)

    # Modo fixed aceita customizada ou faz fallback para global
    fixed_default = Tenant("t-a", "Escola A", 600, billing_mode="fixed", billing_status="active")
    assert resolve_tenant_gemini_key(fixed_default, "global-key", env.get) == "global-key"
    fixed_custom = Tenant("t-e", "Escola E", 600, billing_mode="fixed", billing_status="active", gemini_api_key_env="GEMINI_API_KEY_CUSTOM")
    assert resolve_tenant_gemini_key(fixed_custom, "global-key", env.get) == "key-custom"

    # Escola suspensa bloqueia ambos os modos
    suspended = Tenant("t-s", "Escola S", 0, billing_mode="usage", billing_status="suspended", gemini_api_key_env="GEMINI_API_KEY_ESCOLA_B")
    with pytest.raises(BillingInactiveError, match="suspenso"):
        resolve_tenant_gemini_key(suspended, "global-key", env.get)


def test_v1_to_v2_migration_preserves_existing_tenants(tmp_path):
    db_path = tmp_path / "legacy.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE schema_version (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL)")
    conn.executescript(MIGRATIONS[0])
    conn.execute(
        "INSERT INTO tenants (id, name, monthly_audio_minutes, created_at) VALUES (?, ?, ?, ?)",
        ("t-legacy", "Escola Antiga", 450, "2026-10-01T00:00:00Z"),
    )
    conn.execute("INSERT INTO schema_version (version, applied_at) VALUES (1, '2026-10-01T00:00:00Z')")
    conn.commit()
    conn.close()

    # Subir Database aplica V2 automaticamente sem perder os dados V1
    db = Database(db_path)
    repo = UserRepository(db)
    tenant = repo.get_tenant("t-legacy")
    assert tenant is not None
    assert tenant.name == "Escola Antiga"
    assert tenant.monthly_audio_minutes == 450
    assert tenant.billing_mode == "fixed"
    assert tenant.billing_status == "active"


def test_per_tenant_api_key_isolation_quota_and_http_status(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY_BETA", "secret-key-beta")
    monkeypatch.setattr("telecom.settings.GEMINI_API_KEY", "secret-key-global")

    db = Database(tmp_path / "billing.db")
    users = UserRepository(db)
    sessions = SessionRepository(db)
    usage = UsageRepository(db)

    users.save_tenant(Tenant("escola-fixed", "Escola Fixa", 600, billing_mode="fixed", billing_status="active"))
    users.save_tenant(Tenant("escola-usage", "Escola Uso", 0, billing_mode="usage", billing_status="active", gcp_project_id="proj-b", gemini_api_key_env="GEMINI_API_KEY_BETA"))
    users.save_tenant(Tenant("escola-susp", "Escola Suspensa", 600, billing_mode="fixed", billing_status="suspended"))
    users.save_tenant(Tenant("escola-nokey", "Escola Sem Chave", 0, billing_mode="usage", billing_status="active", gemini_api_key_env="GEMINI_VAR_AUSENTE"))

    users.save_user(User("u-fixed", "escola-fixed", "f@a.com", "Prof F", "h", "owner"))
    users.save_user(User("u-usage", "escola-usage", "u@b.com", "Prof U", "h", "owner"))
    users.save_user(User("u-susp", "escola-susp", "s@c.com", "Prof S", "h", "owner"))
    users.save_user(User("u-nokey", "escola-nokey", "n@d.com", "Prof N", "h", "owner"))

    seen_keys: list[str | None] = []

    class RecordingPipeline:
        def __init__(self, out_dir: Path, api_key: str | None) -> None:
            self.out_dir = out_dir
            seen_keys.append(api_key)

        def run(self, source: Path) -> DiarizationOutputs:
            rdir = self.out_dir / "reports"
            rdir.mkdir(parents=True, exist_ok=True)
            rj = rdir / f"{source.stem}.json"
            rj.write_text('{"segmentos": [{"quemfala": "Aluno", "textodefala": "I go yesterday", "segundos_inicio": 0, "segundos_fim": 1}]}', encoding="utf-8")
            return DiarizationOutputs(
                payload={"duracao_original_segundos": 300.0, "metricas_tokens": {"total_tokens": 120}, "segmentos": [{"quemfala": "Aluno", "textodefala": "I go yesterday", "segundos_inicio": 0, "segundos_fim": 1}]},
                report_json=rj, report_md=rdir / f"{source.stem}.md", words_json=rdir / f"{source.stem}_w.json", words=None,
            )

    class RecordingWriter:
        last_tokens = 90

        def __init__(self, api_key: str | None) -> None:
            seen_keys.append(api_key)

        def write(self, segments, req):
            return validated_materials(
                LessonMaterials.model_validate({
                    "students": [{"speaker": "Aluno", "strength": "Bom.", "mistakes": [], "exercises": [{"kind": "short_answer", "prompt": "P", "options": [], "answer": "went"}] * 3}],
                    "plan": {"objective": "Obj", "topics": ["T"], "blocks": [], "homework": "HW"},
                }),
                req,
                segments,
            )

    service = JobService(
        pipeline_factory=lambda opt, out, api_key=None: RecordingPipeline(out, api_key),
        session_repo=sessions,
        base_dir=tmp_path / "jobs",
        executor=ImmediateExecutor(),
        duration_prober=lambda p: 3600.0,  # 60 min (passaria de 0 min se cota fosse aplicada no modo usage)
        user_repo=users,
        usage_repo=usage,
    )
    app = create_app(service, lambda eng: None, lambda api_key=None: RecordingWriter(api_key), db=db)

    post_sessions = next(r for r in app.routes if isinstance(r, APIRoute) and r.path == "/api/v1/sessions" and "POST" in r.methods)
    post_lesson = next(r for r in app.routes if isinstance(r, APIRoute) and r.path == "/api/v1/sessions/{session_id}/lesson" and "POST" in r.methods)
    req = Request({"type": "http", "method": "POST", "headers": [(b"host", b"localhost:8000"), (b"origin", b"http://localhost:8000")], "path": "/api/v1/sessions", "scheme": "http", "server": ("localhost", 8000)})

    # 1. Escola usage com --minutes 0 usa chave isolada e não bloqueia por cota
    view_usage = post_sessions.endpoint(
        request=req, file=UploadFile(filename="a.mp3", file=io.BytesIO(b"audio")),
        consent=True, engine="gemini", compact_silence=False, review=False,
        principal=Principal("escola-usage", "u-usage", "owner"),
    )
    post_lesson.endpoint(
        request=req, session_id=view_usage.id,
        body=LessonRequestBody(level="B1", participants=[ParticipantBody(label="Aluno", name="Ana", role="student")], exercises_per_student=3),
        principal=Principal("escola-usage", "u-usage", "owner"),
    )
    assert seen_keys == ["secret-key-beta", "secret-key-beta"]

    # 2. Escola fixed usa chave global
    post_sessions.endpoint(
        request=req, file=UploadFile(filename="b.mp3", file=io.BytesIO(b"audio")),
        consent=True, engine="gemini", compact_silence=False, review=False,
        principal=Principal("escola-fixed", "u-fixed", "owner"),
    )
    assert seen_keys[-1] == "secret-key-global"

    # 3. Escola suspensa recebe HTTP 402
    with pytest.raises(HTTPException) as exc_402:
        post_sessions.endpoint(
            request=req, file=UploadFile(filename="c.mp3", file=io.BytesIO(b"audio")),
            consent=True, engine="gemini", compact_silence=False, review=False,
            principal=Principal("escola-susp", "u-susp", "owner"),
        )
    assert exc_402.value.status_code == 402

    # 4. Escola usage sem chave configurada recebe HTTP 503 sem vazar para global
    with pytest.raises(HTTPException) as exc_503:
        post_sessions.endpoint(
            request=req, file=UploadFile(filename="d.mp3", file=io.BytesIO(b"audio")),
            consent=True, engine="gemini", compact_silence=False, review=False,
            principal=Principal("escola-nokey", "u-nokey", "owner"),
        )
    assert exc_503.value.status_code == 503

    # 5. AuthManager.me expõe billing_mode e billing_status (sem expor nome da var nem segredo)
    me = AuthManager(db).me(Principal("escola-usage", "u-usage", "owner"))
    assert me.billing_mode == "usage"
    assert me.billing_status == "active"


def test_cli_admin_billing_and_usage_report(tmp_path, monkeypatch, capsys):
    from telecom.cli import admin

    db_path = tmp_path / "cli_billing.db"
    monkeypatch.setattr("telecom.cli.admin.DATABASE_PATH", db_path)
    monkeypatch.setenv("GEMINI_API_KEY_ESCOLA_X", "key-x")

    assert admin.main([
        "create-tenant", "Escola X", "--id", "escola-x", "--minutes", "0",
        "--billing-mode", "usage", "--billing-email", "fin@x.com",
        "--gcp-project", "gcp-x", "--api-key-env", "GEMINI_API_KEY_ESCOLA_X",
    ]) == 0
    assert admin.main(["configure-billing", "--tenant", "escola-x", "--billing-status", "suspended"]) == 0

    db = Database(db_path)
    tenant = UserRepository(db).get_tenant("escola-x")
    assert tenant is not None
    assert tenant.billing_mode == "usage"
    assert tenant.billing_status == "suspended"
    assert tenant.gcp_project_id == "gcp-x"

    UsageRepository(db).record("escola-x", "s1", "transcription", audio_seconds=600.0, tokens=2000)
    UsageRepository(db).record("escola-x", "s1", "lesson", audio_seconds=0.0, tokens=1000)
    assert admin.main(["usage-report", "--tenant", "escola-x"]) == 0
    out = capsys.readouterr().out
    assert "escola-x" in out
    assert "áudio=10.0 min" in out
    assert "tokens=3000 (tx=2000, mat=1000)" in out
