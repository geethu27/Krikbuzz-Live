"""Ask the Match AI Q&A endpoint."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.ai.match_qa import answer_match_question
from app.database.session import get_db
from app.models.match import Match
from app.schemas.chat import AskMatchRequest, AskMatchResponse

router = APIRouter(prefix="/api/matches", tags=["ai"])


@router.post("/{match_id}/ask", response_model=AskMatchResponse)
async def ask_the_match(
    match_id: str,
    payload: AskMatchRequest,
    db: Session = Depends(get_db),
):
    """Answer a match-related question strictly grounded in PostgreSQL match data."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    answer = await answer_match_question(db, match, payload.question)
    return AskMatchResponse(answer=answer)
