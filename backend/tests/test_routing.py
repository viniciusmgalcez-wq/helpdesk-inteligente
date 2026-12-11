"""Testes do roteamento categoria → equipe."""

import pytest

from app.routing import DEFAULT_TEAM, TEAMS, route_ticket


class TestRouting:
    def test_all_categories_have_team(self):
        for category in ("hardware", "software", "rede", "acesso", "outros"):
            team = route_ticket(category)
            assert team.key == category
            assert team.name
            assert team.description

    def test_known_mappings(self):
        assert route_ticket("rede").name.startswith("Infraestrutura")
        assert route_ticket("acesso").name.startswith("Suporte N1")
        assert route_ticket("software").name.startswith("Aplicações")

    def test_unknown_category_falls_back(self):
        assert route_ticket("categoria-inexistente") is DEFAULT_TEAM
        assert route_ticket("") is DEFAULT_TEAM

    def test_teams_registry_complete(self):
        assert set(TEAMS) == {"hardware", "software", "rede", "acesso", "outros"}


class TestTriageResponseRouting:
    @pytest.mark.asyncio
    async def test_triage_includes_team(self, monkeypatch):
        from types import SimpleNamespace

        from app.routers import helpdesk as helpdesk_module
        from app.schemas import TriageRequest

        monkeypatch.setattr(
            "app.triage.get_settings",
            lambda: SimpleNamespace(openrouter_api_key="", openrouter_model="test-model"),
        )
        resp = await helpdesk_module.classify_ticket(
            TriageRequest(description="A impressora do 3 andar nao imprime e pisca luz vermelha")
        )
        assert resp.team == TEAMS["hardware"].name
        assert resp.team_description == TEAMS["hardware"].description
        assert resp.model == "heuristic-fallback"
