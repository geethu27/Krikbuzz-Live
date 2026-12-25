"""Prediction and leaderboard endpoints."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.match import Match
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.prediction import LeaderboardResponse, PredictionCreateRequest, PredictionOut
from app.services.prediction_service import build_leaderboard, is_over_locked

router = APIRouter(prefix="/api/matches", tags=["predictions"])


@router.post("/{match_id}/predictions", response_model=PredictionOut, status_code=status.HTTP_201_CREATED)
def submit_prediction(
    match_id: str,
    payload: PredictionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit a fan's run-bucket prediction before an over starts."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    if is_over_locked(db, match, payload.innings, payload.over):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Predictions for Innings {payload.innings}, Over {payload.over} are locked.",
        )

    existing = (
        db.query(Prediction)
        .filter(
            Prediction.user_id == current_user.id,
            Prediction.match_id == match_id,
            Prediction.innings == payload.innings,
            Prediction.over_number == payload.over,
        )
        .first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already submitted a prediction for this over.",
        )

    prediction = Prediction(
        user_id=current_user.id,
        match_id=match_id,
        innings=payload.innings,
        over_number=payload.over,
        bucket=payload.bucket,
        points=0,
        status="PENDING",
    )
    db.add(prediction)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate prediction for this over.",
        )
    db.refresh(prediction)
    return PredictionOut.model_validate(prediction)


@router.get("/{match_id}/predictions", response_model=List[PredictionOut])
def list_my_predictions(
    match_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List the authenticated user's predictions for a match."""
    rows = (
        db.query(Prediction)
        .filter(Prediction.match_id == match_id, Prediction.user_id == current_user.id)
        .order_by(Prediction.innings.desc(), Prediction.over_number.desc())
        .all()
    )
    return [PredictionOut.model_validate(r) for r in rows]


@router.get("/{match_id}/leaderboard", response_model=LeaderboardResponse)
def get_match_leaderboard(match_id: str, db: Session = Depends(get_db)):
    """Return the live prediction leaderboard for a match."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")
    entries = build_leaderboard(db, match_id)
    return LeaderboardResponse(match_id=match_id, leaderboard=entries)
