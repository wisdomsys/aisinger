"""Song management service for AICoverHub.

Handles song upload, retrieval, listing, and deletion operations.
"""

from __future__ import annotations

import logging
from typing import Optional

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.song import Song
from app.models.user import User
from app.schemas.song import SongListResponse, SongResponse, SongUploadResponse
from app.utils.audio import (
    delete_file,
    get_audio_duration,
    get_file_size_mb,
    save_upload_file,
    validate_audio_file,
)

logger = logging.getLogger(__name__)


class SongService:
    """Service class for song management operations.

    Provides methods for uploading, listing, retrieving, and deleting songs.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize the song service.

        Args:
            session: The async database session.
        """
        self.session = session
        self.settings = get_settings()

    async def upload_song(
        self,
        user: User,
        file: UploadFile,
        title: Optional[str] = None,
        artist: Optional[str] = None,
    ) -> SongUploadResponse:
        """Upload a new song file.

        Validates the file format and size, saves it to disk, extracts
        metadata, and creates a Song database record.

        Args:
            user: The authenticated user uploading the song.
            file: The uploaded file object from FastAPI.
            title: Optional custom title. Defaults to the filename if not provided.
            artist: Optional artist name.

        Returns:
            SongUploadResponse: Information about the uploaded song.

        Raises:
            HTTPException: 400 if the file format or size is invalid.
        """
        # Validate file extension
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No filename provided.",
            )

        extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        if extension not in self.settings.allowed_audio_formats:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File format '.{extension}' is not allowed. "
                       f"Allowed formats: {', '.join(self.settings.allowed_audio_formats)}",
            )

        # Read file content
        content = await file.read()

        # Validate file size
        file_size_mb = len(content) / (1024 * 1024)
        if file_size_mb > self.settings.max_upload_size_mb:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size ({file_size_mb:.1f}MB) exceeds the maximum "
                       f"allowed size ({self.settings.max_upload_size_mb}MB).",
            )

        # Save file to disk
        file_path = save_upload_file(
            file_content=content,
            original_filename=file.filename,
            user_id=user.id,
            sub_dir="songs",
        )

        # Validate the saved file
        if not validate_audio_file(file_path):
            delete_file(file_path)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded file is not a valid audio file.",
            )

        # Extract metadata
        duration = get_audio_duration(file_path)
        song_title = title or file.filename.rsplit(".", 1)[0] if "." in file.filename else file.filename

        # Create database record
        song = Song(
            user_id=user.id,
            title=song_title,
            artist=artist,
            file_path=file_path,
            duration=duration,
            format=extension,
            file_size=len(content),
        )
        self.session.add(song)
        await self.session.flush()

        logger.info(
            f"Song uploaded: '{song_title}' by user {user.username} "
            f"(id={song.id}, format={extension}, size={file_size_mb:.1f}MB)"
        )

        return SongUploadResponse(
            id=song.id,
            title=song.title,
            artist=song.artist,
            format=song.format,
            file_size=song.file_size,
            duration=song.duration,
            created_at=song.created_at,
        )

    async def list_songs(
        self,
        user: User,
        page: int = 1,
        page_size: int = 20,
    ) -> SongListResponse:
        """List songs belonging to a user with pagination.

        Args:
            user: The authenticated user.
            page: Page number (1-indexed).
            page_size: Number of items per page.

        Returns:
            SongListResponse: Paginated list of songs.
        """
        # Clamp page values
        page = max(1, page)
        page_size = max(1, min(page_size, 100))

        # Count total songs
        count_query = select(func.count()).select_from(Song).where(Song.user_id == user.id)
        total_result = await self.session.execute(count_query)
        total = total_result.scalar() or 0

        # Fetch paginated songs
        offset = (page - 1) * page_size
        query = (
            select(Song)
            .where(Song.user_id == user.id)
            .order_by(Song.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        result = await self.session.execute(query)
        songs = result.scalars().all()

        return SongListResponse(
            items=[SongResponse.model_validate(s) for s in songs],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_song(self, user: User, song_id: int) -> Song:
        """Get a specific song by ID.

        Args:
            user: The authenticated user.
            song_id: The song's primary key.

        Returns:
            Song: The song ORM instance.

        Raises:
            HTTPException: 404 if the song does not exist or does not belong
                to the user.
        """
        result = await self.session.execute(
            select(Song).where(Song.id == song_id, Song.user_id == user.id)
        )
        song = result.scalar_one_or_none()

        if song is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Song with id {song_id} not found.",
            )

        return song

    async def delete_song(self, user: User, song_id: int) -> None:
        """Delete a song and its associated file.

        Args:
            user: The authenticated user.
            song_id: The song's primary key.

        Raises:
            HTTPException: 404 if the song does not exist or does not belong
                to the user.
        """
        song = await self.get_song(user, song_id)

        # Delete the file from disk
        if song.file_path:
            delete_file(song.file_path)

        # Delete from database
        await self.session.delete(song)
        await self.session.flush()

        logger.info(
            f"Song deleted: '{song.title}' (id={song_id}) by user {user.username}"
        )
