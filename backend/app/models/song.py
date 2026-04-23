"""Song ORM model.

Represents an uploaded song (original audio file) in the AICoverHub system.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Song(Base):
    """SQLAlchemy model for the songs table.

    Attributes:
        id: Primary key, auto-incremented integer.
        user_id: Foreign key referencing the user who uploaded the song.
        title: Display title of the song.
        artist: Original artist name.
        original_url: Optional URL where the song was sourced from.
        file_path: Local filesystem path to the uploaded file.
        duration: Duration of the audio file in seconds.
        format: Audio format (e.g., mp3, wav, flac, ogg).
        file_size: File size in bytes.
        created_at: Timestamp when the song was uploaded.
        user: Relationship to the owning user.
        covers: Relationship to cover tasks based on this song.
    """

    __tablename__ = "songs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    artist: Mapped[str | None] = mapped_column(String(256), nullable=True)
    original_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    duration: Mapped[float | None] = mapped_column(Float, nullable=True)
    format: Mapped[str] = mapped_column(String(16), nullable=False)
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="songs"
    )
    covers: Mapped[list["CoverTask"]] = relationship(  # noqa: F821
        "CoverTask", back_populates="song", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Song id={self.id} title='{self.title}'>"
