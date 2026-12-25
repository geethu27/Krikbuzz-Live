"""Match ORM model."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Match(Base):
    """Cricket match state persisted for simulator recovery and live scoreboards."""

    __tablename__ = "matches"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    team_a: Mapped[str] = mapped_column(String(100), nullable=False)
    team_b: Mapped[str] = mapped_column(String(100), nullable=False)
    batting_team: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="LIVE", index=True)
    current_innings: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    total_runs: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    wickets: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    legal_balls: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Extended state for full scoreboard & restart recovery
    first_innings_runs: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    first_innings_wickets: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    first_innings_legal_balls: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    target_runs: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_striker: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    non_striker: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    current_bowler: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    result_summary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    balls = relationship("Ball", back_populates="match", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="match", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="match", cascade="all, delete-orphan")
