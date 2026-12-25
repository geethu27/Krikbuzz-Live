"""Prediction and leaderboard schemas."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


BucketType = Literal["0-5", "6-10", "11+"]


class PredictionCreateRequest(BaseModel):
    """Request payload for POST /api/matches/{id}/predictions."""

    innings: int = Field(ge=1, le=2)
    over: int = Field(ge=1, le=20)
    bucket: BucketType


class PredictionOut(BaseModel):
    """Prediction record representation."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    match_id: str
    innings: int
    over_number: int
    bucket: str
    points: int
    status: str
    created_at: datetime


class LeaderboardEntry(BaseModel):
    """Single user's standing on the match leaderboard."""

    rank: int
    user_id: int
    name: str
    total_points: int
    correct_predictions: int
    scored_predictions: int
    accuracy: Optional[float] = None


class LeaderboardResponse(BaseModel):
    """Response for GET /api/matches/{id}/leaderboard."""

    match_id: str
    leaderboard: List[LeaderboardEntry]
