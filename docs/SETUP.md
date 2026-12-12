# Setup detalhado

## Pré-requisitos

- Python 3.12+
- Node.js 20+
- Docker (opcional, para a stack completa)
- Chave da OpenRouter (opcional — sem ela o app roda em modo heurístico)
- `HELPDESK_API_KEY` (obrigatória para `/api/*`)

## Variáveis de ambiente

### Raiz (`.env` — Docker Compose)

| Variável | Obrigatória | Descrição |
|---|---|---|
| `HELPDESK_API_KEY` | sim | protege a API; informe-a na tela de login do frontend |
| `POSTGRES_PASSWORD` | sim (Docker) | senha do Postgres (não use valor fraco em rede compartilhada) |
| `OPENROUTER_API_KEY` | não | habilita Nemotron real |
| `OPENROUTER_MODEL` | não | padrão `nvidia/nemotron-3.5-lightning` |
| `ENABLE_DOCS` | não | `true` só para debug (`/docs` na API) |

### Backend (`backend/.env` — modo local)

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `HELPDESK_API_KEY` | sim | — | mesma chave usada no frontend |
| `OPENROUTER_API_KEY` | não | — | ausente = modo heurístico |
| `OPENROUTER_MODEL` | não | `nvidia/nemotron-3.5-lightning` | variantes `:free` não suportam `json_schema` |
| `DATABASE_URL` | não | SQLite local | Postgres via compose |
| `CORS_ORIGINS` | não | `http://localhost:5173,http://localhost:8080` | origens liberadas |
| `ENABLE_DOCS` | não | `false` | OpenAPI UI |
| `RATE_LIMIT_*_PER_MINUTE` | não | 10 / 30 / 120 | triagem / escrita / leitura |

Gere a API key:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Passo a passo

### Docker (stack completa)

```bash
cp .env.example .env
# edite HELPDESK_API_KEY, POSTGRES_PASSWORD e (opcional) OPENROUTER_API_KEY

docker compose up -d --build
```

Portas só em loopback (`127.0.0.1`):

| URL | Descrição |
|---|---|
| http://127.0.0.1:8080 | Frontend (informe a `HELPDESK_API_KEY` na tela de acesso) |
| http://127.0.0.1:8000 | API direta (também exige a key; `/docs` off por padrão) |
| 127.0.0.1:5432 | Postgres (não exposto na LAN) |

```bash
docker compose ps
docker compose logs -f api
docker compose down       # mantém dados
docker compose down -v    # apaga o volume do banco
```

Se mudar `POSTGRES_PASSWORD` depois do primeiro `up`, o volume antigo ainda tem a senha inicial — use `down -v` ou altere a senha no Postgres.

### Backend local

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # preencha HELPDESK_API_KEY
uvicorn app.main:app --reload --port 8000
```

```bash
curl -s http://localhost:8000/api/triage \
  -H 'Content-Type: application/json' \
  -H "X-API-Key: $HELPDESK_API_KEY" \
  -d '{"description":"Servidor de arquivos não responde e ninguém consegue acessar os relatórios"}'
```

### Frontend local

```bash
cd frontend
npm install
npm run dev
```

Acesse http://localhost:5173 e cole a mesma `HELPDESK_API_KEY`.

## Testes do backend

```bash
cd backend
HELPDESK_API_KEY=test pytest -v
ruff check app tests
pip-audit -r requirements.txt
```

## Solução de problemas

| Sintoma | Causa provável |
|---|---|
| `401` / tela pede chave | `HELPDESK_API_KEY` ausente ou divergente entre `.env` e o navegador |
| Compose falha no start | faltam `HELPDESK_API_KEY` ou `POSTGRES_PASSWORD` no `.env` da raiz |
| API sem `/docs` | esperado — `ENABLE_DOCS=true` só para debug |
| `429` | rate limit — aguarde ~1 minuto |
| `403` ao criar ticket | `draft_token` inválido — refaça a triagem |
