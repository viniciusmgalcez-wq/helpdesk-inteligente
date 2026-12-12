from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app import db as db_module
from app.config import get_settings
from app.routers import helpdesk


async def _ensure_team_column() -> None:
    """Migração leve: adiciona tickets.team e preenche tickets antigos pela categoria."""
    if db_module.engine.dialect.name == "postgresql":
        stmt = "ALTER TABLE tickets ADD COLUMN IF NOT EXISTS team VARCHAR(128) NOT NULL DEFAULT ''"
        async with db_module.engine.begin() as conn:
            await conn.execute(text(stmt))
    else:
        try:
            async with db_module.engine.begin() as conn:
                await conn.execute(
                    text("ALTER TABLE tickets ADD COLUMN team VARCHAR(128) NOT NULL DEFAULT ''")
                )
        except Exception:
            pass  # coluna já existe
    async with db_module.engine.begin() as conn:
        await conn.execute(
            text(
                "UPDATE tickets SET team = CASE category"
                " WHEN 'hardware' THEN 'Infraestrutura — Suporte de Hardware'"
                " WHEN 'rede' THEN 'Infraestrutura — Equipe de Rede'"
                " WHEN 'software' THEN 'Aplicações — Suporte N2'"
                " WHEN 'acesso' THEN 'Suporte N1 — Acessos e Permissões'"
                " ELSE 'Suporte N1 — Geral' END"
                " WHERE team = ''"
            )
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with db_module.engine.begin() as conn:
        await conn.run_sync(db_module.Base.metadata.create_all)
    await _ensure_team_column()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Helpdesk Inteligente",
        description="Triagem e roteamento automático de chamados com IA (Structured Outputs).",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(helpdesk.router)

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
