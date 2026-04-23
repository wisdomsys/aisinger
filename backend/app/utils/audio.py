"""Audio processing utilities for AICoverHub.

Provides helper functions for audio file validation, metadata extraction,
and format conversion. Uses pydub or librosa when available, with graceful
fallbacks when audio libraries are not installed.
"""

from __future__ import annotations

import logging
import os
import shutil
import uuid
from pathlib import Path
from typing import Optional

from app.config import get_settings

logger = logging.getLogger(__name__)

# Track availability of optional audio libraries
try:
    from pydub import AudioSegment

    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

try:
    import librosa

    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False


def validate_audio_file(file_path: str) -> bool:
    """Validate that a file is a supported audio format.

    Checks the file extension against the configured allowed formats
    and verifies the file exists and is non-empty.

    Args:
        file_path: Path to the audio file to validate.

    Returns:
        bool: True if the file is valid, False otherwise.
    """
    settings = get_settings()
    path = Path(file_path)

    if not path.exists():
        logger.warning(f"Audio file does not exist: {file_path}")
        return False

    if path.stat().st_size == 0:
        logger.warning(f"Audio file is empty: {file_path}")
        return False

    extension = path.suffix.lstrip(".").lower()
    if extension not in settings.allowed_audio_formats:
        logger.warning(
            f"Audio format '{extension}' not allowed. "
            f"Allowed: {settings.allowed_audio_formats}"
        )
        return False

    return True


def get_audio_duration(file_path: str) -> Optional[float]:
    """Get the duration of an audio file in seconds.

    Attempts to use pydub first, then falls back to librosa.
    Returns None if neither library is available.

    Args:
        file_path: Path to the audio file.

    Returns:
        Optional[float]: Duration in seconds, or None if unavailable.
    """
    if PYDUB_AVAILABLE:
        try:
            audio = AudioSegment.from_file(file_path)
            return audio.duration_seconds
        except Exception as e:
            logger.error(f"Failed to get duration with pydub: {e}")

    if LIBROSA_AVAILABLE:
        try:
            y, sr = librosa.load(file_path, sr=None, mono=True)
            return float(len(y)) / sr
        except Exception as e:
            logger.error(f"Failed to get duration with librosa: {e}")

    logger.warning(
        "Neither pydub nor librosa is available. Cannot determine audio duration."
    )
    return None


def convert_audio_format(
    input_path: str,
    output_format: str,
    output_dir: str | None = None,
) -> str:
    """Convert an audio file to a different format.

    Requires pydub to be installed. Falls back to returning the original
    file path if pydub is not available.

    Args:
        input_path: Path to the source audio file.
        output_format: Target format (e.g., "mp3", "wav", "flac").
        output_dir: Directory for the output file. Defaults to the same
            directory as the input file.

    Returns:
        str: Path to the converted file, or the original path if conversion
            is not possible.

    Raises:
        RuntimeError: If pydub is not installed and conversion is requested.
    """
    if not PYDUB_AVAILABLE:
        logger.warning("pydub is not installed; cannot convert audio format.")
        return input_path

    input_p = Path(input_path)
    if output_dir is None:
        output_dir = str(input_p.parent)

    output_name = f"{input_p.stem}_converted.{output_format.lower()}"
    output_path = os.path.join(output_dir, output_name)

    try:
        audio = AudioSegment.from_file(input_path)
        audio.export(output_path, format=output_format.lower())
        logger.info(f"Converted {input_path} to {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Audio conversion failed: {e}")
        raise RuntimeError(f"Audio conversion failed: {e}") from e


def generate_unique_filename(original_filename: str, user_id: int) -> str:
    """Generate a unique filename to avoid collisions.

    Creates a filename using the pattern: {user_id}_{uuid}.{extension}

    Args:
        original_filename: The original uploaded filename.
        user_id: The ID of the user uploading the file.

    Returns:
        str: A unique filename string.
    """
    extension = Path(original_filename).suffix.lstrip(".")
    unique_id = uuid.uuid4().hex[:12]
    return f"{user_id}_{unique_id}.{extension}"


def save_upload_file(
    file_content: bytes,
    original_filename: str,
    user_id: int,
    sub_dir: str = "songs",
) -> str:
    """Save an uploaded file to the upload directory.

    Creates the target subdirectory if it does not exist.

    Args:
        file_content: Raw bytes of the uploaded file.
        original_filename: Original name of the uploaded file.
        user_id: ID of the uploading user.
        sub_dir: Subdirectory within the upload folder (e.g., "songs").

    Returns:
        str: The full path where the file was saved.
    """
    settings = get_settings()
    target_dir = settings.upload_path / sub_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    filename = generate_unique_filename(original_filename, user_id)
    file_path = target_dir / filename

    with open(file_path, "wb") as f:
        f.write(file_content)

    logger.info(f"Saved uploaded file to {file_path}")
    return str(file_path)


def delete_file(file_path: str) -> bool:
    """Safely delete a file from the filesystem.

    Args:
        file_path: Path to the file to delete.

    Returns:
        bool: True if the file was deleted, False if it did not exist or
            deletion failed.
    """
    try:
        path = Path(file_path)
        if path.exists():
            path.unlink()
            logger.info(f"Deleted file: {file_path}")
            return True
        logger.warning(f"File does not exist: {file_path}")
        return False
    except Exception as e:
        logger.error(f"Failed to delete file {file_path}: {e}")
        return False


def get_file_size_mb(file_path: str) -> float:
    """Get the size of a file in megabytes.

    Args:
        file_path: Path to the file.

    Returns:
        float: File size in megabytes.
    """
    return Path(file_path).stat().st_size / (1024 * 1024)
