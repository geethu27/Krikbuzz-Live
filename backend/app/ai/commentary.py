"""AI cricket commentary generator with non-blocking async persistence."""

import logging
from typing import Any, Dict

from app.ai.gemini_client import gemini_client
from app.database.session import SessionLocal
from app.models.ball import Ball
from app.websockets.manager import ws_manager

logger = logging.getLogger(__name__)


def build_fallback_commentary(ball_data: Dict[str, Any]) -> str:
    """Deterministic, cricket-accurate commentary when Gemini is unavailable."""
    over_label = f"{ball_data['over_number'] - 1}.{ball_data['ball_number']}"
    batter = ball_data["batter"]
    bowler = ball_data["bowler"]
    batter_runs = ball_data["batter_runs"]
    extra_type = ball_data.get("extra_type")
    is_wicket = ball_data["is_wicket"]

    if is_wicket:
        return f"OUT! {bowler} strikes! {batter} has to walk back after a sharp delivery at {over_label}."
    if extra_type == "wide":
        return f"Wide called! {bowler} strays down the leg side, 1 extra run added."
    if extra_type == "noball":
        if batter_runs >= 4:
            return f"No-ball and {batter_runs}! {batter} punishes {bowler} for overstepping!"
        return f"No-ball! {bowler} oversteps, {ball_data['total_runs']} run(s) added and a free hit awaits."
    if batter_runs == 6:
        return f"MAXIMUM! {batter} launches {bowler} high over the ropes for a massive six!"
    if batter_runs == 4:
        return f"FOUR! Crisp timing from {batter}, threading the gap off {bowler} to the boundary."
    if batter_runs == 3:
        return f"Good running! {batter} pushes {bowler} into the deep and they sprint back for three."
    if batter_runs == 2:
        return f"Two runs! {batter} tucks {bowler} into the vacant space and comes back comfortably."
    if batter_runs == 1:
        return f"Single taken. {batter} rotates the strike with a neat push off {bowler}."
    return f"Dot ball. {bowler} keeps it tight on a good length, {batter} defends solidly."


async def generate_ball_commentary(ball_data: Dict[str, Any]) -> str:
    """Generate one concise cricket commentary line using Gemini or deterministic fallback."""
    if gemini_client.is_available:
        over_label = f"{ball_data['over_number'] - 1}.{ball_data['ball_number']}"
        prompt = (
            "You are a live cricket commentator. Write exactly ONE short, energetic commentary sentence "
            "(max 22 words) for this single delivery. Do not invent any other balls or statistics.\n"
            f"Over: {over_label}, Batter: {ball_data['batter']}, Bowler: {ball_data['bowler']}, "
            f"Batter runs: {ball_data['batter_runs']}, Extras: {ball_data['extras']} "
            f"({ball_data.get('extra_type') or 'none'}), Wicket: {ball_data['is_wicket']}."
        )
        ai_text = await gemini_client.generate_text(prompt, timeout_seconds=6.0)
        if ai_text:
            return ai_text.splitlines()[0].strip()

    return build_fallback_commentary(ball_data)


async def generate_and_broadcast_commentary(match_id: str, seq: int, ball_data: Dict[str, Any]) -> None:
    """Generate commentary asynchronously, save to DB, and broadcast via WebSocket."""
    try:
        commentary = await generate_ball_commentary(ball_data)
        with SessionLocal() as db:
            ball = db.query(Ball).filter(Ball.match_id == match_id, Ball.seq == seq).first()
            if ball is not None:
                ball.commentary = commentary
                db.commit()

        await ws_manager.broadcast(
            match_id,
            {
                "type": "commentary",
                "seq": seq,
                "match_id": match_id,
                "commentary": commentary,
            },
        )
    except Exception as exc:
        logger.exception("Async commentary generation failed for %s seq=%s: %s", match_id, seq, exc)
