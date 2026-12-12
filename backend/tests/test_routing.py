"""Testes do roteamento categoria → equipe."""

from app.routing import DEFAULT_TEAM, TEAMS, route_ticket
from app.security import sign_ticket_draft
from app.triage import heuristic_triage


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
    def test_triage_includes_team(self):
        description = "A impressora do 3 andar nao imprime e pisca luz vermelha"
        result = heuristic_triage(description)
        team = route_ticket(result.category)
        assert team == TEAMS["hardware"]
        assert result.model == "heuristic-fallback"
        token = sign_ticket_draft(
            description=description,
            urgency=result.urgency,
            category=result.category,
            equipment=result.equipment,
            summary=result.summary,
            suggested_solution=result.suggested_solution,
            confidence=result.confidence,
            model=result.model,
        )
        assert len(token) == 64
