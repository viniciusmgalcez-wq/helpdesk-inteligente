from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from app.db import get_db
from app.models import Ticket, TicketStatus, Urgency
from app.routing import route_ticket
from app.schemas import TicketCreate, TicketOut, TicketStatusUpdate, TriageRequest, TriageResponse
from app.security import enforce_rate_limit, require_api_key, sign_ticket_draft, verify_ticket_draft
from app.triage import sanitize_triage_text
from app.triage import triage as run_triage

router = APIRouter(prefix="/api", tags=["helpdesk"])

ApiKey = Annotated[str, Depends(require_api_key)]
Db = Annotated[AsyncSession, Depends(get_db)]
Cfg = Annotated[Settings, Depends(get_settings)]


@router.post("/triage", response_model=TriageResponse)
async def classify_ticket(
    body: TriageRequest,
    request: Request,
    api_key: ApiKey,
    settings: Cfg,
) -> TriageResponse:
    enforce_rate_limit(
        request,
        scope="triage",
        limit=settings.rate_limit_triage_per_minute,
        api_key=api_key,
    )
    result = await run_triage(body.description)
    team = route_ticket(result.category)
    draft_token = sign_ticket_draft(
        description=body.description,
        urgency=result.urgency,
        category=result.category,
        equipment=result.equipment,
        summary=result.summary,
        suggested_solution=result.suggested_solution,
        confidence=result.confidence,
        model=result.model,
        settings=settings,
    )
    return TriageResponse(
        **result.model_dump(),
        team=team.name,
        team_description=team.description,
        draft_token=draft_token,
    )


@router.post("/tickets", response_model=TicketOut, status_code=201)
async def create_ticket(
    body: TicketCreate,
    request: Request,
    api_key: ApiKey,
    settings: Cfg,
    db: Db,
) -> Ticket:
    enforce_rate_limit(
        request,
        scope="write",
        limit=settings.rate_limit_write_per_minute,
        api_key=api_key,
    )
    if not verify_ticket_draft(
        description=body.description,
        urgency=body.urgency,
        category=body.category,
        equipment=body.equipment,
        summary=body.summary,
        suggested_solution=body.suggested_solution,
        confidence=body.confidence,
        model=body.model,
        draft_token=body.draft_token,
        settings=settings,
    ):
        raise HTTPException(
            status_code=403,
            detail="Rascunho de triagem inválido ou adulterado. Refaça a triagem.",
        )

    # Equipe sempre derivada no servidor — cliente não escolhe fila.
    team = route_ticket(body.category)
    ticket = Ticket(
        description=body.description.strip(),
        urgency=Urgency(body.urgency),
        category=body.category,
        equipment=sanitize_triage_text(body.equipment, 255),
        summary=sanitize_triage_text(body.summary, 2000),
        suggested_solution=sanitize_triage_text(body.suggested_solution, 4000),
        team=team.name,
        confidence=body.confidence,
        model=sanitize_triage_text(body.model, 128),
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return ticket


@router.get("/tickets", response_model=list[TicketOut])
async def list_tickets(
    request: Request,
    api_key: ApiKey,
    settings: Cfg,
    db: Db,
    urgency: Urgency | None = Query(default=None),
    category: str | None = Query(default=None, max_length=64),
    status: TicketStatus | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Ticket]:
    enforce_rate_limit(
        request,
        scope="read",
        limit=settings.rate_limit_read_per_minute,
        api_key=api_key,
    )
    query = select(Ticket).order_by(Ticket.created_at.desc()).limit(limit)
    if urgency:
        query = query.where(Ticket.urgency == urgency)
    if category:
        query = query.where(Ticket.category == category)
    if status:
        query = query.where(Ticket.status == status)
    result = await db.execute(query)
    return list(result.scalars().all())


@router.get("/tickets/{ticket_id}", response_model=TicketOut)
async def get_ticket(
    ticket_id: UUID,
    request: Request,
    api_key: ApiKey,
    settings: Cfg,
    db: Db,
) -> Ticket:
    enforce_rate_limit(
        request,
        scope="read",
        limit=settings.rate_limit_read_per_minute,
        api_key=api_key,
    )
    ticket = await db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")
    return ticket


@router.patch("/tickets/{ticket_id}", response_model=TicketOut)
async def update_ticket_status(
    ticket_id: UUID,
    body: TicketStatusUpdate,
    request: Request,
    api_key: ApiKey,
    settings: Cfg,
    db: Db,
) -> Ticket:
    enforce_rate_limit(
        request,
        scope="write",
        limit=settings.rate_limit_write_per_minute,
        api_key=api_key,
    )
    ticket = await db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")
    ticket.status = TicketStatus(body.status)
    await db.commit()
    await db.refresh(ticket)
    return ticket
