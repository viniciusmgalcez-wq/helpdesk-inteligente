---
name: helpdesk-schema
description: Contrato do JSON de triagem do Helpdesk Inteligente. Use ao modificar o schema de structured outputs, os modelos Pydantic, os tipos TypeScript do frontend ou os prompts de classificação.
---

# Contrato de triagem — Helpdesk Inteligente

O JSON de triagem é o contrato central do sistema. Ele existe em três lugares que
**devem permanecer idênticos**:

1. `backend/app/triage.py` → `TRIAGE_SCHEMA` (JSON Schema enviado ao OpenRouter) e `TriageResult` (Pydantic)
2. `frontend/src/lib/types.ts` → tipo `TriageResult`
3. `docs/API.md` → documentação

## Schema canônico

| Campo | Tipo | Valores |
|---|---|---|
| `urgency` | string enum | `low`, `medium`, `high`, `critical` |
| `category` | string enum | `hardware`, `software`, `rede`, `acesso`, `outros` |
| `equipment` | string | nome do equipamento afetado, específico (ex.: "Impressora do 3º andar") |
| `summary` | string | resumo do problema em 1–2 frases |
| `suggested_solution` | string | solução imediata acionável que o usuário pode tentar antes do ticket |
| `confidence` | number | 0.0–1.0 |

Campos **fora** do schema da IA (só API/UI):

| Campo | Origem |
|---|---|
| `team` / `team_description` | `route_ticket(category)` no servidor |
| `draft_token` | HMAC do rascunho (`app/security.py`) — obrigatório em `POST /api/tickets` |
| `model` | nome do modelo ou `heuristic-fallback` |

## Regras

- `TRIAGE_SCHEMA` usa `strict: true` e `additionalProperties: false` em todos os objetos. Todo campo é `required`.
- Nunca renomeie um campo sem atualizar os 3 lugares + o fallback heurístico.
- Critérios de urgência (mantê-los iguais no prompt, no fallback e nos testes):
  - `critical`: produção parada, servidor indisponível, múltiplos usuários afetados, risco de segurança ou perda de dados.
  - `high`: bloqueio de trabalho de um usuário ou grupo, sem alternativa.
  - `medium`: degradação com alternativa (workaround) ou equipamento secundário.
  - `low`: dúvidas, pedidos de melhoria, itens sem pressa.
- O fallback heurístico deve devolver o mesmo schema, com `model = "heuristic-fallback"`.
- O campo `team` **não vem da IA** nem do cliente: sempre `route_ticket` no servidor.
- `POST /api/tickets` rejeita payload sem `draft_token` válido (anti-adulteração).
- Limites de texto: equipment 255, summary 2000, suggested_solution 4000, description 4000.
- Ao mudar o schema, rode `pytest` no backend e `npm run build` no frontend.
