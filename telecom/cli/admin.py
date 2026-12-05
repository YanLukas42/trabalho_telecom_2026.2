"""CLI de administração para gerenciamento de tenants e usuários no SQLite.

Uso:
    python -m telecom.cli.admin create-tenant "Escola X" --minutes 600
    python -m telecom.cli.admin create-user --tenant <id> --email a@b.com --name "Ana" --role owner
    python -m telecom.cli.admin reset-password --email a@b.com

# shortcut: CLI local com getpass, trocar por painel web administrativo ou SSO na VPS (ADR-0002)
"""

import argparse
import getpass
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from telecom.accounts.billing import (
    BILLING_MODES,
    BILLING_STATUSES,
    validate_billing_config,
)
from telecom.accounts.models import Tenant, User
from telecom.accounts.passwords import MIN_PASSWORD_LENGTH, hash_password
from telecom.metrics.cost import estimate_cost
from telecom.settings import DATABASE_PATH
from telecom.storage.db import Database
from telecom.storage.repositories import UsageRepository, UserRepository


def _get_user_repo(db_path: Path | str | None = None) -> UserRepository:
    path = db_path or DATABASE_PATH
    db = Database(path)
    return UserRepository(db)


def _warn_if_env_missing(env_name: str | None) -> None:
    if env_name and not os.getenv(env_name, "").strip():
        print(f"Aviso: defina a variável '{env_name}' no arquivo .env com a chave da escola.", file=sys.stderr)


def handle_create_tenant(args: argparse.Namespace, repo: UserRepository | None = None) -> int:
    user_repo = repo or _get_user_repo()
    tenant_id = getattr(args, "id", None) or uuid.uuid4().hex[:12]
    billing_mode = getattr(args, "billing_mode", "fixed")
    billing_status = getattr(args, "billing_status", "active")
    billing_email = (getattr(args, "billing_email", None) or "").strip() or None
    gcp_project = (getattr(args, "gcp_project", None) or "").strip() or None
    api_key_env = getattr(args, "api_key_env", None)

    try:
        clean_env = validate_billing_config(billing_mode, billing_status, api_key_env)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    tenant = Tenant(
        id=tenant_id,
        name=args.name.strip(),
        monthly_audio_minutes=args.minutes,
        billing_mode=billing_mode,
        billing_status=billing_status,
        billing_email=billing_email,
        gcp_project_id=gcp_project,
        gemini_api_key_env=clean_env,
    )
    user_repo.save_tenant(tenant)
    print(
        f"Tenant criado com sucesso:\n  ID: {tenant.id}\n  Nome: {tenant.name}\n"
        f"  Minutos/mês: {tenant.monthly_audio_minutes}\n  Cobrança: {tenant.billing_mode} ({tenant.billing_status})"
    )
    if tenant.gcp_project_id or tenant.billing_email or tenant.gemini_api_key_env:
        print(f"  Projeto GCP: {tenant.gcp_project_id or '-'}\n  E-mail fatura: {tenant.billing_email or '-'}\n  Var. chave: {tenant.gemini_api_key_env or '-'}")
    _warn_if_env_missing(clean_env)
    return 0


def handle_configure_billing(args: argparse.Namespace, repo: UserRepository | None = None) -> int:
    user_repo = repo or _get_user_repo()
    current = user_repo.get_tenant(args.tenant)
    if not current:
        print(f"Erro: Tenant com ID '{args.tenant}' não encontrado.", file=sys.stderr)
        return 1

    billing_mode = args.billing_mode or current.billing_mode
    billing_status = args.billing_status or current.billing_status
    api_key_env = current.gemini_api_key_env if args.api_key_env is None else args.api_key_env
    try:
        clean_env = validate_billing_config(billing_mode, billing_status, api_key_env)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    updated = Tenant(
        id=current.id,
        name=current.name,
        monthly_audio_minutes=current.monthly_audio_minutes if args.minutes is None else args.minutes,
        created_at=current.created_at,
        billing_mode=billing_mode,
        billing_status=billing_status,
        billing_email=current.billing_email if args.billing_email is None else (args.billing_email.strip() or None),
        gcp_project_id=current.gcp_project_id if args.gcp_project is None else (args.gcp_project.strip() or None),
        gemini_api_key_env=clean_env,
    )
    user_repo.save_tenant(updated)
    print(
        f"Faturamento atualizado ({updated.id}): modo={updated.billing_mode}, status={updated.billing_status}, "
        f"minutos/mês={updated.monthly_audio_minutes}, var_chave={updated.gemini_api_key_env or '-'}"
    )
    _warn_if_env_missing(clean_env)
    return 0


def handle_usage_report(
    args: argparse.Namespace,
    repo: UserRepository | None = None,
    usage_repo: UsageRepository | None = None,
) -> int:
    user_repo = repo or _get_user_repo()
    u_repo = usage_repo or UsageRepository(user_repo._db)
    month_str = getattr(args, "month", None) or datetime.now(timezone.utc).strftime("%Y-%m")
    try:
        start_dt = datetime.strptime(month_str, "%Y-%m").replace(tzinfo=timezone.utc)
    except ValueError:
        print("Erro: Mês inválido. Use o formato YYYY-MM (ex.: 2026-12).", file=sys.stderr)
        return 1

    next_year = start_dt.year + (1 if start_dt.month == 12 else 0)
    next_month = 1 if start_dt.month == 12 else start_dt.month + 1
    end_dt = datetime(next_year, next_month, 1, tzinfo=timezone.utc)

    target_tenant = getattr(args, "tenant", None)
    tenants = [user_repo.get_tenant(target_tenant)] if target_tenant else user_repo.list_tenants()
    tenants = [t for t in tenants if t is not None]
    if target_tenant and not tenants:
        print(f"Erro: Tenant com ID '{target_tenant}' não encontrado.", file=sys.stderr)
        return 1

    print(f"Relatório de uso ({month_str}):")
    for t in tenants:
        summary = u_repo.get_period_summary(t.id, start_dt.isoformat(), end_dt.isoformat())
        mins = round(summary["audio_seconds"] / 60.0, 2)
        cost = estimate_cost(summary["total_tokens"], 0)
        print(
            f"- {t.id} | {t.name} | {t.billing_mode}/{t.billing_status} | "
            f"áudio={mins} min | tokens={summary['total_tokens']} "
            f"(tx={summary['transcription_tokens']}, mat={summary['lesson_tokens']}) | "
            f"custo_base=US${cost.usd:.4f} (R${cost.brl:.2f}) | projeto={t.gcp_project_id or '-'}"
        )
    return 0


def handle_create_user(args: argparse.Namespace, repo: UserRepository | None = None) -> int:
    user_repo = repo or _get_user_repo()
    tenant = user_repo.get_tenant(args.tenant)
    if not tenant:
        print(f"Erro: Tenant com ID '{args.tenant}' não encontrado.", file=sys.stderr)
        return 1

    email = args.email.lower().strip()
    if user_repo.get_user_by_email(email):
        print(f"Erro: Usuário com e-mail '{email}' já existe.", file=sys.stderr)
        return 1

    password = getattr(args, "password", None)
    if not password:
        password = getpass.getpass("Digite a senha (mínimo 10 caracteres): ")
        confirmation = getpass.getpass("Confirme a senha: ")
        if password != confirmation:
            print("Erro: As senhas não conferem.", file=sys.stderr)
            return 1

    if len(password) < MIN_PASSWORD_LENGTH:
        print(f"Erro: A senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres.", file=sys.stderr)
        return 1

    pwd_hash = hash_password(password)
    user = User(
        id=uuid.uuid4().hex,
        tenant_id=args.tenant,
        email=email,
        name=args.name.strip(),
        password_hash=pwd_hash,
        role=args.role,
    )
    user_repo.save_user(user)
    print(f"Usuário criado com sucesso:\n  ID: {user.id}\n  Tenant: {user.tenant_id}\n  E-mail: {user.email}\n  Nome: {user.name}\n  Papel: {user.role}")
    return 0


def handle_reset_password(args: argparse.Namespace, repo: UserRepository | None = None) -> int:
    user_repo = repo or _get_user_repo()
    email = args.email.lower().strip()
    user = user_repo.get_user_by_email(email)
    if not user:
        print(f"Erro: Usuário com e-mail '{email}' não encontrado.", file=sys.stderr)
        return 1

    password = getattr(args, "password", None)
    if not password:
        password = getpass.getpass("Digite a nova senha (mínimo 10 caracteres): ")
        confirmation = getpass.getpass("Confirme a nova senha: ")
        if password != confirmation:
            print("Erro: As senhas não conferem.", file=sys.stderr)
            return 1

    if len(password) < MIN_PASSWORD_LENGTH:
        print(f"Erro: A senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres.", file=sys.stderr)
        return 1

    pwd_hash = hash_password(password)
    updated_user = User(
        id=user.id,
        tenant_id=user.tenant_id,
        email=user.email,
        name=user.name,
        password_hash=pwd_hash,
        role=user.role,
        created_at=user.created_at,
    )
    user_repo.save_user(updated_user)
    print(f"Senha atualizada com sucesso para {email}.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Administração de Tenants e Usuários do Pauta")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # create-tenant
    tenant_parser = subparsers.add_parser("create-tenant", help="Cria uma nova organização/escola")
    tenant_parser.add_argument("name", help="Nome da escola ou organização")
    tenant_parser.add_argument("--minutes", type=int, default=300, help="Cota mensal em minutos (0 = livre no modo usage)")
    tenant_parser.add_argument("--id", help="ID personalizado para o tenant (opcional)")
    tenant_parser.add_argument("--billing-mode", choices=BILLING_MODES, default="fixed", help="fixed ou usage")
    tenant_parser.add_argument("--billing-status", choices=BILLING_STATUSES, default="active", help="active ou suspended")
    tenant_parser.add_argument("--billing-email", help="E-mail vinculado ao faturamento no Google Cloud")
    tenant_parser.add_argument("--gcp-project", help="ID do projeto no Google Cloud / AI Studio")
    tenant_parser.add_argument("--api-key-env", help="Nome da variável de ambiente no .env (ex.: GEMINI_API_KEY_ESCOLA)")

    # configure-billing
    bill_parser = subparsers.add_parser("configure-billing", help="Atualiza cobrança, status e chave Gemini de uma escola")
    bill_parser.add_argument("--tenant", required=True, help="ID do tenant")
    bill_parser.add_argument("--billing-mode", choices=BILLING_MODES, help="fixed ou usage")
    bill_parser.add_argument("--billing-status", choices=BILLING_STATUSES, help="active ou suspended")
    bill_parser.add_argument("--minutes", type=int, help="Cota mensal em minutos de áudio")
    bill_parser.add_argument("--billing-email", help="E-mail vinculado ao faturamento no Google Cloud")
    bill_parser.add_argument("--gcp-project", help="ID do projeto no Google Cloud / AI Studio")
    bill_parser.add_argument("--api-key-env", help="Nome da variável de ambiente no .env com a chave da escola")

    # usage-report
    usage_parser = subparsers.add_parser("usage-report", help="Exibe consumo mensal de minutos, tokens e custo base por escola")
    usage_parser.add_argument("--tenant", help="Filtrar por ID do tenant (opcional)")
    usage_parser.add_argument("--month", help="Mês no formato YYYY-MM (padrão: mês atual)")

    # create-user
    user_parser = subparsers.add_parser("create-user", help="Cria um novo usuário vinculado a um tenant")
    user_parser.add_argument("--tenant", required=True, help="ID do tenant")
    user_parser.add_argument("--email", required=True, help="E-mail de login")
    user_parser.add_argument("--name", required=True, help="Nome completo")
    user_parser.add_argument("--role", required=True, choices=["owner", "teacher"], help="Papel do usuário")
    user_parser.add_argument("--password", help="Senha (opcional, se omitido usa getpass)")

    # reset-password
    pwd_parser = subparsers.add_parser("reset-password", help="Redefine a senha de um usuário existente")
    pwd_parser.add_argument("--email", required=True, help="E-mail do usuário")
    pwd_parser.add_argument("--password", help="Nova senha (opcional, se omitido usa getpass)")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "create-tenant":
        return handle_create_tenant(args)
    if args.command == "configure-billing":
        return handle_configure_billing(args)
    if args.command == "usage-report":
        return handle_usage_report(args)
    if args.command == "create-user":
        return handle_create_user(args)
    if args.command == "reset-password":
        return handle_reset_password(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
