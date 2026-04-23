"""Pydantic schemas for cover task-related request/response models."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.config import EngineType, TaskStatus


# --- Engine Parameter Schemas ---

class AICoverGenParams(BaseModel):
    """Parameters for AICoverGen engine.

    Attributes:
        voice_model: Name or path of the pre-built voice model.
        pitch_change: Pitch shift in semitones (-12 to 12).
        index_rate: Feature search ratio (0.0 to 1.0).
        f0_method: Pitch extraction algorithm (e.g., pm, harvest, crepe).
        reverb_enable: Whether to apply reverb effect.
        reverb_room_size: Room size for reverb (0.0 to 1.0).
        reverb_wetness: Wet/dry mix for reverb (0.0 to 1.0).
        volume_envelope: Volume envelope adjustment (0.0 to 1.0).
        output_format: Output audio format (mp3, wav, flac).
    """

    voice_model: str = Field(..., description="Pre-built voice model name or path.")
    pitch_change: int = Field(default=0, ge=-12, le=12, description="Pitch shift in semitones.")
    index_rate: float = Field(default=0.75, ge=0.0, le=1.0, description="Feature search ratio.")
    f0_method: str = Field(default="pm", description="Pitch extraction algorithm.")
    reverb_enable: bool = Field(default=False, description="Enable reverb effect.")
    reverb_room_size: float = Field(default=0.5, ge=0.0, le=1.0, description="Reverb room size.")
    reverb_wetness: float = Field(default=0.3, ge=0.0, le=1.0, description="Reverb wet/dry mix.")
    volume_envelope: float = Field(default=1.0, ge=0.0, le=2.0, description="Volume envelope adjustment.")
    output_format: str = Field(default="mp3", description="Output audio format.")


class RVCParams(BaseModel):
    """Parameters for RVC engine.

    Attributes:
        rvc_model_path: Path to the RVC voice model (.pth file).
        index_path: Path to the feature index file (.index).
        f0_up_key: Pitch shift in semitones (-12 to 12).
        f0_method: Pitch extraction algorithm.
        index_rate: Feature search ratio.
        filter_radius: Median filter radius for pitch smoothing.
        rms_mix_rate: Volume envelope mixing rate.
        protect: Consonant protection ratio (0.0 to 0.5).
    """

    rvc_model_path: str = Field(..., description="Path to RVC model (.pth file).")
    index_path: str = Field(default="", description="Path to feature index (.index file).")
    f0_up_key: int = Field(default=0, ge=-12, le=12, description="Pitch shift in semitones.")
    f0_method: str = Field(default="pm", description="Pitch extraction algorithm.")
    index_rate: float = Field(default=0.75, ge=0.0, le=1.0, description="Feature search ratio.")
    filter_radius: int = Field(default=3, ge=0, le=10, description="Median filter radius.")
    rms_mix_rate: float = Field(default=0.25, ge=0.0, le=1.0, description="Volume envelope mix rate.")
    protect: float = Field(default=0.33, ge=0.0, le=0.5, description="Consonant protection ratio.")


class OpenVoiceParams(BaseModel):
    """Parameters for OpenVoice engine.

    Attributes:
        reference_audio: Path to the reference voice audio file.
        target_language: Target language for cross-lingual conversion.
        speed: Speaking speed multiplier (0.5 to 2.0).
        tau: Temperature parameter for tone color conversion (0.0 to 1.0).
    """

    reference_audio: str = Field(..., description="Path to reference voice audio.")
    target_language: str = Field(
        default="EN",
        description="Target language code (EN, ZH, JP, KR, etc.).",
    )
    speed: float = Field(default=1.0, ge=0.5, le=2.0, description="Speaking speed multiplier.")
    tau: float = Field(default=0.3, ge=0.0, le=1.0, description="Tone color conversion temperature.")


# --- Cover Generation Request ---

class CoverGenerateRequest(BaseModel):
    """Schema for submitting a cover generation task.

    Attributes:
        song_id: ID of the source song to generate a cover from.
        engine_type: Which AI engine to use.
        engine_params: Engine-specific parameters as a dict.
        title: Optional custom title for the generated cover.
    """

    song_id: int = Field(..., description="Source song ID.")
    engine_type: EngineType = Field(..., description="AI engine to use.")
    engine_params: dict = Field(
        default_factory=dict,
        description="Engine-specific parameters.",
    )
    title: str | None = Field(None, max_length=256, description="Custom cover title.")


# --- Cover Response Schemas ---

class CoverResponse(BaseModel):
    """Schema for cover task information in API responses.

    Attributes:
        id: Cover task primary key.
        user_id: ID of the user who created the task.
        song_id: ID of the source song.
        engine_type: Which AI engine was used.
        engine_params: Engine-specific parameters used.
        status: Current task status.
        progress: Progress percentage (0-100).
        result_path: Path to the generated file, if completed.
        error_message: Error description, if failed.
        created_at: Task creation timestamp.
        completed_at: Task completion timestamp, if finished.
    """

    id: int
    user_id: int
    song_id: int
    engine_type: EngineType
    engine_params: dict
    status: TaskStatus
    progress: int
    result_path: str | None = None
    error_message: str | None = None
    created_at: datetime
    completed_at: datetime | None = None

    model_config = {"from_attributes": True}


class CoverListResponse(BaseModel):
    """Schema for paginated list of cover tasks.

    Attributes:
        items: List of cover task records.
        total: Total number of covers matching the query.
        page: Current page number (1-indexed).
        page_size: Number of items per page.
    """

    items: list[CoverResponse]
    total: int
    page: int
    page_size: int


# --- Engine Info Schemas ---

class ModelInfo(BaseModel):
    """Schema for information about an available AI model.

    Attributes:
        id: Unique model identifier.
        name: Human-readable model name.
        description: Brief description of the model.
        engine_type: Which engine this model belongs to.
    """

    id: str
    name: str
    description: str = ""
    engine_type: EngineType


class EngineInfo(BaseModel):
    """Schema for information about an available AI engine.

    Attributes:
        id: Engine identifier.
        name: Human-readable engine name.
        description: Brief description of the engine.
        available: Whether the engine is installed and ready.
        models: List of available models for this engine.
    """

    id: EngineType
    name: str
    description: str
    available: bool = False
    models: list[ModelInfo] = Field(default_factory=list)


# --- WebSocket Progress Schemas ---

class TaskProgressMessage(BaseModel):
    """Schema for real-time task progress updates sent over WebSocket.

    Attributes:
        task_id: Cover task ID.
        status: Current task status.
        progress: Progress percentage (0-100).
        message: Human-readable progress message.
        error: Error message, if the task failed.
    """

    task_id: int
    status: TaskStatus
    progress: int
    message: str = ""
    error: str | None = None
