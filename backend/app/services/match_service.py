"""Match scoreboard aggregation and ball query service."""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.ball import Ball
from app.models.match import Match
from app.schemas.match import BallOut, BatterStats, BowlerStats, MatchOut


def _team_short(name: str) -> str:
    parts = [p for p in name.strip().split() if p]
    if len(parts) >= 2:
        return "".join(p[0].upper() for p in parts[:3])
    return name[:3].upper()


def _format_overs(legal_balls: int) -> str:
    return f"{legal_balls // 6}.{legal_balls % 6}"


def _compute_batter_stats(balls: List[Ball], player_name: Optional[str]) -> Optional[BatterStats]:
    if not player_name:
        return None
    runs = 0
    balls_faced = 0
    fours = 0
    sixes = 0
    is_out = False
    for b in balls:
        if b.batter == player_name:
            runs += b.batter_runs
            if b.extra_type != "wide":
                balls_faced += 1
            if b.batter_runs == 4:
                fours += 1
            elif b.batter_runs == 6:
                sixes += 1
            if b.is_wicket:
                is_out = True
    sr = round((runs / balls_faced) * 100, 1) if balls_faced > 0 else 0.0
    return BatterStats(
        name=player_name,
        runs=runs,
        balls=balls_faced,
        fours=fours,
        sixes=sixes,
        strike_rate=sr,
        is_out=is_out,
    )


def _compute_bowler_stats(balls: List[Ball], bowler_name: Optional[str]) -> Optional[BowlerStats]:
    if not bowler_name:
        return None
    legal_balls = 0
    runs = 0
    wickets = 0
    over_runs_map: Dict[int, int] = {}
    over_legal_map: Dict[int, int] = {}
    for b in balls:
        if b.bowler == bowler_name:
            runs += b.total_runs
            over_runs_map[b.over_number] = over_runs_map.get(b.over_number, 0) + b.total_runs
            if b.is_legal:
                legal_balls += 1
                over_legal_map[b.over_number] = over_legal_map.get(b.over_number, 0) + 1
            if b.is_wicket:
                wickets += 1
    maidens = sum(1 for ov, cnt in over_legal_map.items() if cnt == 6 and over_runs_map.get(ov, 0) == 0)
    econ = round((runs * 6 / legal_balls), 2) if legal_balls > 0 else 0.0
    return BowlerStats(
        name=bowler_name,
        overs=_format_overs(legal_balls),
        maidens=maidens,
        runs=runs,
        wickets=wickets,
        economy=econ,
    )


def build_match_out(db: Session, match: Match) -> MatchOut:
    """Build complete live scoreboard response from match and its balls."""
    innings_balls: List[Ball] = (
        db.query(Ball)
        .filter(Ball.match_id == match.id, Ball.innings == match.current_innings)
        .order_by(Ball.seq.asc())
        .all()
    )
    recent_balls_rows: List[Ball] = (
        db.query(Ball)
        .filter(Ball.match_id == match.id)
        .order_by(Ball.seq.desc())
        .limit(12)
        .all()
    )
    recent_balls = [BallOut.model_validate(b) for b in reversed(recent_balls_rows)]

    # Build ordered batting & bowling cards for current innings
    batter_order: List[str] = []
    bowler_order: List[str] = []
    for b in innings_balls:
        if b.batter not in batter_order:
            batter_order.append(b.batter)
        if b.bowler not in bowler_order:
            bowler_order.append(b.bowler)
    for active_batter in (match.current_striker, match.non_striker):
        if active_batter and active_batter not in batter_order:
            batter_order.append(active_batter)
    if match.current_bowler and match.current_bowler not in bowler_order:
        bowler_order.append(match.current_bowler)

    batting_card = [
        stats for name in batter_order if (stats := _compute_batter_stats(innings_balls, name)) is not None
    ]
    bowling_card = [
        stats for name in bowler_order if (stats := _compute_bowler_stats(innings_balls, name)) is not None
    ]

    current_over_num = (match.legal_balls // 6) + 1
    current_over_balls = [
        BallOut.model_validate(b) for b in innings_balls if b.over_number == current_over_num
    ]

    # Fall of wickets & partnerships from current innings balls
    fall_of_wickets: List[str] = []
    partnerships: List[str] = []
    running_score = 0
    running_wickets = 0
    partnership_runs = 0
    partnership_balls = 0
    over_totals: Dict[int, Dict[str, Any]] = {}

    for b in innings_balls:
        running_score += b.total_runs
        partnership_runs += b.total_runs
        if b.is_legal:
            partnership_balls += 1
        ov_entry = over_totals.setdefault(b.over_number, {"over": b.over_number, "runs": 0, "wickets": 0, "bowler": b.bowler})
        ov_entry["runs"] += b.total_runs
        if b.is_wicket:
            running_wickets += 1
            ov_entry["wickets"] += 1
            fall_of_wickets.append(
                f"{running_score}-{running_wickets} ({b.batter}, {b.over_number - 1}.{b.ball_number})"
            )
            partnerships.append(f"{partnership_runs} runs ({partnership_balls}b) — ended at {running_score}/{running_wickets}")
            partnership_runs = 0
            partnership_balls = 0

    if partnership_runs > 0 or partnership_balls > 0:
        pair = " & ".join(p for p in (match.current_striker, match.non_striker) if p)
        partnerships.append(f"{partnership_runs}* runs ({partnership_balls}b) — {pair}")

    recent_overs = [over_totals[k] for k in sorted(over_totals.keys())[-6:]]

    from app.simulator.cricket_rules import TEAM_A_BATTERS, TEAM_B_BATTERS, TEAM_ROSTERS

    playing_xi = {
        match.team_a: TEAM_ROSTERS.get(match.team_a, {}).get("batters", TEAM_A_BATTERS),
        match.team_b: TEAM_ROSTERS.get(match.team_b, {}).get("batters", TEAM_B_BATTERS),
    }

    bowling_team = match.team_b if match.batting_team == match.team_a else match.team_a
    run_rate = round((match.total_runs * 6 / match.legal_balls), 2) if match.legal_balls > 0 else 0.0
    first_overs = (
        _format_overs(match.first_innings_legal_balls)
        if match.first_innings_legal_balls is not None
        else None
    )

    runs_needed = None
    balls_remaining = None
    required_run_rate = None
    if match.current_innings == 2 and match.target_runs is not None and match.status == "LIVE":
        runs_needed = max(0, match.target_runs - match.total_runs)
        balls_remaining = max(0, 120 - match.legal_balls)
        required_run_rate = round((runs_needed * 6 / balls_remaining), 2) if balls_remaining > 0 else 0.0

    return MatchOut(
        id=match.id,
        team_a=match.team_a,
        team_b=match.team_b,
        team_a_short=_team_short(match.team_a),
        team_b_short=_team_short(match.team_b),
        batting_team=match.batting_team,
        bowling_team=bowling_team,
        status=match.status,
        current_innings=match.current_innings,
        total_runs=match.total_runs,
        wickets=match.wickets,
        legal_balls=match.legal_balls,
        overs=_format_overs(match.legal_balls),
        run_rate=run_rate,
        first_innings_runs=match.first_innings_runs,
        first_innings_wickets=match.first_innings_wickets,
        first_innings_overs=first_overs,
        target_runs=match.target_runs,
        runs_needed=runs_needed,
        balls_remaining=balls_remaining,
        required_run_rate=required_run_rate,
        current_striker=_compute_batter_stats(innings_balls, match.current_striker),
        non_striker=_compute_batter_stats(innings_balls, match.non_striker),
        current_bowler=_compute_bowler_stats(innings_balls, match.current_bowler),
        batting_card=batting_card,
        bowling_card=bowling_card,
        playing_xi=playing_xi,
        fall_of_wickets=fall_of_wickets,
        partnerships=partnerships,
        recent_overs=recent_overs,
        current_over_balls=current_over_balls,
        recent_balls=recent_balls,
        result_summary=match.result_summary,
        created_at=match.created_at,
    )


def get_balls_since(db: Session, match_id: str, since_seq: int = 0) -> List[Ball]:
    """Return balls for a match with seq > since_seq in strictly increasing seq order."""
    return (
        db.query(Ball)
        .filter(Ball.match_id == match_id, Ball.seq > since_seq)
        .order_by(Ball.seq.asc())
        .all()
    )
