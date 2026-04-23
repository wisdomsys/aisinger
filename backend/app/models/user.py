"""User ORM model.

Represents a registered user in the AICoverHub system.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    """SQLAlchemy model for the users table.

    Attributes:
        id: Primary key, auto-incremented integer.
        username: Unique display name for the user.
        email: Unique email address for the user.
        hashed_password: Bcrypt-hashed password string.
        avatar_url: Optional URL to the user's avatar image.
        created_at: Timestamp when the user was created.
        updated_at: Timestamp when the user was last updated.
        songs: Relationship to the user's uploaded songs.
        covers: Relationship to the user's cover generation tasks.
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(256), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(256), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    songs: Mapped[list["Song"]] = relationship(  # noqa: F821
        "Song", back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )
    covers: Mapped[list["CoverTask"]] = relationship(  # noqa: F821
        "CoverTask", back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} username='{self.username}'>"
