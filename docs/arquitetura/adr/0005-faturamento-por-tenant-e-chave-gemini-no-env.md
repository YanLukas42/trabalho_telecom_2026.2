# ADR-0005: Faturamento por tenant (`fixed` / `usage`) com projeto Google Cloud e referência de chave no `.env`

- **Status:** Aceito
- **Data:** 2026-12-05

## Contexto

Com a entrada de clientes pagos na Pauta, há dois perfis comerciais definidos pelo time:
1. **Valor fixo (`fixed`):** a escola paga mensalidade fixa com teto mensal de minutos e usa a chave global da Pauta (ou uma chave dedicada).
2. **Por uso (`usage`):** criamos um projeto dedicado no Google Cloud / Google AI Studio para o cliente, vinculamos o e-mail dele à conta de faturamento (*Billing Account*) para ele cadastrar o cartão de crédito diretamente no Google, e a Pauta utiliza a chave daquele projeto.

Precisamos evitar que:
- uma chave `AIza...` seja gravada dentro do banco SQLite (que sofre backups em disco e precisa seguir `SG-04`);
- uma escola em modo `usage` sem chave configurada caia silenciosamente para a chave global da Pauta e gere custo para o operador;
- uma escola inadimplente ou suspensa continue processando áudio ou gerando atividades.

## Decisão

1. Adicionar em `tenants` os campos `billing_mode` (`fixed` | `usage`), `billing_status` (`active` | `suspended`), `billing_email`, `gcp_project_id` e **`gemini_api_key_env`** (apenas o **nome** da variável de ambiente, ex.: `GEMINI_API_KEY_ESCOLA_X`, nunca o segredo em si).
2. Centralizar a resolução e as travas no módulo puro `telecom/accounts/billing.py`:
   - `billing_status != "active"` bloqueia envio, reprocessamento e geração de material (`402`).
   - Em `billing_mode == "usage"`, a chave é lida obrigatoriamente de `os.getenv(tenant.gemini_api_key_env)`; se ausente, falha com `503` sem fallback para `GEMINI_API_KEY` global.
   - Em `billing_mode == "usage"` com `--minutes 0`, a cota mensal interna fica liberada (pois a cobrança ocorre diretamente no cartão do cliente no Google Cloud).
3. Propagar a `api_key` resolvida por tenant tanto no `JobService` (transcrição e revisão) quanto no `GeminiLessonWriter` (atividades e plano), mantendo `telecom/asr/gemini.py` como ponto único de contato com a SDK `google-genai`.

## Quando trocar

- Quando o número de escolas com chave própria ultrapassar ~20–50 clientes (onde editar `.env` e reiniciar processo fica inviável) ou houver autoatendimento de cadastro de cartão via Stripe/Mercado Pago/GCP Marketplace, migrar `gemini_api_key_env` para um cofre criptografado (*KMS* / *Secret Manager* / AES-GCM com *envelope key* fora do banco) e automatizar a suspensão via *webhooks* de pagamento.
