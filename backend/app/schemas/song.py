"""Pydantic schemas for song-related request/response models."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class SongResponse(BaseModel):
    """Schema for song information in API responses.

    Attributes:
        id: Song primary key.
        user_id: ID of the owning user.
        title: Song title.
        artist: Original artist name, if provided.
        original_url: Source URL, if the song was fetched from a URL.
        duration: Audio duration in seconds, if available.
        format: Audio file format (e.g., mp3, wav).
        file_size: File size in bytes, if available.
        created_at: Upload timestamp.
    """

    id: int
    user_id: int
    title: str
    artist: str | None = None
    original_url: str | None = None
    duration: float | None = None
    format: str
    file_size: int | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SongListResponse(BaseModel):
    """Schema for paginated list of songs.

    Attributes:
        items: List of song records.
        total: Total number of songs matching the query.
        page: Current page number (1-indexed).
        page_size: Number of items per page.
    """

    items: list[SongResponse]
    total: int
    page: int
    page_size: int


class SongUploadResponse(BaseModel):
    """Schema returned after a successful song upload.

    Attributes:
        id: ID of the newly created song record.
        title: Song title.
        artist: Artist name, if provided.
        format: Audio format.
        file_size: File size in bytes.
        duration: Audio duration in seconds, if detected.
        created_at: Upload timestamp.
    """

    id: int
    title: str
    artist: str | None = None
    format: str
    file_size: int | None = None
    duration: float | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
