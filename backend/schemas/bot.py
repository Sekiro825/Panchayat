from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class BotQueryRequest(BaseModel):
    society_id: UUID
    query: str = Field(..., min_length=1)
    user_id: Optional[UUID] = None
    query_type: str = Field(default="text")
    asked_secretary: bool = False
    transcript_text: Optional[str] = None


class BotVoiceQueryRequest(BaseModel):
    society_id: UUID
    query: str = Field(..., min_length=1)
    transcript_text: Optional[str] = None
    user_id: Optional[UUID] = None
    asked_secretary: bool = False


class BotSourceReference(BaseModel):
    document_id: UUID
    document_title: str
    section_ref: str
    chunk_index: int
    excerpt: str


class BotInteractionResponse(BaseModel):
    id: UUID
    society_id: UUID
    user_id: Optional[UUID]
    query_text: str
    query_type: str
    transcript_text: Optional[str]
    response_text: str
    confidence: float
    response_time_ms: Optional[int] = None
    sources: list[BotSourceReference] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    helpful: Optional[bool] = None
    feedback_text: Optional[str] = None
    asked_secretary: bool = False
    escalated: bool = False
    escalation_reason: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class BotQueryResponse(BaseModel):
    interaction: BotInteractionResponse
    answer: str
    confidence: float
    escalated: bool
    response_time_ms: int
    sources: list[BotSourceReference] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    confidence_note: str


class BotFeedbackUpdate(BaseModel):
    helpful: Optional[bool] = None
    feedback_text: Optional[str] = None
    asked_secretary: Optional[bool] = None
    escalation_reason: Optional[str] = None


class BotHistoryResponse(BaseModel):
    interactions: list[BotInteractionResponse]


class BotEscalationResponse(BaseModel):
    interactions: list[BotInteractionResponse]
