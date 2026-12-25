"""Match listing, scoreboard, and ball-by-ball replay endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.match import Match
from app.providers.cricket_provider import cricket_provider
from app.schemas.match import BallOut, BallsResponse, MatchOut, MatchesResponse
from app.services.match_service import build_match_out, get_balls_since
from app.simulator.engine import ensure_demo_match

router = APIRouter(prefix="/api/matches", tags=["matches"])


@router.get("", response_model=MatchesResponse)
def list_matches(db: Session = Depends(get_db)):
    """List the currently active live match."""
    demo = ensure_demo_match(db)
    return MatchesResponse(matches=[build_match_out(db, demo)])


@router.get("/live")
def get_live_matches(db: Session = Depends(get_db)):
    """Return real-world provider live matches (if configured) alongside the active DEMO LIVE match."""
    demo = ensure_demo_match(db)
    real_matches = cricket_provider.fetch_live_matches()
    demo_out = build_match_out(db, demo).model_dump(mode="json")
    return {
        "provider_configured": cricket_provider.is_configured,
        "real_matches": real_matches,
        "demo_match": demo_out,
        "demo_matches": [demo_out],
    }


@router.get("/{match_id}", response_model=MatchOut)
def get_match(match_id: str, db: Session = Depends(get_db)):
    """Return full live scoreboard for a specific match."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")
    return build_match_out(db, match)


@router.get("/{match_id}/balls", response_model=BallsResponse)
def get_match_balls(
    match_id: str,
    since: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """Return all deliveries for a match with seq > since in ascending order."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")
    balls = get_balls_since(db, match_id=match_id, since_seq=since)
    return BallsResponse(balls=[BallOut.model_validate(b) for b in balls])
