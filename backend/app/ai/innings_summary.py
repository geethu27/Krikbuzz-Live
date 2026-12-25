"""AI Innings Summary generator (G2): 3 grounded highlights when an innings ends."""

import json
import logging
from typing import Any, Dict, List

from app.ai.gemini_client import gemini_client
from app.websockets.manager import ws_manager

logger = logging.getLogger(__name__)


def build_fallback_highlights(facts: Dict[str, Any]) -> List[str]:
    """Deterministic 3-bullet innings summary strictly from persisted innings facts."""
    team = facts["team"]
    score = facts["score"]
    overs = facts["overs"]
    top_batter = facts.get("top_batter")
    top_bowler = facts.get("top_bowler")
    fours = facts.get("fours", 0)
    sixes = facts.get("sixes", 0)

    h1 = f"{team} finished their innings at {score} in {overs} overs."
    if top_batter:
        h2 = f"Top scorer: {top_batter['name']} with {top_batter['runs']} runs ({top_batter['balls']} balls)."
    else:
        h2 = f"Boundary count: {fours} four(s) and {sixes} six(es) struck in the innings."
    if top_bowler:
        h3 = f"Pick of the bowlers: {top_bowler['name']} ({top_bowler['wickets']}/{top_bowler['runs']} in {top_bowler['overs']} ov)."
    else:
        h3 = f"Total boundaries: {fours} fours and {sixes} sixes."
    return [h1, h2, h3]


async def generate_innings_highlights(facts: Dict[str, Any]) -> List[str]:
    """Generate 3 concise highlights grounded in innings facts."""
    if gemini_client.is_available:
        prompt = (
            "Summarize this completed cricket innings in EXACTLY 3 short bullet points (max 18 words each). "
            "Use ONLY the numbers and names in the JSON facts below. Never invent anything.\n"
            f"FACTS:\n{json.dumps(facts)}\n"
            "Return 3 lines, one highlight per line, without numbering or markdown."
        )
        text = await gemini_client.generate_text(prompt, timeout_seconds=6.0)
        if text:
            lines = [ln.lstrip("-•*0123456789. ").strip() for ln in text.splitlines() if ln.strip()]
            if len(lines) >= 3:
                return lines[:3]

    return build_fallback_highlights(facts)


async def generate_and_broadcast_innings_summary(match_id: str, innings: int, facts: Dict[str, Any]) -> None:
    """Generate 3 innings highlights asynchronously and broadcast via WebSocket."""
    try:
        highlights = await generate_innings_highlights(facts)
        await ws_manager.broadcast(
            match_id,
            {
                "type": "innings_summary",
                "match_id": match_id,
                "innings": innings,
                "team": facts["team"],
                "score": facts["score"],
                "highlights": highlights,
            },
        )
    except Exception as exc:
        logger.warning("Innings summary generation failed for %s inn=%s: %s", match_id, innings, exc)
