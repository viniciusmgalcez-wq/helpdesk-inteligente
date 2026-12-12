"""Testes de endpoint com httpx contra banco SQLite isolado por teste."""

from types import SimpleNamespace
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db import Base


@pytest.fixture
async def client(tmp_path, monkeypatch):
    test_engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path}/test.db")
    monkeypatch.setattr("app.db.engine", test_engine)
    monkeypatch.setattr(
        "app.db.SessionLocal", async_sessionmaker(test_engine, expire_on_commit=False)
    )
    monkeypatch.setattr(
        "app.triage.get_settings",
        lambda: SimpleNamespace(openrouter_api_key="", openrouter_model="test-model"),
    )

    from app.main import app

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    await test_engine.dispose()


TICKET_PAYLOAD = {
    "description": "Notebook nao liga e a fonte parece queimada",
    "urgency": "high",
    "category": "hardware",
    "equipment": "Notebook Dell",
    "summary": "Notebook sem energia",
    "suggested_solution": "Testar outra tomada e fonte",
    "confidence": 0.9,
    "model": "heuristic-fallback",
}


async def create_ticket(client: AsyncClient, **overrides) -> dict:
    resp = await client.post("/api/tickets", json={**TICKET_PAYLOAD, **overrides})
    assert resp.status_code == 201
    return resp.json()


class TestHealth:
    async def test_health(self, client):
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


class TestTriageEndpoint:
    async def test_triage_returns_structured_result(self, client):
        resp = await client.post(
            "/api/triage",
            json={"description": "A impressora do 3 andar nao imprime e pisca luz vermelha"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["urgency"] in ("low", "medium", "high", "critical")
        assert data["category"] in ("hardware", "software", "rede", "acesso", "outros")
        assert 0.0 <= data["confidence"] <= 1.0
        assert data["model"] == "heuristic-fallback"

    async def test_triage_routes_to_team(self, client):
        resp = await client.post(
            "/api/triage", json={"description": "O wifi do escritorio esta caindo toda hora"}
        )
        data = resp.json()
        assert data["category"] == "rede"
        assert data["team"] == "Infraestrutura — Equipe de Rede"
        assert data["team_description"]

    async def test_triage_rejects_short_description(self, client):
        resp = await client.post("/api/triage", json={"description": "curto"})
        assert resp.status_code == 422


class TestTicketsEndpoint:
    async def test_create_and_get_ticket(self, client):
        ticket = await create_ticket(client)
        assert ticket["team"] == "Infraestrutura — Suporte de Hardware"
        assert ticket["status"] == "open"

        resp = await client.get(f"/api/tickets/{ticket['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == ticket["id"]

    async def test_create_routes_team_when_empty(self, client):
        ticket = await create_ticket(client, category="acesso", team="")
        assert ticket["team"] == "Suporte N1 — Acessos e Permissões"

    async def test_create_keeps_explicit_team(self, client):
        ticket = await create_ticket(client, team="Equipe Personalizada")
        assert ticket["team"] == "Equipe Personalizada"

    async def test_list_with_filters(self, client):
        await create_ticket(client, urgency="critical", category="software")
        await create_ticket(client, urgency="low", category="outros")

        resp = await client.get("/api/tickets", params={"urgency": "critical"})
        data = resp.json()
        assert len(data) == 1
        assert data[0]["urgency"] == "critical"

        resp = await client.get("/api/tickets", params={"category": "outros"})
        assert {t["category"] for t in resp.json()} == {"outros"}

    async def test_patch_status(self, client):
        ticket = await create_ticket(client)
        resp = await client.patch(
            f"/api/tickets/{ticket['id']}", json={"status": "in_progress"}
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "in_progress"

    async def test_patch_invalid_status_rejected(self, client):
        ticket = await create_ticket(client)
        resp = await client.patch(
            f"/api/tickets/{ticket['id']}", json={"status": "cancelado"}
        )
        assert resp.status_code == 422

    async def test_get_unknown_ticket_404(self, client):
        resp = await client.get(f"/api/tickets/{uuid4()}")
        assert resp.status_code == 404

    async def test_get_invalid_uuid_422(self, client):
        resp = await client.get("/api/tickets/nao-e-um-uuid")
        assert resp.status_code == 422
