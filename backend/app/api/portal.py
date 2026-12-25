"""Portal API endpoints for Teams, Players, Schedule, Archives, and Gallery."""

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import extract, or_
from sqlalchemy.orm import Session, joinedload

from app.database.session import get_db
from app.models.archived_match import ArchivedMatch
from app.models.gallery_image import GalleryImage
from app.models.player import Player
from app.models.schedule import Schedule
from app.models.team import Team
from app.schemas.portal import (
    ArchiveDetailOut,
    ArchiveSummaryOut,
    GalleryImageOut,
    PlayerDetailOut,
    PlayerOut,
    ScheduleDetailOut,
    ScheduleOut,
    TeamDetailOut,
    TeamOut,
)

router = APIRouter(prefix="/api", tags=["portal"])


def _to_schedule_out(s: Schedule) -> ScheduleOut:
    return ScheduleOut(
        id=s.id,
        team_a=TeamOut.model_validate(s.team_a),
        team_b=TeamOut.model_validate(s.team_b),
        match_date=s.match_date,
        venue=s.venue,
        format=s.format,
        tournament=s.tournament,
        status=s.status,
        is_sample=s.is_sample,
    )


def _to_archive_summary(a: ArchivedMatch) -> ArchiveSummaryOut:
    return ArchiveSummaryOut(
        id=a.id,
        team_a=TeamOut.model_validate(a.team_a),
        team_b=TeamOut.model_validate(a.team_b),
        match_date=a.match_date,
        winner=a.winner,
        result=a.result,
        tournament=a.tournament,
        format=a.format,
        venue=a.venue,
        is_sample=a.is_sample,
    )


@router.get("/teams", response_model=List[TeamOut])
def list_teams(db: Session = Depends(get_db)):
    """List all international cricket teams."""
    teams = db.query(Team).order_by(Team.name.asc()).all()
    return [TeamOut.model_validate(t) for t in teams]


@router.get("/teams/{team_id}", response_model=TeamDetailOut)
def get_team_detail(team_id: str, db: Session = Depends(get_db)):
    """Get team overview, squad, upcoming fixtures, and recent results."""
    team = db.query(Team).filter(Team.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found.")

    players = db.query(Player).filter(Player.team_id == team_id).order_by(Player.name.asc()).all()
    fixtures = (
        db.query(Schedule)
        .filter(or_(Schedule.team_a_id == team_id, Schedule.team_b_id == team_id))
        .order_by(Schedule.match_date.asc())
        .all()
    )
    archives = (
        db.query(ArchivedMatch)
        .filter(or_(ArchivedMatch.team_a_id == team_id, ArchivedMatch.team_b_id == team_id))
        .order_by(ArchivedMatch.match_date.desc())
        .all()
    )
    base = TeamOut.model_validate(team).model_dump()
    return TeamDetailOut(
        **base,
        players=[PlayerOut.model_validate(p) for p in players],
        upcoming_fixtures=[_to_schedule_out(f) for f in fixtures],
        recent_results=[_to_archive_summary(a) for a in archives],
    )


@router.get("/teams/{team_id}/players", response_model=List[PlayerOut])
def list_team_players(team_id: str, db: Session = Depends(get_db)):
    """List all players belonging to a team."""
    team = db.query(Team).filter(Team.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found.")
    players = db.query(Player).filter(Player.team_id == team_id).order_by(Player.name.asc()).all()
    return [PlayerOut.model_validate(p) for p in players]


@router.get("/players", response_model=List[PlayerOut])
def list_players(
    team: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List players with optional team or role filters."""
    q = db.query(Player)
    if team:
        q = q.filter(Player.team_id == team.lower())
    if role:
        q = q.filter(Player.role.ilike(role))
    return [PlayerOut.model_validate(p) for p in q.order_by(Player.name.asc()).all()]


@router.get("/players/{player_id}", response_model=PlayerDetailOut)
def get_player_detail(player_id: str, db: Session = Depends(get_db)):
    """Get full player profile, team info, and gallery photos."""
    player = db.query(Player).filter(Player.id == player_id).first()
    if player is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player not found.")
    gallery = db.query(GalleryImage).filter(GalleryImage.player_id == player_id).all()
    base = PlayerOut.model_validate(player).model_dump()
    return PlayerDetailOut(
        **base,
        team=TeamOut.model_validate(player.team),
        gallery=[GalleryImageOut.model_validate(g) for g in gallery],
    )


@router.get("/schedule", response_model=List[ScheduleOut])
def list_schedule(
    team: Optional[str] = Query(default=None),
    format: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """List scheduled fixtures with team, format, and status filters."""
    q = db.query(Schedule)
    if team and team.lower() != "all":
        matched_team = (
            db.query(Team)
            .filter(or_(Team.id == team.lower(), Team.name.ilike(team)))
            .first()
        )
        if matched_team:
            q = q.filter(or_(Schedule.team_a_id == matched_team.id, Schedule.team_b_id == matched_team.id))
        else:
            return []
    if format and format.lower() != "all":
        q = q.filter(Schedule.format.ilike(format))
    if status_filter and status_filter.lower() != "all":
        q = q.filter(Schedule.status.ilike(status_filter))

    rows = (
        q.options(joinedload(Schedule.team_a), joinedload(Schedule.team_b))
        .order_by(Schedule.match_date.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [_to_schedule_out(s) for s in rows]


@router.get("/schedule/{schedule_id}", response_model=ScheduleDetailOut)
def get_schedule_detail(schedule_id: str, db: Session = Depends(get_db)):
    """Get fixture details including available squad lists for both teams."""
    item = (
        db.query(Schedule)
        .options(joinedload(Schedule.team_a), joinedload(Schedule.team_b))
        .filter(Schedule.id == schedule_id)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheduled match not found.")
    squad_a = db.query(Player).filter(Player.team_id == item.team_a_id).order_by(Player.name.asc()).all()
    squad_b = db.query(Player).filter(Player.team_id == item.team_b_id).order_by(Player.name.asc()).all()
    base = _to_schedule_out(item).model_dump()
    return ScheduleDetailOut(
        **base,
        team_a_squad=[PlayerOut.model_validate(p) for p in squad_a],
        team_b_squad=[PlayerOut.model_validate(p) for p in squad_b],
    )


@router.get("/archives", response_model=List[ArchiveSummaryOut])
def list_archives(
    year: Optional[int] = Query(default=None),
    team: Optional[str] = Query(default=None),
    format: Optional[str] = Query(default=None),
    tournament: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List completed historical matches with year, team, format, and tournament filters."""
    q = db.query(ArchivedMatch)
    if year:
        q = q.filter(extract("year", ArchivedMatch.match_date) == year)
    if team and team.lower() != "all":
        matched_team = (
            db.query(Team)
            .filter(or_(Team.id == team.lower(), Team.name.ilike(team)))
            .first()
        )
        if matched_team:
            q = q.filter(or_(ArchivedMatch.team_a_id == matched_team.id, ArchivedMatch.team_b_id == matched_team.id))
        else:
            return []
    if format and format.lower() != "all":
        q = q.filter(ArchivedMatch.format.ilike(format))
    if tournament and tournament.lower() != "all":
        q = q.filter(ArchivedMatch.tournament.ilike(f"%{tournament}%"))

    rows = (
        q.options(joinedload(ArchivedMatch.team_a), joinedload(ArchivedMatch.team_b))
        .order_by(ArchivedMatch.match_date.desc())
        .all()
    )
    return [_to_archive_summary(a) for a in rows]


@router.get("/archives/{archive_id}", response_model=ArchiveDetailOut)
def get_archive_detail(archive_id: str, db: Session = Depends(get_db)):
    """Get full historical scorecard for a completed archived match."""
    item = (
        db.query(ArchivedMatch)
        .options(joinedload(ArchivedMatch.team_a), joinedload(ArchivedMatch.team_b))
        .filter(ArchivedMatch.id == archive_id)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Archived match not found.")
    base = _to_archive_summary(item).model_dump()
    return ArchiveDetailOut(**base, scorecard=json.loads(item.scorecard_data))


@router.get("/gallery", response_model=List[GalleryImageOut])
def list_gallery(
    category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List cricket photography gallery items with optional category filter."""
    q = db.query(GalleryImage)
    if category and category.lower() != "all":
        q = q.filter(GalleryImage.category.ilike(f"%{category}%"))
    rows = (
        q.options(joinedload(GalleryImage.team), joinedload(GalleryImage.player))
        .order_by(GalleryImage.id.asc())
        .all()
    )
    return [
        GalleryImageOut(
            id=g.id,
            title=g.title,
            image_url=g.image_url,
            category=g.category,
            team_id=g.team_id,
            player_id=g.player_id,
            match_id=g.match_id,
            description=g.description,
            team_name=g.team.name if g.team else None,
            player_name=g.player.name if g.player else None,
        )
        for g in rows
    ]


@router.get("/standings")
def get_tournament_standings(db: Session = Depends(get_db)):
    """Compute live 8-team tournament Points Table from completed archived matches (Win=2, Loss=0, Tie=1)."""
    teams = db.query(Team).order_by(Team.name.asc()).all()
    archives = (
        db.query(ArchivedMatch)
        .options(joinedload(ArchivedMatch.team_a), joinedload(ArchivedMatch.team_b))
        .all()
    )

    table = {
        t.id: {
            "team_id": t.id,
            "team_name": t.name,
            "short_name": t.short_name,
            "logo_url": t.logo_url,
            "played": 0,
            "won": 0,
            "lost": 0,
            "tied": 0,
            "points": 0,
        }
        for t in teams
    }

    for a in archives:
        if a.team_a_id not in table or a.team_b_id not in table:
            continue
        table[a.team_a_id]["played"] += 1
        table[a.team_b_id]["played"] += 1
        if a.winner == a.team_a.name:
            table[a.team_a_id]["won"] += 1
            table[a.team_a_id]["points"] += 2
            table[a.team_b_id]["lost"] += 1
        elif a.winner == a.team_b.name:
            table[a.team_b_id]["won"] += 1
            table[a.team_b_id]["points"] += 2
            table[a.team_a_id]["lost"] += 1
        else:
            table[a.team_a_id]["tied"] += 1
            table[a.team_b_id]["tied"] += 1
            table[a.team_a_id]["points"] += 1
            table[a.team_b_id]["points"] += 1

    rows = sorted(
        table.values(),
        key=lambda r: (-r["points"], -r["won"], r["played"], r["team_name"]),
    )
    for idx, row in enumerate(rows, start=1):
        row["position"] = idx
    return rows
