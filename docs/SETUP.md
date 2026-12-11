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
| `OPENROUTER_MODEL` | não | `nvidia/nemotron-3.5-lightning` | modelo Nemotron na OpenRouter (use uma variante paga — as `:free` não suportam `json_schema`) |
| `DATABASE_URL` | não | `sqlite+aiosqlite:///./helpdesk.db` | use `postgresql+asyncpg://helpdesk:helpdesk@localhost:5432/helpdesk` com Docker |
| `CORS_ORIGINS` | não | `http://localhost:5173` | origens liberadas, separadas por vírgula |

## Passo a passo

### Docker (stack completa)

```bash
# opcional: habilita a IA real (Nemotron via OpenRouter)
echo 'OPENROUTER_API_KEY=sua-chave' > .env

docker compose up -d --build
```

Serviços: `db` (PostgreSQL 16), `api` (FastAPI na 8000), `web` (nginx na 8080 servindo o build do React e fazendo proxy de `/api` para a API).

| URL | Descrição |
|---|---|
| http://localhost:8080 | Frontend |
| http://localhost:8080/docs | Swagger da API (via proxy) |
| http://localhost:8000 | API direta |

Comandos úteis:

```bash
docker compose ps                    # status dos serviços
docker compose logs -f api           # logs da API
docker compose down                  # parar (mantém dados)
docker compose down -v               # parar e apagar o volume do banco
```

### PostgreSQL via Docker (modo local do backend)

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
