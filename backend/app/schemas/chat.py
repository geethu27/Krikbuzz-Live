"""Fan chat and AI Ask-the-Match schemas."""

from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class ChatCreateRequest(BaseModel):
    """Request payload for POST /api/matches/{id}/chat."""

    text: str = Field(min_length=1, max_length=500)


class ChatMessageOut(BaseModel):
    """Public chat message representation."""

    id: int
    user_id: int
    user_name: str
    match_id: str
    text: str
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    """Response for GET /api/matches/{id}/chat."""

    messages: List[ChatMessageOut]


class AskMatchRequest(BaseModel):
    """Request payload for POST /api/matches/{id}/ask."""

    question: str = Field(min_length=2, max_length=400)


class AskMatchResponse(BaseModel):
    """Response payload for POST /api/matches/{id}/ask."""

    answer: str
