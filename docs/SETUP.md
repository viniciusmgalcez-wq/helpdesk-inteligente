# Setup detalhado

## Pré-requisitos

- Python 3.12+
- Node.js 20+
- Docker (opcional, para PostgreSQL)
- Chave da OpenRouter (opcional — sem ela o app roda em modo heurístico)

## Variáveis de ambiente (`backend/.env`)

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `OPENROUTER_API_KEY` | não | — | chave da OpenRouter; ausente = modo heurístico |
| `OPENROUTER_MODEL` | não | `nvidia/nemotron-nano-9b-v2` | modelo Nemotron na OpenRouter |
| `DATABASE_URL` | não | `sqlite+aiosqlite:///./helpdesk.db` | use `postgresql+asyncpg://helpdesk:helpdesk@localhost:5432/helpdesk` com Docker |
| `CORS_ORIGINS` | não | `http://localhost:5173` | origens liberadas, separadas por vírgula |

## Passo a passo

### PostgreSQL via Docker

```bash
docker compose up -d db
```

### Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Teste rápido sem frontend:

```bash
curl -s http://localhost:8000/api/triage \
  -H 'Content-Type: application/json' \
  -d '{"description":"Servidor de arquivos não responde e ninguém consegue acessar os relatórios"}'
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Testes do backend

```bash
cd backend && source .venv/bin/activate
pytest -v
```

## Solução de problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| `Connection refused` no frontend | backend não está na porta 8000 | suba o backend antes; confira `VITE_API_URL` se customizado |
| Triagem sempre mostra "modo heurístico" | sem `OPENROUTER_API_KEY` no `.env` | preencha a chave e reinicie o uvicorn |
| `401` do OpenRouter | chave inválida ou sem crédito | confira a chave em openrouter.ai/keys |
| Erro de conexão com Postgres | container não subiu | `docker compose ps` e `docker compose logs db` |
| `asyncpg` não instala | Python sem headers de build | use a versão binária: `pip install asyncpg --only-binary :all:` |
