"""WebSocket endpoint with sequence-based replay and safe live handoff."""

import logging

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.database.session import SessionLocal
from app.models.match import Match
from app.schemas.match import BallOut
from app.services.match_service import get_balls_since
from app.simulator.engine import ensure_demo_match
from app.websockets.manager import ws_manager

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websockets"])


@router.websocket("/ws")
async def match_websocket(
    websocket: WebSocket,
    matchId: str = Query(default="demo"),
    since: int = Query(default=0, ge=0),
):
    """Real-time match WebSocket: replays missed balls after `since`, then streams live events."""
    slot = await ws_manager.register_for_replay(matchId, websocket, since_seq=since)
    try:
        with SessionLocal() as db:
            if matchId == "demo":
                ensure_demo_match(db)
            else:
                match = db.query(Match).filter(Match.id == matchId).first()
                if match is None:
                    await websocket.close(code=1008, reason="Match not found")
                    await ws_manager.disconnect(matchId, websocket)
                    return

            missed = get_balls_since(db, match_id=matchId, since_seq=since)
            replay_payloads = [
                {
                    "type": "ball",
                    "seq": b.seq,
                    "ball": BallOut.model_validate(b).model_dump(mode="json"),
                }
                for b in missed
            ]

        await ws_manager.complete_replay(matchId, slot, replay_payloads)

        while True:
            # Keep connection alive and handle optional client pings
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        await ws_manager.disconnect(matchId, websocket)
    except Exception as exc:
        logger.warning("WebSocket error for match=%s: %s", matchId, exc)
        await ws_manager.disconnect(matchId, websocket)
