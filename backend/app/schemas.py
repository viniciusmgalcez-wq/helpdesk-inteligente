from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class TriageRequest(BaseModel):
    description: str = Field(min_length=10, max_length=4000)


class TriageResponse(BaseModel):
    urgency: Literal["low", "medium", "high", "critical"]
    category: Literal["hardware", "software", "rede", "acesso", "outros"]
    equipment: str
    summary: str
    suggested_solution: str
    confidence: float
    model: str
    team: str
    team_description: str


class TicketCreate(BaseModel):
    description: str = Field(min_length=10, max_length=4000)
    urgency: Literal["low", "medium", "high", "critical"]
    category: Literal["hardware", "software", "rede", "acesso", "outros"]
    equipment: str
    summary: str
    suggested_solution: str
    confidence: float = Field(ge=0.0, le=1.0)
    model: str = ""
    team: str = ""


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
