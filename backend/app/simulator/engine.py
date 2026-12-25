"""Asynchronous ball simulator state machine: 1 live match (2 teams) at a time,
auto-archiving completed matches to ArchivedMatch and rotating through all 8 teams.
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.ai.commentary import generate_and_broadcast_commentary
from app.ai.innings_summary import generate_and_broadcast_innings_summary
from app.core.config import get_settings
from app.database.session import SessionLocal
from app.models.archived_match import ArchivedMatch
from app.models.ball import Ball
from app.models.match import Match
from app.models.prediction import Prediction
from app.schemas.match import BallOut
from app.services.match_service import _compute_batter_stats, _compute_bowler_stats, build_match_out
from app.services.prediction_service import score_completed_over
from app.simulator.cricket_rules import (
    DEMO_MATCH_ID,
    MAX_OVERS,
    TEAM_A,
    TEAM_A_BATTERS,
    TEAM_B,
    TEAM_B_BOWLERS,
    TEAM_NAME_TO_ID,
    TEAM_ROSTERS,
    TOURNAMENT_MATCHUPS,
    generate_realistic_delivery,
)
from app.websockets.manager import ws_manager

logger = logging.getLogger(__name__)


def ensure_demo_match(db: Session) -> Match:
    """Ensure the single active 'demo' match exists and clean up any old parallel sim rows."""
    # Remove any legacy parallel simulated match rows so only 2 teams play at a time
    db.query(Match).filter(Match.id.in_(["match-ck-kk", "match-hs-rr", "match-dc-gt"])).delete(
        synchronize_session=False
    )
    db.commit()

    match = db.query(Match).filter(Match.id == DEMO_MATCH_ID).first()
    if match is None:
        roster_a = TEAM_ROSTERS[TEAM_A]["batters"]
        bowlers_b = TEAM_ROSTERS[TEAM_B]["bowlers"]
        match = Match(
            id=DEMO_MATCH_ID,
            team_a=TEAM_A,
            team_b=TEAM_B,
            batting_team=TEAM_A,
            status="LIVE",
            current_innings=1,
            total_runs=0,
            wickets=0,
            legal_balls=0,
            current_striker=roster_a[0],
            non_striker=roster_a[1],
            current_bowler=bowlers_b[0],
        )
        db.add(match)
        db.commit()
        db.refresh(match)
        logger.info("Initialized live demo match: %s vs %s", TEAM_A, TEAM_B)
    return match


def _batting_roster(match: Match):
    if match.batting_team in TEAM_ROSTERS:
        return TEAM_ROSTERS[match.batting_team]["batters"]
    return TEAM_A_BATTERS


def _bowling_roster(match: Match):
    bowling_team = match.team_b if match.batting_team == match.team_a else match.team_a
    if bowling_team in TEAM_ROSTERS:
        return TEAM_ROSTERS[bowling_team]["bowlers"]
    return TEAM_B_BOWLERS


def _next_batter(match: Match) -> str:
    roster = _batting_roster(match)
    next_idx = min(match.wickets + 1, len(roster) - 1)
    candidate = roster[next_idx]
    if candidate == match.non_striker and next_idx + 1 < len(roster):
        candidate = roster[next_idx + 1]
    return candidate


def _build_innings_archive(db: Session, match: Match, innings_num: int, team_name: str, score_str: str) -> dict:
    inn_balls = (
        db.query(Ball)
        .filter(Ball.match_id == match.id, Ball.innings == innings_num)
        .order_by(Ball.seq.asc())
        .all()
    )
    batters = []
    seen_batters = []
    bowlers = []
    seen_bowlers = []
    extras_total = 0
    fow = []
    running_score = 0
    running_wickets = 0

    for b in inn_balls:
        extras_total += b.extras
        running_score += b.total_runs
        if b.batter not in seen_batters:
            seen_batters.append(b.batter)
        if b.bowler not in seen_bowlers:
            seen_bowlers.append(b.bowler)
        if b.is_wicket:
            running_wickets += 1
            fow.append(f"{running_score}-{running_wickets} ({b.batter}, {b.over_number - 1}.{b.ball_number})")

    for name in seen_batters:
        st = _compute_batter_stats(inn_balls, name)
        if st:
            batters.append(
                {
                    "name": st.name,
                    "runs": st.runs,
                    "balls": st.balls,
                    "fours": st.fours,
                    "sixes": st.sixes,
                    "sr": st.strike_rate,
                    "dismissal": "out" if st.is_out else "not out",
                }
            )
    for name in seen_bowlers:
        bw = _compute_bowler_stats(inn_balls, name)
        if bw:
            bowlers.append(
                {
                    "name": bw.name,
                    "overs": bw.overs,
                    "maidens": bw.maidens,
                    "runs": bw.runs,
                    "wickets": bw.wickets,
                    "econ": bw.economy,
                }
            )

    return {
        "team": team_name,
        "score": score_str,
        "extras": f"{extras_total} extras",
        "batting": batters,
        "bowling": bowlers,
        "fall_of_wickets": fow,
        "partnerships": [],
    }


def _archive_completed_match(db: Session, match: Match) -> None:
    """Persist a completed live match into archived_matches for Archives & Points Table."""
    team_a_id = TEAM_NAME_TO_ID.get(match.team_a)
    team_b_id = TEAM_NAME_TO_ID.get(match.team_b)
    if not team_a_id or not team_b_id:
        return

    first_score = (
        f"{match.first_innings_runs or 0}/{match.first_innings_wickets or 0} "
        f"({(match.first_innings_legal_balls or 0) // 6}.{(match.first_innings_legal_balls or 0) % 6} ov)"
    )
    second_score = f"{match.total_runs}/{match.wickets} ({match.legal_balls // 6}.{match.legal_balls % 6} ov)"

    inn1 = _build_innings_archive(db, match, 1, match.team_a, first_score)
    inn2 = _build_innings_archive(db, match, 2, match.team_b, second_score)

    winner = "Match Tied"
    if match.result_summary:
        if match.team_a in match.result_summary:
            winner = match.team_a
        elif match.team_b in match.result_summary:
            winner = match.team_b

    now = datetime.now(timezone.utc)
    archive_id = f"live-{team_a_id}-vs-{team_b_id}-{int(now.timestamp())}"
    scorecard = {
        "player_of_the_match": f"{match.current_striker or match.team_a}",
        "innings": [inn1, inn2],
    }

    db.add(
        ArchivedMatch(
            id=archive_id,
            team_a_id=team_a_id,
            team_b_id=team_b_id,
            match_date=now,
            scorecard_data=json.dumps(scorecard),
            winner=winner,
            result=match.result_summary or "Completed",
            tournament="Krikbuzz Live T20 Cup",
            format="T20I",
            venue="Krikbuzz Live Stadium",
            is_sample=False,
        )
    )
    db.commit()
    logger.info("Archived completed match %s: %s (%s)", archive_id, match.result_summary, winner)


def _advance_to_next_matchup(db: Session, match: Match) -> None:
    """Archive completed match and rotate demo match to the next 2 teams in the tournament."""
    _archive_completed_match(db, match)

    current_pair = (match.team_a, match.team_b)
    try:
        idx = TOURNAMENT_MATCHUPS.index(current_pair)
        next_a, next_b = TOURNAMENT_MATCHUPS[(idx + 1) % len(TOURNAMENT_MATCHUPS)]
    except ValueError:
        next_a, next_b = TOURNAMENT_MATCHUPS[0]

    db.query(Prediction).filter(Prediction.match_id == match.id).delete()
    db.query(Ball).filter(Ball.match_id == match.id).delete()

    match.team_a = next_a
    match.team_b = next_b
    match.batting_team = next_a
    match.status = "LIVE"
    match.current_innings = 1
    match.total_runs = 0
    match.wickets = 0
    match.legal_balls = 0
    match.first_innings_runs = None
    match.first_innings_wickets = None
    match.first_innings_legal_balls = None
    match.target_runs = None
    match.result_summary = None
    batters_a = TEAM_ROSTERS.get(next_a, {}).get("batters", TEAM_A_BATTERS)
    bowlers_b = TEAM_ROSTERS.get(next_b, {}).get("bowlers", TEAM_B_BOWLERS)
    match.current_striker = batters_a[0]
    match.non_striker = batters_a[1]
    match.current_bowler = bowlers_b[0]
    db.commit()
    logger.info("Next match started: %s vs %s", next_a, next_b)


class BallSimulator:
    """Manages the single background simulator task (one 2-team match at a time)."""

    def __init__(self) -> None:
        self._task: Optional[asyncio.Task] = None
        self._step_lock = asyncio.Lock()
        self._running: bool = False
        self._last_tick_at: Optional[datetime] = None
        self._balls_generated_session: int = 0
        self._last_seq_seen: int = 0

    @property
    def is_running(self) -> bool:
        return self._running and self._task is not None and not self._task.done()

    @property
    def status_info(self) -> dict:
        return {
            "running": self.is_running,
            "interval_seconds": get_settings().simulator_interval_seconds,
            "last_tick_at": self._last_tick_at.isoformat() if self._last_tick_at else None,
            "balls_generated_session": self._balls_generated_session,
        }

    def start(self) -> None:
        """Start the background simulator loop (idempotent; prevents duplicate tasks)."""
        if self.is_running:
            return
        self._running = True
        self._task = asyncio.create_task(self._loop(), name="demo-ball-simulator")
        logger.info("Ball simulator started (interval=%.1fs)", get_settings().simulator_interval_seconds)

    async def stop(self) -> None:
        """Gracefully stop the background simulator loop."""
        self._running = False
        if self._task is not None and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._task = None
        logger.info("Ball simulator stopped")

    async def _loop(self) -> None:
        interval = max(1.0, get_settings().simulator_interval_seconds)
        while self._running:
            try:
                await self.step_match(DEMO_MATCH_ID)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.exception("Error in ball simulator loop: %s", exc)
            await asyncio.sleep(interval)

    def _step_match_sync(self, match_id: str) -> Optional[tuple]:
        """Synchronously generate one delivery and persist it in DB."""
        completed_over_to_score: Optional[tuple] = None
        with SessionLocal() as db:
            match = ensure_demo_match(db) if match_id == DEMO_MATCH_ID else (
                db.query(Match).filter(Match.id == match_id).first()
            )
            if match is None:
                return None

            if match.status == "COMPLETED":
                _advance_to_next_matchup(db, match)

            if not match.current_striker or not match.non_striker:
                roster = _batting_roster(match)
                match.current_striker = roster[0]
                match.non_striker = roster[1]
            if not match.current_bowler:
                match.current_bowler = _bowling_roster(match)[0]

            db_max_seq = (
                db.query(func.coalesce(func.max(Ball.seq), 0))
                .filter(Ball.match_id == match.id)
                .scalar()
            )
            next_seq = max(int(db_max_seq or 0), self._last_seq_seen) + 1
            self._last_seq_seen = next_seq

            current_over_number = (match.legal_balls // 6) + 1
            current_ball_number = (match.legal_balls % 6) + 1

            outcome = generate_realistic_delivery()
            batter = match.current_striker
            bowler = match.current_bowler

            ball = Ball(
                match_id=match.id,
                seq=next_seq,
                innings=match.current_innings,
                over_number=current_over_number,
                ball_number=current_ball_number,
                batter=batter,
                bowler=bowler,
                batter_runs=outcome.batter_runs,
                extras=outcome.extras,
                extra_type=outcome.extra_type,
                total_runs=outcome.total_runs,
                is_wicket=outcome.is_wicket,
                is_legal=outcome.is_legal,
            )
            db.add(ball)

            match.total_runs += outcome.total_runs
            if outcome.is_wicket:
                match.wickets += 1
            if outcome.is_legal:
                match.legal_balls += 1

            if outcome.is_wicket:
                if match.wickets < 10:
                    match.current_striker = _next_batter(match)
            elif outcome.batter_runs % 2 == 1:
                match.current_striker, match.non_striker = match.non_striker, match.current_striker

            if outcome.is_legal and match.legal_balls > 0 and match.legal_balls % 6 == 0:
                completed_over_to_score = (match.current_innings, current_over_number)
                match.current_striker, match.non_striker = match.non_striker, match.current_striker
                bowlers = _bowling_roster(match)
                over_idx = (match.legal_balls // 6) % len(bowlers)
                match.current_bowler = bowlers[over_idx]

            innings_summary_info: Optional[tuple] = None
            innings_ended = match.wickets >= 10 or match.legal_balls >= (MAX_OVERS * 6)
            if match.current_innings == 1 and innings_ended:
                score_str = f"{match.total_runs}/{match.wickets}"
                overs_str = f"{match.legal_balls // 6}.{match.legal_balls % 6}"
                db.flush()
                arch = _build_innings_archive(db, match, 1, match.batting_team, score_str)
                top_bat = max(arch["batting"], key=lambda b: b["runs"], default=None)
                top_bowl = max(arch["bowling"], key=lambda bw: (bw["wickets"], -bw["runs"]), default=None)
                innings_summary_info = (
                    1,
                    {
                        "team": match.batting_team,
                        "score": score_str,
                        "overs": overs_str,
                        "top_batter": top_bat,
                        "top_bowler": top_bowl,
                        "fours": sum(b["fours"] for b in arch["batting"]),
                        "sixes": sum(b["sixes"] for b in arch["batting"]),
                    },
                )
                match.first_innings_runs = match.total_runs
                match.first_innings_wickets = match.wickets
                match.first_innings_legal_balls = match.legal_balls
                match.target_runs = match.total_runs + 1
                match.current_innings = 2
                match.batting_team = match.team_b if match.batting_team == match.team_a else match.team_a
                match.total_runs = 0
                match.wickets = 0
                match.legal_balls = 0
                next_batters = _batting_roster(match)
                match.current_striker = next_batters[0]
                match.non_striker = next_batters[1]
                match.current_bowler = _bowling_roster(match)[0]
            elif match.current_innings == 2:
                if match.target_runs is not None and match.total_runs >= match.target_runs:
                    match.status = "COMPLETED"
                    wickets_left = 10 - match.wickets
                    match.result_summary = f"{match.batting_team} won by {wickets_left} wicket(s)"
                elif innings_ended:
                    match.status = "COMPLETED"
                    first_team = match.team_b if match.batting_team == match.team_a else match.team_a
                    if match.first_innings_runs is not None and match.total_runs < match.first_innings_runs:
                        margin = match.first_innings_runs - match.total_runs
                        match.result_summary = f"{first_team} won by {margin} run(s)"
                    else:
                        match.result_summary = "Match Tied"
                if match.status == "COMPLETED":
                    score_str = f"{match.total_runs}/{match.wickets}"
                    overs_str = f"{match.legal_balls // 6}.{match.legal_balls % 6}"
                    db.flush()
                    arch = _build_innings_archive(db, match, 2, match.batting_team, score_str)
                    top_bat = max(arch["batting"], key=lambda b: b["runs"], default=None)
                    top_bowl = max(arch["bowling"], key=lambda bw: (bw["wickets"], -bw["runs"]), default=None)
                    innings_summary_info = (
                        2,
                        {
                            "team": match.batting_team,
                            "score": score_str,
                            "overs": overs_str,
                            "top_batter": top_bat,
                            "top_bowler": top_bowl,
                            "fours": sum(b["fours"] for b in arch["batting"]),
                            "sixes": sum(b["sixes"] for b in arch["batting"]),
                        },
                    )

            db.commit()
            db.refresh(ball)
            db.refresh(match)

            if completed_over_to_score is not None:
                score_completed_over(db, match.id, completed_over_to_score[0], completed_over_to_score[1])

            ball_out = BallOut.model_validate(ball)
            scoreboard_dict = build_match_out(db, match).model_dump(mode="json")
            return ball_out, scoreboard_dict, innings_summary_info

    async def step_match(self, match_id: str = DEMO_MATCH_ID) -> Optional[BallOut]:
        """Generate one delivery, persist it, score overs, broadcast via WS, and trigger AI commentary."""
        async with self._step_lock:
            result = await asyncio.to_thread(self._step_match_sync, match_id)
            if result is None:
                return None
            ball_out, scoreboard_dict, innings_summary_info = result

            self._last_tick_at = datetime.now(timezone.utc)
            self._balls_generated_session += 1

            ball_dict = ball_out.model_dump(mode="json")
            await ws_manager.broadcast(
                match_id,
                {
                    "type": "ball",
                    "seq": ball_out.seq,
                    "ball": ball_dict,
                    "match": scoreboard_dict,
                },
            )

            asyncio.create_task(
                generate_and_broadcast_commentary(match_id, ball_out.seq, ball_dict)
            )
            if innings_summary_info is not None:
                inn_num, facts = innings_summary_info
                asyncio.create_task(generate_and_broadcast_innings_summary(match_id, inn_num, facts))

            return ball_out


ball_simulator = BallSimulator()
