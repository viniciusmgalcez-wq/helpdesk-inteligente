# API

Base URL: `http://localhost:8000/api`

Docs interativas (Swagger): `http://localhost:8000/docs`

## POST /api/triage

Classifica um chamado em texto livre. Não persiste nada.

**Request**

```json
{ "description": "A impressora do 3º andar não imprime e pisca luz vermelha" }
```

**Response 200**

```json
{
  "urgency": "medium",
  "category": "hardware",
  "equipment": "Impressora do 3º andar",
  "summary": "Impressora travada com LED vermelho piscando, sem resposta a comandos de impressão.",
  "suggested_solution": "Desligue a impressora da tomada por 30 segundos e ligue novamente. Se o LED continuar vermelho, verifique atolamento de papel na bandeja traseira.",
  "confidence": 0.87,
  "model": "nvidia/nemotron-3.5-lightning",
  "team": "Infraestrutura — Suporte de Hardware",
  "team_description": "Manutenção e troca de equipamentos físicos"
}
```

Campos:

- `urgency`: `low` | `medium` | `high` | `critical`
- `category`: `hardware` | `software` | `rede` | `acesso` | `outros`
- `confidence`: 0.0–1.0
- `model`: modelo usado (`"heuristic-fallback"` quando a IA não foi acionada)
- `team` / `team_description`: equipe responsável, roteada **deterministicamente** pela categoria (`backend/app/routing.py`) — não vem da IA, logo nunca é alucinado

**Erros**: `422` descrição vazia ou muito curta (< 10 caracteres).

## POST /api/tickets

Abre um ticket a partir de uma triagem.

**Request**

```json
{
  "description": "A impressora do 3º andar não imprime...",
  "urgency": "medium",
  "category": "hardware",
  "equipment": "Impressora do 3º andar",
  "summary": "Impressora travada...",
  "suggested_solution": "Desligue da tomada por 30s...",
  "confidence": 0.87,
  "team": ""
}
```

`team` é opcional: vazio → o backend roteia pela categoria; preenchido → usa o valor enviado.

**Response 201** — ticket completo:

```json
{
  "id": "3f8c2a1e-...",
  "description": "...",
  "urgency": "medium",
  "category": "hardware",
  "equipment": "Impressora do 3º andar",
  "summary": "...",
  "suggested_solution": "...",
  "confidence": 0.87,
  "status": "open",
  "created_at": "2026-12-30T12:00:00Z"
}
```

## GET /api/tickets

Lista tickets, mais recentes primeiro. Query params opcionais: `urgency`, `category`, `status`, `limit` (padrão 50).

**Response 200** — array de tickets (mesmo schema do POST).

## GET /api/tickets/{id}

Detalhe de um ticket. `404` se não existir.

## PATCH /api/tickets/{id}

Atualiza o status do ticket: `{ "status": "in_progress" | "resolved" }`.

## GET /health

`{ "status": "ok" }` — usado por monitoramento.
