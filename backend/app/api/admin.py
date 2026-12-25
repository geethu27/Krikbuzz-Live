"""Admin-only endpoints for simulator control and system diagnostics."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai.gemini_client import gemini_client
from app.api.deps import require_admin
from app.database.session import get_db
from app.models.match import Match
from app.models.user import User
from app.services.match_service import build_match_out
from app.simulator.cricket_rules import DEMO_MATCH_ID
from app.simulator.engine import ball_simulator, ensure_demo_match
from app.websockets.manager import ws_manager

router = APIRouter(tags=["admin"])


@router.post("/api/matches/{match_id}/simulate")
async def trigger_simulation_step(
    match_id: str,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin-only manual trigger to simulate one delivery immediately."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    ball = await ball_simulator.step_match(match_id)
    if ball is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Simulation step failed.")
    return {"status": "simulated", "ball": ball.model_dump(mode="json")}


@router.get("/api/admin/status")
def get_admin_status(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin-only system health, simulator status, and demo match overview."""
    demo_match = ensure_demo_match(db)
    match_out = build_match_out(db, demo_match)
    return {
        "health": "ok",
        "simulator": ball_simulator.status_info,
        "websocket_connections": ws_manager.active_connection_count(),
        "gemini_configured": gemini_client.is_available,
        "demo_match": match_out.model_dump(mode="json"),
    }
