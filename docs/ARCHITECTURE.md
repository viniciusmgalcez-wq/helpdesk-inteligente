# Arquitetura

## Visão geral

```
┌─────────────┐      POST /api/triage       ┌──────────────────┐
│  Frontend   │ ───────────────────────────▶│   FastAPI         │
│  React/Vite │                             │                   │
│  Tailwind   │ ◀───────────────────────────│  triage.py        │
└─────────────┘   JSON estruturado validado │  (schema strict)  │
       │                                    └────────┬──────────┘
       │ Abrir ticket                                │
       ▼                                             ▼
┌─────────────┐                            ┌──────────────────┐
│ POST /api/  │───────────────────────────▶│  PostgreSQL       │
│ tickets     │      SQLAlchemy async       │  (tabela tickets) │
└─────────────┘                            └──────────────────┘
```

## Fluxo de triagem

1. Usuário descreve o problema em texto livre na tela inicial.
2. Frontend chama `POST /api/triage` com `{ "description": "..." }`.
3. Backend monta um prompt de sistema com as regras de negócio (categorias e critérios de urgência) e chama o OpenRouter apontando para um modelo Nemotron, com `response_format: { type: "json_schema", json_schema: { strict: true, schema: TRIAGE_SCHEMA } }`.
4. A resposta é validada por Pydantic (`TriageResult`). Se o modelo falhar ou não houver API key, entra o **triador heurístico** (`HeuristicTriage`), que classifica por palavras-chave — garante que a demo nunca quebra.
5. Frontend exibe o resultado: badges de urgência/categoria, card do equipamento, barra de confiança e painel de sugestão imediata.
6. Usuário confirma → `POST /api/tickets` persiste o ticket completo no banco.

## Structured Outputs — por que é o destaque

Sem structured outputs, integrar LLM em pipeline de dados significa: `json.loads` com try/except, regex para extrair JSON de dentro de markdown, e validação manual. Com `json_schema` + `strict: true`:

- O provedor **garante** que a saída respeita o schema (constraints em nível de decodificação, não de prompt).
- O schema é a **fonte única de verdade**: o mesmo objeto Python (`TRIAGE_SCHEMA` + `TriageResult`) define o contrato entre IA, backend e frontend.
- Mudanças de modelo não afetam o contrato — só o prompt.

## Roteamento para equipes

O roteamento é **determinístico** (`backend/app/routing.py`): a categoria classificada
pela IA mapeia para uma equipe fixa — nunca pela IA, então não há alucinação e a regra
é auditável.

| Categoria | Equipe |
|---|---|
| `hardware` | Infraestrutura — Suporte de Hardware |
| `rede` | Infraestrutura — Equipe de Rede |
| `software` | Aplicações — Suporte N2 |
| `acesso` | Suporte N1 — Acessos e Permissões |
| `outros` | Suporte N1 — Geral |

A equipe aparece no resultado da triagem (`team`, `team_description`) e é persistida na
coluna `tickets.team` na abertura do ticket.

## Modelo de dados

`tickets`

| Coluna | Tipo | Descrição |
|---|---|---|
| id | UUID | PK |
| description | Text | texto original do usuário |
| urgency | Enum | low / medium / high / critical |
| category | String | categoria classificada |
| equipment | String | equipamento afetado |
| summary | Text | resumo gerado pela IA |
| suggested_solution | Text | sugestão imediata |
| team | String | equipe responsável (roteamento determinístico por categoria) |
| confidence | Float | confiança da classificação (0–1) |
| status | Enum | open / in_progress / resolved |
| created_at | DateTime | timestamp |

## Decisões e trade-offs

- **SQLite por padrão em dev**: a barreira para rodar a demo é zero. Em produção, `DATABASE_URL` aponta para PostgreSQL (asyncpg). O código é idêntico — SQLAlchemy abstrai.
- **Fallback heurístico**: mantém o produto demonstrável offline e serve de degradação graciosa se a API de IA cair.
- **Sem fila de jobs**: o escopo é triagem síncrona (< 5 s). Volume alto exigiria fila (Celery/ARQ) — fora do escopo do projeto.
