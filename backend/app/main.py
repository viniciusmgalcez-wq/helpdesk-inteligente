from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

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


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault(
            "Permissions-Policy",
            "geolocation=(), microphone=(), camera=()",
        )
        response.headers.setdefault("Cache-Control", "no-store")
        return response


def create_app() -> FastAPI:
    settings = get_settings()
    docs_url = "/docs" if settings.enable_docs else None
    redoc_url = "/redoc" if settings.enable_docs else None
    openapi_url = "/openapi.json" if settings.enable_docs else None

    app = FastAPI(
        title="Helpdesk Inteligente",
        description="Triagem e roteamento automático de chamados com IA (Structured Outputs).",
        version="1.0.1",
        lifespan=lifespan,
        docs_url=docs_url,
        redoc_url=redoc_url,
        openapi_url=openapi_url,
    )
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-API-Key"],
    )
    app.include_router(helpdesk.router)

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
