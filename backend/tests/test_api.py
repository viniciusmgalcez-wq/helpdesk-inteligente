"""Testes de endpoint com httpx contra banco SQLite isolado por teste."""

from types import SimpleNamespace
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.config import get_settings
from app.db import Base
from app.security import rate_limiter

API_KEY = "test-secret-key-for-unit-tests"
AUTH = {"X-API-Key": API_KEY}


@pytest.fixture
async def client(tmp_path, monkeypatch):
    test_engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path}/test.db")
    monkeypatch.setattr("app.db.engine", test_engine)
    monkeypatch.setattr(
        "app.db.SessionLocal", async_sessionmaker(test_engine, expire_on_commit=False)
    )
    monkeypatch.setenv("HELPDESK_API_KEY", API_KEY)
    monkeypatch.setenv("RATE_LIMIT_TRIAGE_PER_MINUTE", "1000")
    monkeypatch.setenv("RATE_LIMIT_WRITE_PER_MINUTE", "1000")
    monkeypatch.setenv("RATE_LIMIT_READ_PER_MINUTE", "1000")
    get_settings.cache_clear()
    rate_limiter._hits.clear()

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
    get_settings.cache_clear()
    rate_limiter._hits.clear()


async def triage(client: AsyncClient, description: str) -> dict:
    resp = await client.post("/api/triage", headers=AUTH, json={"description": description})
    assert resp.status_code == 200, resp.text
    return resp.json()


async def create_ticket_from_triage(client: AsyncClient, description: str, **overrides) -> dict:
    data = await triage(client, description)
    payload = {
        "description": description,
        "urgency": data["urgency"],
        "category": data["category"],
        "equipment": data["equipment"],
        "summary": data["summary"],
        "suggested_solution": data["suggested_solution"],
        "confidence": data["confidence"],
        "model": data["model"],
        "draft_token": data["draft_token"],
        **overrides,
    }
    resp = await client.post("/api/tickets", headers=AUTH, json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


class TestHealth:
    async def test_health_is_public(self, client):
        resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


class TestAuth:
    async def test_triage_without_key_401(self, client):
        resp = await client.post(
            "/api/triage", json={"description": "Notebook nao liga e a fonte parece queimada"}
        )
        assert resp.status_code == 401

    async def test_list_without_key_401(self, client):
        resp = await client.get("/api/tickets")
        assert resp.status_code == 401

    async def test_wrong_key_401(self, client):
        resp = await client.get("/api/tickets", headers={"X-API-Key": "wrong"})
        assert resp.status_code == 401


class TestTriageEndpoint:
    async def test_triage_returns_structured_result(self, client):
        data = await triage(client, "A impressora do 3 andar nao imprime e pisca luz vermelha")
        assert data["urgency"] in ("low", "medium", "high", "critical")
        assert data["category"] in ("hardware", "software", "rede", "acesso", "outros")
        assert 0.0 <= data["confidence"] <= 1.0
        assert data["model"] == "heuristic-fallback"
        assert len(data["draft_token"]) == 64

    async def test_triage_routes_to_team(self, client):
        data = await triage(client, "O wifi do escritorio esta caindo toda hora")
        assert data["category"] == "rede"
        assert data["team"] == "Infraestrutura — Equipe de Rede"
        assert data["team_description"]

    async def test_triage_rejects_short_description(self, client):
        resp = await client.post(
            "/api/triage", headers=AUTH, json={"description": "curto"}
        )
        assert resp.status_code == 422


class TestTicketsEndpoint:
    async def test_create_and_get_ticket(self, client):
        ticket = await create_ticket_from_triage(
            client, "Notebook nao liga e a fonte parece queimada"
        )
        assert ticket["team"] == "Infraestrutura — Suporte de Hardware"
        assert ticket["status"] == "open"

        resp = await client.get(f"/api/tickets/{ticket['id']}", headers=AUTH)
        assert resp.status_code == 200
        assert resp.json()["id"] == ticket["id"]

    async def test_create_rejects_forged_draft(self, client):
        data = await triage(client, "Notebook nao liga e a fonte parece queimada")
        resp = await client.post(
            "/api/tickets",
            headers=AUTH,
            json={
                "description": "Notebook nao liga e a fonte parece queimada",
                "urgency": "critical",
                "category": data["category"],
                "equipment": data["equipment"],
                "summary": "FORGED",
                "suggested_solution": data["suggested_solution"],
                "confidence": data["confidence"],
                "model": "attacker",
                "draft_token": data["draft_token"],
            },
        )
        assert resp.status_code == 403

    async def test_create_ignores_client_team_field(self, client):
        """Schema não aceita team; roteamento é só no servidor."""
        data = await triage(client, "Preciso de acesso ao sistema ERP apos troca de senha")
        resp = await client.post(
            "/api/tickets",
            headers=AUTH,
            json={
                "description": "Preciso de acesso ao sistema ERP apos troca de senha",
                "urgency": data["urgency"],
                "category": data["category"],
                "equipment": data["equipment"],
                "summary": data["summary"],
                "suggested_solution": data["suggested_solution"],
                "confidence": data["confidence"],
                "model": data["model"],
                "draft_token": data["draft_token"],
                "team": "Equipe Fantasma",
            },
        )
        # extra field ignored by pydantic default, or 422 if forbid — either way no custom team
        if resp.status_code == 201:
            team = resp.json()["team"]
            assert team != "Equipe Fantasma"
            assert any(p in team for p in ("Suporte N1", "Infraestrutura", "Aplicações"))
        else:
            assert resp.status_code == 422

    async def test_list_with_filters(self, client):
        await create_ticket_from_triage(
            client, "O sistema ERP crashou e nao abre para ninguem na producao"
        )
        await create_ticket_from_triage(
            client, "Tenho uma duvida sobre como gerar o relatorio mensal no sistema"
        )

        resp = await client.get("/api/tickets", headers=AUTH, params={"urgency": "critical"})
        assert resp.status_code == 200
        for t in resp.json():
            assert t["urgency"] == "critical"

    async def test_patch_status(self, client):
        ticket = await create_ticket_from_triage(
            client, "Notebook nao liga e a fonte parece queimada"
        )
        resp = await client.patch(
            f"/api/tickets/{ticket['id']}",
            headers=AUTH,
            json={"status": "in_progress"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "in_progress"

    async def test_patch_invalid_status_rejected(self, client):
        ticket = await create_ticket_from_triage(
            client, "Notebook nao liga e a fonte parece queimada"
        )
        resp = await client.patch(
            f"/api/tickets/{ticket['id']}",
            headers=AUTH,
            json={"status": "cancelado"},
        )
        assert resp.status_code == 422

    async def test_get_unknown_ticket_404(self, client):
        resp = await client.get(f"/api/tickets/{uuid4()}", headers=AUTH)
        assert resp.status_code == 404

    async def test_get_invalid_uuid_422(self, client):
        resp = await client.get("/api/tickets/nao-e-um-uuid", headers=AUTH)
        assert resp.status_code == 422

    async def test_rejects_oversized_equipment(self, client):
        data = await triage(client, "Notebook nao liga e a fonte parece queimada")
        resp = await client.post(
            "/api/tickets",
            headers=AUTH,
            json={
                "description": "Notebook nao liga e a fonte parece queimada",
                "urgency": data["urgency"],
                "category": data["category"],
                "equipment": "A" * 300,
                "summary": data["summary"],
                "suggested_solution": data["suggested_solution"],
                "confidence": data["confidence"],
                "model": data["model"],
                "draft_token": data["draft_token"],
            },
        )
        assert resp.status_code in (403, 422)


class TestDocsDisabled:
    async def test_docs_hidden_by_default(self, client):
        assert (await client.get("/docs")).status_code == 404
        assert (await client.get("/openapi.json")).status_code == 404
