"""Realtime fan chat endpoints with rate limiting and AI content moderation."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.ai.moderation import moderate_chat_message
from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.chat_message import ChatMessage
from app.models.match import Match
from app.models.user import User
from app.schemas.chat import ChatCreateRequest, ChatHistoryResponse, ChatMessageOut
from app.services.rate_limiter import chat_rate_limiter
from app.websockets.manager import ws_manager

router = APIRouter(prefix="/api/matches", tags=["chat"])


@router.get("/{match_id}/chat", response_model=ChatHistoryResponse)
def get_chat_history(
    match_id: str,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """Fetch recent accepted fan chat messages for a match."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    rows = (
        db.query(ChatMessage, User.name)
        .join(User, ChatMessage.user_id == User.id)
        .filter(ChatMessage.match_id == match_id)
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
        .limit(limit)
        .all()
    )
    messages = [
        ChatMessageOut(
            id=msg.id,
            user_id=msg.user_id,
            user_name=user_name,
            match_id=msg.match_id,
            text=msg.text,
            created_at=msg.created_at,
        )
        for msg, user_name in reversed(rows)
    ]
    return ChatHistoryResponse(messages=messages)


@router.post("/{match_id}/chat", response_model=ChatMessageOut, status_code=status.HTTP_201_CREATED)
async def post_chat_message(
    match_id: str,
    payload: ChatCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Post a fan chat message after rate-limit check and AI moderation."""
    match = db.query(Match).filter(Match.id == match_id).first()
    if match is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")

    # Enforce rate limit independently of AI moderation (5 msgs / 10s per user)
    allowed, retry_after = chat_rate_limiter.check_and_record(current_user.id)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded: max 5 messages per 10 seconds. Try again in {retry_after}s.",
            headers={"Retry-After": str(int(retry_after) + 1)},
        )

    clean_text = payload.text.strip()
    if not clean_text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Message cannot be empty.",
        )

    # AI-based content moderation (reject abusive content with HTTP 422, do not store or broadcast)
    is_safe, reason = await moderate_chat_message(clean_text)
    if not is_safe:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=reason,
        )

    msg = ChatMessage(
        user_id=current_user.id,
        match_id=match_id,
        text=clean_text,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    out = ChatMessageOut(
        id=msg.id,
        user_id=msg.user_id,
        user_name=current_user.name,
        match_id=msg.match_id,
        text=msg.text,
        created_at=msg.created_at,
    )
    await ws_manager.broadcast(
        match_id,
        {
            "type": "chat",
            "message": out.model_dump(mode="json"),
        },
    )
    return out
