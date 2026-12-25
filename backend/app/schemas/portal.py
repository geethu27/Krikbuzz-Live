"""Pydantic schemas for Teams, Players, Schedules, Archives, and Gallery."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class PlayerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    team_id: str
    name: str
    image_url: str
    role: str
    batting_style: str
    bowling_style: Optional[str] = None
    country: str
    bio: Optional[str] = None


class TeamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    short_name: str
    country: str
    flag_url: str
    logo_url: str
    description: str


class ScheduleOut(BaseModel):
    id: str
    team_a: TeamOut
    team_b: TeamOut
    match_date: datetime
    venue: str
    format: str
    tournament: str
    status: str
    is_sample: bool


class ArchiveSummaryOut(BaseModel):
    id: str
    team_a: TeamOut
    team_b: TeamOut
    match_date: datetime
    winner: str
    result: str
    tournament: str
    format: str
    venue: str
    is_sample: bool


class ArchiveDetailOut(ArchiveSummaryOut):
    scorecard: Dict[str, Any]


class GalleryImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    image_url: str
    category: str
    team_id: Optional[str] = None
    player_id: Optional[str] = None
    match_id: Optional[str] = None
    description: str
    team_name: Optional[str] = None
    player_name: Optional[str] = None


class TeamDetailOut(TeamOut):
    players: List[PlayerOut]
    upcoming_fixtures: List[ScheduleOut]
    recent_results: List[ArchiveSummaryOut]


class PlayerDetailOut(PlayerOut):
    team: TeamOut
    gallery: List[GalleryImageOut]


class ScheduleDetailOut(ScheduleOut):
    team_a_squad: List[PlayerOut]
    team_b_squad: List[PlayerOut]
