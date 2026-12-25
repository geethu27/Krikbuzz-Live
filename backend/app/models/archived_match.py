"""ArchivedMatch ORM model."""

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ArchivedMatch(Base):
    """Completed historical cricket match with full scorecard payload."""

    __tablename__ = "archived_matches"
    __table_args__ = (
        Index("ix_archives_format_date", "format", "match_date"),
    )

    id: Mapped[str] = mapped_column(String(80), primary_key=True, index=True)
    team_a_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_b_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    match_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    scorecard_data: Mapped[str] = mapped_column(Text, nullable=False)
    winner: Mapped[str] = mapped_column(String(120), nullable=False)
    result: Mapped[str] = mapped_column(String(255), nullable=False)
    tournament: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    format: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    venue: Mapped[str] = mapped_column(String(200), nullable=False)
    is_sample: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    team_a = relationship("Team", foreign_keys=[team_a_id])
    team_b = relationship("Team", foreign_keys=[team_b_id])
