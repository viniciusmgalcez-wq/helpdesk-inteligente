# Helpdesk Inteligente — Triagem e Roteamento Automático de Chamados

[![CI](https://github.com/viniciusmgalcez-wq/helpdesk-inteligente/actions/workflows/ci.yml/badge.svg)](https://github.com/viniciusmgalcez-wq/helpdesk-inteligente/actions/workflows/ci.yml)

Projeto 2 — O usuário descreve o problema em texto livre; a IA classifica **urgência** e **categoria**, extrai o **equipamento afetado** em JSON e **sugere uma solução imediata** antes de abrir o ticket.

## Destaque técnico

**Structured Outputs (JSON confiável, sem alucinação de schema)** — a chamada ao modelo usa `response_format: json_schema` com `strict: true`, então a resposta da IA sempre respeita o contrato definido em `backend/app/triage.py`. Sem parsing frágil, sem regex, sem "JSON quase válido".

## Stack

| Camada | Tecnologia |
|---|---|
| Backend | FastAPI (Python 3.12), SQLAlchemy 2 async, Pydantic v2 |
| Banco | PostgreSQL (fallback automático para SQLite em dev) |
| Frontend | React + Vite + TypeScript + Tailwind CSS |
| IA | Nemotron (NVIDIA) via OpenRouter, Structured Outputs |

## Funcionalidades

- **Triagem automática**: urgência (baixa/média/alta/crítica), categoria, equipamento afetado, resumo e nível de confiança.
- **Sugestão imediata**: a IA propõe uma solução rápida antes da abertura do ticket — muitos chamados nem precisam virar ticket.
- **Abertura de ticket**: a triagem aprovada é persistida no PostgreSQL com todo o contexto estruturado.
- **Painel de tickets**: lista de chamados abertos com filtros visuais por urgência e categoria.
- **Modo demo**: sem `OPENROUTER_API_KEY`, o backend usa um triador heurístico local — toda a UI continua funcional.

## Como rodar

### Docker (stack completa — recomendado)

Sobe tudo com um comando: PostgreSQL + API + frontend servido pelo nginx.

```bash
docker compose up -d --build
```

- Frontend: http://localhost:8080
- API: http://localhost:8000/docs
- Para usar a IA real, crie um arquivo `.env` na raiz com `OPENROUTER_API_KEY=sua-chave` antes de subir.

### 1. Backend (local, sem Docker)

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # opcional: preencha OPENROUTER_API_KEY
uvicorn app.main:app --reload --port 8000
```

Documentação interativa: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Acesse http://localhost:5173

### 3. PostgreSQL (opcional, produção)

```bash
docker compose up -d db
# no backend/.env: DATABASE_URL=postgresql+asyncpg://helpdesk:helpdesk@localhost:5432/helpdesk
```

Sem `DATABASE_URL`, o backend usa SQLite local (`./helpdesk.db`) — zero configuração para demonstrar.

## Estrutura

```
helpdesk-inteligente/
├── backend/            # FastAPI + SQLAlchemy + OpenRouter
│   └── app/
│       ├── main.py     # app, CORS, rotas
│       ├── triage.py   # structured outputs + fallback heurístico
│       ├── models.py   # modelo Ticket
│       └── routers/    # /api/triage, /api/tickets
├── frontend/           # React + Vite + Tailwind
├── docs/               # arquitetura, API, setup
├── .claude/skills/     # skills de projeto (schema e workflow)
└── docker-compose.yml  # PostgreSQL
```

## Documentação

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — decisões de arquitetura e fluxo de triagem
- [docs/API.md](docs/API.md) — contrato dos endpoints
- [docs/SETUP.md](docs/SETUP.md) — setup detalhado, variáveis de ambiente, solução de problemas

## Skills de projeto

- `.claude/skills/helpdesk-schema` — regras do JSON de triagem (fonte da verdade do contrato IA ↔ backend ↔ frontend)
- `.claude/skills/dev-workflow` — comandos de dev, testes e checklist de PR
