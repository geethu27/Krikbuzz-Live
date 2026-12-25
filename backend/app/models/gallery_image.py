"""GalleryImage ORM model."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class GalleryImage(Base):
    """Cricket photography gallery item."""

    __tablename__ = "gallery_images"

    id: Mapped[str] = mapped_column(String(80), primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    image_url: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    team_id: Mapped[Optional[str]] = mapped_column(
        String(64), ForeignKey("teams.id", ondelete="SET NULL"), nullable=True, index=True
    )
    player_id: Mapped[Optional[str]] = mapped_column(
        String(80), ForeignKey("players.id", ondelete="SET NULL"), nullable=True, index=True
    )
    match_id: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    team = relationship("Team")
    player = relationship("Player")
