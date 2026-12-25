"""Grounded Ask-the-Match AI assistant backed by PostgreSQL match statistics."""

import json
import logging
import re
from collections import defaultdict
from typing import Any, Dict, List, Set

from sqlalchemy.orm import Session

from app.ai.gemini_client import gemini_client
from app.models.ball import Ball
from app.models.match import Match

logger = logging.getLogger(__name__)


def compute_match_facts(db: Session, match: Match) -> Dict[str, Any]:
    """Compute verified match statistics directly from persisted database records."""
    balls: List[Ball] = (
        db.query(Ball)
        .filter(Ball.match_id == match.id)
        .order_by(Ball.seq.asc())
        .all()
    )

    current_innings_balls = [b for b in balls if b.innings == match.current_innings]

    batter_stats: Dict[str, Dict[str, Any]] = {}
    bowler_stats: Dict[str, Dict[str, Any]] = {}
    over_runs: Dict[int, int] = defaultdict(int)
    fours = 0
    sixes = 0
    extras_total = 0

    for b in current_innings_balls:
        over_runs[b.over_number] += b.total_runs
        extras_total += b.extras
        if b.batter_runs == 4:
            fours += 1
        elif b.batter_runs == 6:
            sixes += 1

        bs = batter_stats.setdefault(
            b.batter, {"name": b.batter, "runs": 0, "balls": 0, "fours": 0, "sixes": 0, "is_out": False}
        )
        bs["runs"] += b.batter_runs
        if b.extra_type != "wide":
            bs["balls"] += 1
        if b.batter_runs == 4:
            bs["fours"] += 1
        elif b.batter_runs == 6:
            bs["sixes"] += 1
        if b.is_wicket:
            bs["is_out"] = True

        bw = bowler_stats.setdefault(
            b.bowler, {"name": b.bowler, "legal_balls": 0, "runs": 0, "wickets": 0}
        )
        bw["runs"] += b.total_runs
        if b.is_legal:
            bw["legal_balls"] += 1
        if b.is_wicket:
            bw["wickets"] += 1

    # Also compute top scorer across entire match
    all_batters: Dict[str, int] = defaultdict(int)
    for b in balls:
        all_batters[b.batter] += b.batter_runs

    top_scorer = None
    if all_batters:
        name, runs = max(all_batters.items(), key=lambda item: item[1])
        top_scorer = {"name": name, "runs": runs}

    overs_str = f"{match.legal_balls // 6}.{match.legal_balls % 6}"
    run_rate = round((match.total_runs * 6 / match.legal_balls), 2) if match.legal_balls > 0 else 0.0

    # Last completed over (or current over if none completed)
    completed_overs = match.legal_balls // 6
    last_completed_over = completed_overs if completed_overs >= 1 else None
    last_over_runs = over_runs.get(last_completed_over, 0) if last_completed_over else None

    return {
        "match_id": match.id,
        "team_a": match.team_a,
        "team_b": match.team_b,
        "batting_team": match.batting_team,
        "status": match.status,
        "current_innings": match.current_innings,
        "total_runs": match.total_runs,
        "wickets": match.wickets,
        "legal_balls": match.legal_balls,
        "overs": overs_str,
        "run_rate": run_rate,
        "target_runs": match.target_runs,
        "first_innings_runs": match.first_innings_runs,
        "current_striker": match.current_striker,
        "non_striker": match.non_striker,
        "current_bowler": match.current_bowler,
        "top_scorer": top_scorer,
        "last_completed_over": last_completed_over,
        "last_over_runs": last_over_runs,
        "fours_in_innings": fours,
        "sixes_in_innings": sixes,
        "extras_in_innings": extras_total,
        "total_deliveries_recorded": len(balls),
        "batters_in_innings": list(batter_stats.values()),
        "bowlers_in_innings": list(bowler_stats.values()),
    }


def _extract_allowed_numbers(facts: Dict[str, Any]) -> Set[str]:
    """Collect all numeric tokens present in the verified facts for hallucination checking."""
    raw = json.dumps(facts)
    tokens = set(re.findall(r"\d+(?:\.\d+)?", raw))
    # Also allow integer parts of decimals and common formatted overs
    extra = set()
    for t in tokens:
        if "." in t:
            extra.update(t.split("."))
    return tokens | extra


def _response_numbers_are_grounded(answer: str, facts: Dict[str, Any]) -> bool:
    """Verify every number in the AI answer appears in the verified facts."""
    allowed = _extract_allowed_numbers(facts)
    found = re.findall(r"\d+(?:\.\d+)?", answer)
    for num in found:
        if num not in allowed:
            return False
    return True


def _deterministic_answer(question: str, facts: Dict[str, Any]) -> str:
    """Factual Python-only fallback answer grounded strictly in database facts."""
    q = question.lower().strip()

    if facts["total_deliveries_recorded"] == 0:
        return (
            f"The match {facts['team_a']} vs {facts['team_b']} has not recorded any deliveries yet. "
            f"Score is {facts['total_runs']}/{facts['wickets']} ({facts['overs']} overs)."
        )

    if "top scorer" in q or "highest" in q or "most runs" in q:
        top = facts.get("top_scorer")
        if top:
            return f"The current top scorer is {top['name']} with {top['runs']} runs."
        return "Top scorer information is currently unavailable."

    if "wicket" in q:
        return (
            f"{facts['wickets']} wicket(s) have fallen in innings {facts['current_innings']} "
            f"for {facts['batting_team']} (score: {facts['total_runs']}/{facts['wickets']})."
        )

    if "run rate" in q or "crr" in q:
        return (
            f"The current run rate is {facts['run_rate']} runs per over "
            f"({facts['total_runs']} runs in {facts['overs']} overs)."
        )

    if "last over" in q:
        if facts["last_completed_over"] is None:
            return "No full over has been completed yet in the current innings."
        return (
            f"In the last completed over (Over {facts['last_completed_over']}), "
            f"{facts['last_over_runs']} run(s) were scored."
        )

    if "batter" in q or "batsman" in q or "crease" in q or "playing" in q or "striker" in q:
        striker = facts.get("current_striker")
        non_striker = facts.get("non_striker")
        if striker and non_striker:
            return f"{striker} (striker) and {non_striker} (non-striker) are currently at the crease."
        if striker:
            return f"{striker} is currently batting."
        return "Current batter information is unavailable."

    if "bowler" in q or "bowling" in q:
        bowler = facts.get("current_bowler")
        if bowler:
            return f"{bowler} is the current bowler."
        return "Current bowler information is unavailable."

    if "score" in q or "runs" in q or "over" in q:
        return (
            f"{facts['batting_team']} are {facts['total_runs']}/{facts['wickets']} "
            f"after {facts['overs']} overs (run rate: {facts['run_rate']})."
        )

    return (
        "That specific information is unavailable in the current match records. "
        f"Currently, {facts['batting_team']} are {facts['total_runs']}/{facts['wickets']} "
        f"in {facts['overs']} overs."
    )


async def answer_match_question(db: Session, match: Match, question: str) -> str:
    """Answer a user's question strictly grounded in PostgreSQL match data."""
    facts = compute_match_facts(db, match)

    if gemini_client.is_available:
        prompt = (
            "You are Krikbuzz Live's match assistant. Answer the user's question using ONLY the verified "
            "JSON match facts below.\n"
            "STRICT RULES:\n"
            "1. Never invent scores, statistics, player names, or match events.\n"
            "2. If the facts do not contain the answer, say clearly that the information is unavailable.\n"
            "3. Keep the answer concise (1-2 sentences) and accurate.\n\n"
            f"VERIFIED MATCH FACTS:\n{json.dumps(facts, indent=2)}\n\n"
            f"USER QUESTION: {question}"
        )
        ai_answer = await gemini_client.generate_text(prompt, timeout_seconds=7.0)
        if ai_answer and _response_numbers_are_grounded(ai_answer, facts):
            return ai_answer
        if ai_answer:
            logger.warning("Gemini answer failed numeric grounding check; falling back to Python facts.")

    return _deterministic_answer(question, facts)
