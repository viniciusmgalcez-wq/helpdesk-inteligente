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

## Regras

- `TRIAGE_SCHEMA` usa `strict: true` e `additionalProperties: false` em todos os objetos. Todo campo é `required`.
- Nunca renomeie um campo sem atualizar os 3 lugares + o fallback heurístico.
- Critérios de urgência (mantê-los iguais no prompt, no fallback e nos testes):
  - `critical`: produção parada, servidor indisponível, múltiplos usuários afetados, risco de segurança ou perda de dados.
  - `high`: bloqueio de trabalho de um usuário ou grupo, sem alternativa.
  - `medium`: degradação com alternativa (workaround) ou equipamento secundário.
  - `low`: dúvidas, pedidos de melhoria, itens sem pressa.
- O fallback heurístico (`HeuristicTriage`) deve devolver exatamente o mesmo schema, com `model = "heuristic-fallback"`.
- O campo `team` **não vem da IA**: é roteado deterministicamente por `categoria` em `backend/app/routing.py` (`route_ticket`). Não adicione `team` ao `TRIAGE_SCHEMA`.
- Ao mudar o schema, rode `pytest backend/ -v` e `npm run build` no frontend.
