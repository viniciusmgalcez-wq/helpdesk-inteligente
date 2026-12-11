from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models import Ticket, TicketStatus, Urgency
from app.routing import route_ticket
from app.schemas import TicketCreate, TicketOut, TicketStatusUpdate, TriageRequest, TriageResponse
from app.triage import triage as run_triage

router = APIRouter(prefix="/api", tags=["helpdesk"])


@router.post("/triage", response_model=TriageResponse)
async def classify_ticket(body: TriageRequest) -> TriageResponse:
    result = await run_triage(body.description)
    team = route_ticket(result.category)
    return TriageResponse(**result.model_dump(), team=team.name, team_description=team.description)


@router.post("/tickets", response_model=TicketOut, status_code=201)
async def create_ticket(body: TicketCreate, db: AsyncSession = Depends(get_db)) -> Ticket:
    data = body.model_dump()
    if not data.get("team"):
        data["team"] = route_ticket(body.category).name
    ticket = Ticket(**data)
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return ticket


@router.get("/tickets", response_model=list[TicketOut])
async def list_tickets(
    urgency: Urgency | None = Query(default=None),
    category: str | None = Query(default=None),
    status: TicketStatus | None = Query(default=None),
    limit: int = Query(default=50, le=200),
    db: AsyncSession = Depends(get_db),
) -> list[Ticket]:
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
async def get_ticket(ticket_id: UUID, db: AsyncSession = Depends(get_db)) -> Ticket:
    ticket = await db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")
    return ticket


@router.patch("/tickets/{ticket_id}", response_model=TicketOut)
async def update_ticket_status(
    ticket_id: UUID, body: TicketStatusUpdate, db: AsyncSession = Depends(get_db)
) -> Ticket:
    ticket = await db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket não encontrado")
    ticket.status = TicketStatus(body.status)
    await db.commit()
    await db.refresh(ticket)
    return ticket
