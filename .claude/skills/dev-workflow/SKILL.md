---
name: dev-workflow
description: Comandos de desenvolvimento, testes e checklist de contribuição do Helpdesk Inteligente. Use antes de rodar o projeto, rodar testes ou abrir PR.
---

# Workflow de desenvolvimento

## Subir o ambiente completo

```bash
# 1. Banco (opcional em dev)
docker compose up -d db

# 2. Backend (porta 8000)
cd backend && source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# 3. Frontend (porta 5173) — em outro terminal
cd frontend && npm run dev
```

## Verificações obrigatórias antes de commit/PR

```bash
# Backend: lint + testes
cd backend && ruff check app && pytest -v

# Frontend: tipos + build
cd frontend && npx tsc --noEmit && npm run build
```

## Convenções

- Backend: camadas separadas — `routers/` (HTTP), `triage.py` (IA), `models.py` (banco), `schemas.py` (Pydantic). Nenhuma lógica de IA dentro dos routers.
- Frontend: chamadas de API somente em `src/lib/api.ts`; tipos somente em `src/lib/types.ts`.
- Português nas mensagens de usuário (UI, erros); inglês em código e comentários.
- Nunca commitar `.env` — existe `.env.example` como referência.
- Todo endpoint novo precisa de teste em `backend/tests/`.

## Estrutura de branch/commit

- Branches: `feat/<tema>`, `fix/<tema>`.
- Commits no imperativo, escopo no prefixo quando útil: `feat(api): ...`, `fix(ui): ...`.
