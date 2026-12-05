# Operação de Faturamento por Cliente (Google Cloud + Google AI Studio)

Guia operacional para o time da Pauta configurar novos clientes pagos nos modos **por uso** (`usage`) ou **valor fixo** (`fixed`).

---

## Modelo 1: Cliente paga por uso no próprio cartão (Google Cloud / AI Studio)

Neste fluxo, a equipe cria um projeto isolado para a escola, vincula o cliente à conta de faturamento para ele inserir o cartão diretamente no Google e aponta a Pauta para a chave daquele projeto.

### Passo 1 — Criar projeto no Google Cloud
1. Acesse o [Google Cloud Console](https://console.cloud.google.com/) e crie um novo projeto para o cliente (ex.: `pauta-escola-alpha`).
2. Anote o **ID do projeto** (`pauta-escola-alpha-123`).
3. Em **APIs e Serviços**, ative apenas a **Generative Language API** (`generativelanguage.googleapis.com`).

### Passo 2 — Vincular o cliente à conta de faturamento (cartão dele)
1. Em **Faturamento (Billing)**, crie ou peça ao cliente para criar uma conta de faturamento no e-mail Google dele e inserir o cartão de crédito.
2. Alternativamente, adicione o e-mail do responsável da escola como **Billing Account Administrator** / **Project Billing Manager** para vincular o cartão dela diretamente ao projeto `pauta-escola-alpha-123`.
3. Configure **Orçamentos e alertas** (*Budgets & Alerts*) no projeto para evitar surpresas no cartão do cliente.

### Passo 3 — Gerar chave restrita no Google AI Studio
1. Acesse o [Google AI Studio](https://aistudio.google.com/apikey) conectado ao projeto `pauta-escola-alpha-123`.
2. Gere uma chave de API (`AIza...`).
3. No Google Cloud Console $\to$ **Credenciais**, restrinja essa chave para aceitar **somente** a API **Generative Language API** (`SG-04`).

### Passo 4 — Registrar na Pauta (`.env` + CLI)
1. Adicione a chave ao `.env` do servidor (nunca no SQLite e nunca no Git):
   ```env
   GEMINI_API_KEY_ESCOLA_ALPHA=AIza...
   ```
2. Cadastre ou atualize a escola via CLI administrativa:
   ```powershell
   # Nova escola em cobrança por uso (cota --minutes 0 = livre na Pauta, cobrada no Google Cloud)
   python -m telecom.cli.admin create-tenant "Escola Alpha" --id escola-alpha --minutes 0 --billing-mode usage --billing-email financeiro@alpha.com --gcp-project pauta-escola-alpha-123 --api-key-env GEMINI_API_KEY_ESCOLA_ALPHA

   # Ou atualizar uma escola já existente:
   python -m telecom.cli.admin configure-billing --tenant escola-alpha --billing-mode usage --minutes 0 --billing-email financeiro@alpha.com --gcp-project pauta-escola-alpha-123 --api-key-env GEMINI_API_KEY_ESCOLA_ALPHA
   ```
3. Reinicie o servidor para carregar a nova variável do `.env`.

---

## Modelo 2: Valor fixo mensal (`fixed`)

Ideal para escolas que pagam mensalidade fixa direto para você (via Pix/boleto/contrato) e usam a chave global (`GEMINI_API_KEY`) com limite de minutos mensais controlado pela Pauta:

```powershell
python -m telecom.cli.admin create-tenant "Escola Beta" --id escola-beta --minutes 600 --billing-mode fixed --billing-email contato@beta.com
```

---

## Controle de acesso pago e fechamento mensal

- **Suspender cliente inadimplente ou cancelado** (bloqueia envios, reprocessamentos e geração de atividades com HTTP `402` e aviso na tela):
  ```powershell
  python -m telecom.cli.admin configure-billing --tenant escola-alpha --billing-status suspended
  ```
- **Reativar após pagamento:**
  ```powershell
  python -m telecom.cli.admin configure-billing --tenant escola-alpha --billing-status active
  ```
- **Consultar consumo mensal por escola** (minutos de áudio, tokens de transcrição/material e custo base estimado):
  ```powershell
  python -m telecom.cli.admin usage-report --month 2026-12
  python -m telecom.cli.admin usage-report --tenant escola-alpha --month 2026-12
  ```
