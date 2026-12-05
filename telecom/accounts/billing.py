"""Regras puras de faturamento por escola (fixed vs usage) e resolução de chave Gemini (SG-04)."""

import inspect
import re
from typing import Any, Callable

from telecom.accounts.models import Tenant

BILLING_MODES = ("fixed", "usage")
BILLING_STATUSES = ("active", "suspended")
ENV_VAR_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]{1,63}$")


class BillingInactiveError(ValueError):
    """Acesso bloqueado porque o faturamento da escola está suspenso."""


class TenantKeyMissingError(ValueError):
    """Chave da API do Gemini da escola não configurada no ambiente (.env)."""


def validate_billing_config(
    billing_mode: str,
    billing_status: str,
    gemini_api_key_env: str | None = None,
) -> str | None:
    """Valida modo, status e nome da variável de ambiente (nunca o segredo em si)."""
    if billing_mode not in BILLING_MODES:
        raise ValueError(f"Modo de cobrança inválido: '{billing_mode}'. Use: {', '.join(BILLING_MODES)}.")
    if billing_status not in BILLING_STATUSES:
        raise ValueError(f"Status de faturamento inválido: '{billing_status}'. Use: {', '.join(BILLING_STATUSES)}.")
    if gemini_api_key_env is None or not gemini_api_key_env.strip():
        return None
    cleaned = gemini_api_key_env.strip()
    if cleaned.startswith("AIza"):
        raise ValueError("Informe o NOME da variável de ambiente (ex.: GEMINI_API_KEY_ESCOLA_X), nunca o segredo em si.")
    if not ENV_VAR_NAME_RE.match(cleaned):
        raise ValueError(
            f"Nome de variável de ambiente inválido: '{cleaned}'. Use apenas letras maiúsculas, números e '_'."
        )
    return cleaned


def check_tenant_active(tenant: Tenant | None) -> None:
    """Garante que a escola está com acesso pago ativo."""
    if tenant is not None and tenant.billing_status != "active":
        raise BillingInactiveError(
            "O acesso da sua escola está suspenso por pendência de pagamento ou faturamento. "
            "Entre em contato com o administrador."
        )


def quota_applies(tenant: Tenant | None) -> bool:
    """Em cobrança por uso sem teto mensal (> 0), o bloqueio de cota não se aplica."""
    if tenant is not None and tenant.billing_mode == "usage" and tenant.monthly_audio_minutes <= 0:
        return False
    return True


def resolve_tenant_gemini_key(
    tenant: Tenant | None,
    default_key: str,
    env_lookup: Callable[[str], str | None],
) -> str | None:
    """Resolve a chave Gemini do tenant. Modo 'usage' nunca cai para a chave global."""
    check_tenant_active(tenant)
    if tenant is not None and tenant.billing_mode == "usage":
        env_name = (tenant.gemini_api_key_env or "").strip()
        if not env_name:
            raise TenantKeyMissingError(
                "Esta escola usa cobrança por uso, mas ainda não possui uma variável de chave Gemini configurada."
            )
        key = (env_lookup(env_name) or "").strip()
        if not key:
            raise TenantKeyMissingError(
                f"Chave da API do Gemini da escola não encontrada na variável '{env_name}' do .env."
            )
        return key

    if tenant is not None and tenant.gemini_api_key_env:
        custom_key = (env_lookup(tenant.gemini_api_key_env.strip()) or "").strip()
        if custom_key:
            return custom_key

    fallback = (default_key or "").strip()
    return fallback or None


def call_with_optional_api_key(factory: Callable[..., Any], *args: Any, api_key: str | None = None) -> Any:
    """Invoca fábrica de pipeline/material passando api_key apenas se a assinatura aceitar."""
    if api_key is not None:
        try:
            params = inspect.signature(factory).parameters
            accepts_kw = "api_key" in params or any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
            accepts_pos = sum(
                1 for p in params.values()
                if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            ) > len(args)
            if accepts_kw:
                return factory(*args, api_key=api_key)
            if accepts_pos:
                return factory(*args, api_key)
        except (ValueError, TypeError):
            pass
    return factory(*args)
