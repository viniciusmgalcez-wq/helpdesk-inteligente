"""Roteamento de tickets: categoria → equipe responsável.

Determinístico de propósito: roteamento não passa pela IA, então não há
risco de alucinação e a regra é auditável. A IA classifica; esta tabela
distribui.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Team:
    key: str
    name: str
    description: str


TEAMS: dict[str, Team] = {
    "hardware": Team(
        key="hardware",
        name="Infraestrutura — Suporte de Hardware",
        description="Manutenção e troca de equipamentos físicos",
    ),
    "rede": Team(
        key="rede",
        name="Infraestrutura — Equipe de Rede",
        description="Conectividade, Wi-Fi, VPN e servidores de rede",
    ),
    "software": Team(
        key="software",
        name="Aplicações — Suporte N2",
        description="Sistemas, programas e banco de dados",
    ),
    "acesso": Team(
        key="acesso",
        name="Suporte N1 — Acessos e Permissões",
        description="Senhas, logins e permissões de usuário",
    ),
    "outros": Team(
        key="outros",
        name="Suporte N1 — Geral",
        description="Triagem inicial e demandas sem categoria definida",
    ),
}

DEFAULT_TEAM = TEAMS["outros"]


def route_ticket(category: str) -> Team:
    return TEAMS.get(category, DEFAULT_TEAM)
