# API

Base URL: `http://127.0.0.1:8000/api` (ou via nginx em `/api` na porta 8080).

Todas as rotas `/api/*` exigem autenticação:

```
X-API-Key: <HELPDESK_API_KEY>
```

(ou `Authorization: Bearer <HELPDESK_API_KEY>`).

`/health` é público. OpenAPI (`/docs`) só com `ENABLE_DOCS=true`.

## POST /api/triage

Classifica um chamado em texto livre. Não persiste nada. Rate limit: triagem/minuto.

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
  "summary": "Impressora travada com LED vermelho piscando.",
  "suggested_solution": "Desligue a impressora da tomada por 30 segundos e ligue novamente.",
  "confidence": 0.87,
  "model": "nvidia/nemotron-3.5-lightning",
  "team": "Infraestrutura — Suporte de Hardware",
  "team_description": "Manutenção e troca de equipamentos físicos",
  "draft_token": "a1b2c3..."
}
```

- `team` / `team_description`: roteados deterministicamente pela categoria (não vêm da IA)
- `draft_token`: HMAC do rascunho — obrigatório em `POST /api/tickets`

**Erros**: `401` sem key · `422` descrição inválida · `429` rate limit

## POST /api/tickets

Abre um ticket a partir de uma triagem **íntegra** (mesmo conteúdo + `draft_token`).

A equipe é **sempre** recalculada no servidor; o cliente não escolhe fila.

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
  "model": "nvidia/nemotron-3.5-lightning",
  "draft_token": "a1b2c3..."
}
```

**Erros**: `403` token inválido/adulterado · `401` · `422` · `429`

**Response 201** — ticket completo (`id`, `status`, `team`, `created_at`, …).

## GET /api/tickets

Lista tickets (mais recentes primeiro). Query: `urgency`, `category`, `status`, `limit` (1–200, padrão 50).

## GET /api/tickets/{id}

Detalhe. `404` se não existir.

## PATCH /api/tickets/{id}

`{ "status": "open" | "in_progress" | "resolved" }`

## GET /health

`{ "status": "ok" }` — público, sem API key.
