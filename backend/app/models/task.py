"""CoverTask ORM model.

Represents an AI cover generation task in the AICoverHub system.
Tracks the status, progress, parameters, and result of each generation job.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy_json import JSONType

from app.config import EngineType, TaskStatus
from app.database import Base


class CoverTask(Base):
    """SQLAlchemy model for the cover_tasks table.

    Attributes:
        id: Primary key, auto-incremented integer.
        user_id: Foreign key referencing the user who initiated the task.
        song_id: Foreign key referencing the source song.
        engine_type: Which AI engine was selected (aicovergen, rvc, openvoice).
        engine_params: JSON object storing engine-specific parameters.
        status: Current task status (pending, processing, completed, failed, cancelled).
        progress: Progress percentage from 0 to 100.
        result_path: Local filesystem path to the generated cover file.
        error_message: Error description if the task failed.
        celery_task_id: The Celery task ID for tracking async execution.
        created_at: Timestamp when the task was created.
        completed_at: Timestamp when the task finished (success or failure).
        user: Relationship to the owning user.
        song: Relationship to the source song.
    """

    __tablename__ = "cover_tasks"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    song_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("songs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    engine_type: Mapped[EngineType] = mapped_column(
        Enum(EngineType, name="engine_type_enum"), nullable=False
    )
    engine_params: Mapped[dict] = mapped_column(
        JSONType, nullable=False, default=dict
    )
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, name="task_status_enum"),
        nullable=False,
        default=TaskStatus.PENDING,
    )
    progress: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    result_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    celery_task_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="covers"
    )
    song: Mapped["Song"] = relationship(  # noqa: F821
        "Song", back_populates="covers"
    )

    def __repr__(self) -> str:
        return (
            f"<CoverTask id={self.id} engine={self.engine_type.value} "
            f"status={self.status.value}>"
        )
