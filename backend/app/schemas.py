from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class TriageRequest(BaseModel):
    description: str = Field(min_length=10, max_length=4000)


class TriageResponse(BaseModel):
    urgency: Literal["low", "medium", "high", "critical"]
    category: Literal["hardware", "software", "rede", "acesso", "outros"]
    equipment: str = Field(max_length=255)
    summary: str = Field(max_length=2000)
    suggested_solution: str = Field(max_length=4000)
    confidence: float
    model: str = Field(max_length=128)
    team: str = Field(max_length=128)
    team_description: str = Field(max_length=255)
    draft_token: str


class TicketCreate(BaseModel):
    """Campos da triagem + token HMAC. A equipe é sempre recalculada no servidor."""

    description: str = Field(min_length=10, max_length=4000)
    urgency: Literal["low", "medium", "high", "critical"]
    category: Literal["hardware", "software", "rede", "acesso", "outros"]
    equipment: str = Field(min_length=1, max_length=255)
    summary: str = Field(min_length=1, max_length=2000)
    suggested_solution: str = Field(min_length=1, max_length=4000)
    confidence: float = Field(ge=0.0, le=1.0)
    model: str = Field(default="", max_length=128)
    draft_token: str = Field(min_length=64, max_length=128)


class TicketStatusUpdate(BaseModel):
    status: Literal["open", "in_progress", "resolved"]


class TicketOut(BaseModel):
    id: UUID
    description: str
    urgency: str
    category: str
    equipment: str
    summary: str
    suggested_solution: str
    team: str
    confidence: float
    model: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
