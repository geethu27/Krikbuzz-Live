"""Over-by-over prediction validation, scoring, and leaderboard calculation."""

from typing import Dict, List

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.ball import Ball
from app.models.match import Match
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.prediction import LeaderboardEntry

BUCKETS = ("0-5", "6-10", "11+")


def bucket_for_runs(total_runs: int) -> str:
    """Map actual over runs to one of the three prediction buckets."""
    if total_runs <= 5:
        return "0-5"
    if total_runs <= 10:
        return "6-10"
    return "11+"


def calculate_prediction_points(predicted_bucket: str, actual_runs: int) -> int:
    """Award 10 pts for exact bucket, 3 pts for adjacent bucket, 0 otherwise."""
    actual_bucket = bucket_for_runs(actual_runs)
    if predicted_bucket == actual_bucket:
        return 10
    idx_pred = BUCKETS.index(predicted_bucket)
    idx_actual = BUCKETS.index(actual_bucket)
    if abs(idx_pred - idx_actual) == 1:
        return 3
    return 0


def is_over_locked(db: Session, match: Match, innings: int, over_number: int) -> bool:
    """Return True if the target over has already started or passed."""
    if match.status == "COMPLETED":
        return True
    if innings < match.current_innings:
        return True
    if innings > match.current_innings:
        return False

    current_over = (match.legal_balls // 6) + 1
    if over_number < current_over:
        return True

    # Locked if the latest ball in the match already belongs to this innings & over (handles wides/noballs)
    latest_ball = (
        db.query(Ball)
        .filter(Ball.match_id == match.id)
        .order_by(Ball.seq.desc())
        .first()
    )
    if (
        latest_ball is not None
        and latest_ball.innings == innings
        and latest_ball.over_number == over_number
    ):
        return True

    return False


def score_completed_over(db: Session, match_id: str, innings: int, over_number: int) -> int:
    """Score all pending predictions for a completed over. Returns count scored."""
    pending: List[Prediction] = (
        db.query(Prediction)
        .filter(
            Prediction.match_id == match_id,
            Prediction.innings == innings,
            Prediction.over_number == over_number,
            Prediction.status == "PENDING",
        )
        .all()
    )
    if not pending:
        return 0

    over_runs = (
        db.query(func.coalesce(func.sum(Ball.total_runs), 0))
        .filter(
            Ball.match_id == match_id,
            Ball.innings == innings,
            Ball.over_number == over_number,
        )
        .scalar()
    )
    actual_runs = int(over_runs or 0)

    for pred in pending:
        pred.points = calculate_prediction_points(pred.bucket, actual_runs)
        pred.status = "SCORED"

    db.commit()
    return len(pending)


def build_leaderboard(db: Session, match_id: str) -> List[LeaderboardEntry]:
    """Compute ranked leaderboard for a match."""
    predictions: List[Prediction] = (
        db.query(Prediction)
        .filter(Prediction.match_id == match_id)
        .all()
    )
    if not predictions:
        return []

    user_ids = list({p.user_id for p in predictions})
    users: Dict[int, User] = {
        u.id: u for u in db.query(User).filter(User.id.in_(user_ids)).all()
    }

    agg: Dict[int, Dict[str, int]] = {}
    for p in predictions:
        entry = agg.setdefault(
            p.user_id, {"total_points": 0, "correct_predictions": 0, "scored_predictions": 0}
        )
        if p.status == "SCORED":
            entry["scored_predictions"] += 1
            entry["total_points"] += p.points
            if p.points == 10:
                entry["correct_predictions"] += 1

    sorted_rows = sorted(
        agg.items(),
        key=lambda item: (
            -item[1]["total_points"],
            -item[1]["correct_predictions"],
            item[0],
        ),
    )

    leaderboard: List[LeaderboardEntry] = []
    for idx, (uid, stats) in enumerate(sorted_rows, start=1):
        user = users.get(uid)
        scored = stats["scored_predictions"]
        accuracy = round((stats["correct_predictions"] / scored) * 100, 1) if scored > 0 else None
        leaderboard.append(
            LeaderboardEntry(
                rank=idx,
                user_id=uid,
                name=user.name if user else f"Fan #{uid}",
                total_points=stats["total_points"],
                correct_predictions=stats["correct_predictions"],
                scored_predictions=scored,
                accuracy=accuracy,
            )
        )
    return leaderboard
