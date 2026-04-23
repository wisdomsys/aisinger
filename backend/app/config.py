"""Application configuration using pydantic-settings.

All settings can be overridden via environment variables or a .env file.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import list as ListType

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Application environment modes."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class EngineType(str, Enum):
    """Supported AI engine types."""

    AICOVERGEN = "aicovergen"
    RVC = "rvc"
    OPENVOICE = "openvoice"


class TaskStatus(str, Enum):
    """Cover generation task statuses."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Settings(BaseSettings):
    """Main application settings loaded from environment variables.

    All fields can be overridden via environment variables prefixed with APP_.
    For example, APP_DATABASE_URL overrides the database_url field.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="APP_",
    )

    # --- Application ---
    app_name: str = "AICoverHub"
    app_version: str = "1.0.0"
    app_description: str = "AI Song Cover Generation Platform"
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = True
    api_prefix: str = "/api"
    secret_key: str = Field(
        default="change-me-in-production-use-a-long-random-string",
        description="Secret key for JWT signing and general security.",
    )
    allowed_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        description="CORS allowed origins.",
    )

    # --- Database ---
    database_url: str = Field(
        default="sqlite+aiosqlite:///./aicoverhub.db",
        description="SQLAlchemy database URL. Use postgresql+asyncpg for production.",
    )
    database_echo: bool = Field(
        default=False,
        description="Echo SQL statements for debugging.",
    )

    # --- JWT ---
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # --- Redis ---
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis URL for Celery broker and result backend.",
    )

    # --- Celery ---
    celery_broker_url: str = Field(
        default="redis://localhost:6379/1",
        description="Celery broker URL.",
    )
    celery_result_backend: str = Field(
        default="redis://localhost:6379/2",
        description="Celery result backend URL.",
    )

    # --- File Storage ---
    upload_dir: str = Field(
        default="./uploads",
        description="Directory for uploaded song files.",
    )
    output_dir: str = Field(
        default="./outputs",
        description="Directory for generated cover files.",
    )
    max_upload_size_mb: int = Field(
        default=50,
        description="Maximum file upload size in megabytes.",
    )
    allowed_audio_formats: list[str] = Field(
        default=["mp3", "wav", "flac", "ogg"],
        description="Allowed audio file formats for upload.",
    )

    # --- AI Engine Paths ---
    aicovergen_root: str = Field(
        default="./engines/AICoverGen",
        description="Path to AICoverGen installation.",
    )
    rvc_root: str = Field(
        default="./engines/RVC",
        description="Path to RVC installation.",
    )
    openvoice_root: str = Field(
        default="./engines/OpenVoice",
        description="Path to OpenVoice installation.",
    )

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_origins(cls, v: str | list[str]) -> list[str]:
        """Parse CORS origins from comma-separated string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @property
    def upload_path(self) -> Path:
        """Return upload directory as a Path object."""
        return Path(self.upload_dir)

    @property
    def output_path(self) -> Path:
        """Return output directory as a Path object."""
        return Path(self.output_dir)

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment == Environment.PRODUCTION


def get_settings() -> Settings:
    """Create and return a cached Settings instance.

    Returns:
        Settings: The application settings singleton.
    """
    return Settings()
