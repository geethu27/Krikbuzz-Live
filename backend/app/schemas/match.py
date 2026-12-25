"""Match and scoreboard schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class BatterStats(BaseModel):
    """Batting statistics for a player in the current innings."""

    name: str
    runs: int
    balls: int
    fours: int
    sixes: int
    strike_rate: float
    is_out: bool = False


class BowlerStats(BaseModel):
    """Bowling statistics for a bowler in the current innings."""

    name: str
    overs: str
    maidens: int
    runs: int
    wickets: int
    economy: float


class BallOut(BaseModel):
    """Single delivery event representation."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    match_id: str
    seq: int
    innings: int
    over_number: int
    ball_number: int
    batter: str
    bowler: str
    batter_runs: int
    extras: int
    extra_type: Optional[str] = None
    total_runs: int
    is_wicket: bool
    is_legal: bool
    commentary: Optional[str] = None
    created_at: datetime


class BallsResponse(BaseModel):
    """Response for GET /api/matches/{id}/balls."""

    balls: List[BallOut]


class MatchOut(BaseModel):
    """Match summary and live scoreboard state."""

    id: str
    team_a: str
    team_b: str
    team_a_short: str
    team_b_short: str
    batting_team: str
    bowling_team: str
    status: str
    current_innings: int
    total_runs: int
    wickets: int
    legal_balls: int
    overs: str
    run_rate: float
    first_innings_runs: Optional[int] = None
    first_innings_wickets: Optional[int] = None
    first_innings_overs: Optional[str] = None
    target_runs: Optional[int] = None
    runs_needed: Optional[int] = None
    balls_remaining: Optional[int] = None
    required_run_rate: Optional[float] = None
    current_striker: Optional[BatterStats] = None
    non_striker: Optional[BatterStats] = None
    current_bowler: Optional[BowlerStats] = None
    batting_card: List[BatterStats] = []
    bowling_card: List[BowlerStats] = []
    playing_xi: Dict[str, List[str]] = {}
    fall_of_wickets: List[str] = []
    partnerships: List[str] = []
    recent_overs: List[Dict[str, Any]] = []
    current_over_balls: List[BallOut] = []
    recent_balls: List[BallOut] = []
    result_summary: Optional[str] = None
    created_at: datetime


class MatchesResponse(BaseModel):
    """Response for GET /api/matches."""

    matches: List[MatchOut]
