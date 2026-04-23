"""Abstract base class for AI engine adapters.

Defines the interface that all engine adapters must implement.
Each engine (AICoverGen, RVC, OpenVoice) provides a concrete implementation.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ModelInfo:
    """Information about an available AI model.

    Attributes:
        id: Unique model identifier.
        name: Human-readable model name.
        description: Brief description of the model.
        category: Optional category grouping (e.g., "male", "female").
    """

    id: str
    name: str
    description: str = ""
    category: str | None = None


@dataclass
class ProgressInfo:
    """Progress information for a running generation task.

    Attributes:
        task_id: The engine-internal task identifier.
        progress: Progress percentage from 0 to 100.
        status: Current status string (e.g., "processing", "completed", "failed").
        message: Human-readable status message.
        result_path: Path to the result file, if completed.
        error: Error message, if failed.
    """

    task_id: str
    progress: int = 0
    status: str = "pending"
    message: str = ""
    result_path: str | None = None
    error: str | None = None


@dataclass
class GenerationResult:
    """Result of a completed generation task.

    Attributes:
        success: Whether the generation was successful.
        result_path: Path to the generated audio file.
        output_format: Format of the output file.
        duration: Duration of the output in seconds, if known.
        error: Error message, if the generation failed.
    """

    success: bool
    result_path: str | None = None
    output_format: str = "mp3"
    duration: float | None = None
    error: str | None = None


class BaseEngine(ABC):
    """Abstract base class for all AI engine adapters.

    Each concrete engine must implement the methods defined here to provide
    a uniform interface for cover generation, progress tracking, and model
    management.
    """

    def __init__(self, engine_root: str, output_dir: str) -> None:
        """Initialize the engine adapter.

        Args:
            engine_root: Path to the engine's installation directory.
            output_dir: Path where generated output files should be stored.
        """
        self.engine_root = engine_root
        self.output_dir = output_dir
        self._is_available: bool | None = None

    @property
    @abstractmethod
    def engine_name(self) -> str:
        """Return the human-readable name of this engine.

        Returns:
            str: Engine name.
        """
        ...

    @property
    @abstractmethod
    def engine_id(self) -> str:
        """Return the unique identifier for this engine.

        Returns:
            str: Engine identifier (e.g., "aicovergen", "rvc", "openvoice").
        """
        ...

    def is_available(self) -> bool:
        """Check whether this engine is installed and ready to use.

        Performs a runtime check for the engine's dependencies and
        installation directory. Results are cached after the first call.

        Returns:
            bool: True if the engine is available, False otherwise.
        """
        if self._is_available is not None:
            return self._is_available

        self._is_available = self._check_availability()
        return self._is_available

    @abstractmethod
    def _check_availability(self) -> bool:
        """Perform the actual availability check.

        Subclasses should check for the engine's Python package,
        installation directory, and any required model files.

        Returns:
            bool: True if the engine is available.
        """
        ...

    @abstractmethod
    def generate(self, params: dict[str, Any]) -> str:
        """Start a cover generation task.

        Args:
            params: Engine-specific generation parameters.

        Returns:
            str: A task ID that can be used to track progress.

        Raises:
            EngineNotAvailableError: If the engine is not installed.
            ValueError: If the parameters are invalid.
        """
        ...

    @abstractmethod
    def get_progress(self, task_id: str) -> ProgressInfo:
        """Check the progress of a generation task.

        Args:
            task_id: The task ID returned by generate().

        Returns:
            ProgressInfo: Current progress information.

        Raises:
            ValueError: If the task ID is not recognized.
        """
        ...

    @abstractmethod
    def get_result(self, task_id: str) -> GenerationResult:
        """Get the result of a completed generation task.

        Args:
            task_id: The task ID returned by generate().

        Returns:
            GenerationResult: The generation result including the output file path.

        Raises:
            ValueError: If the task ID is not recognized.
            RuntimeError: If the task has not completed yet.
        """
        ...

    @abstractmethod
    def list_models(self) -> list[ModelInfo]:
        """List all available models for this engine.

        Returns:
            list[ModelInfo]: Information about each available model.
        """
        ...

    @abstractmethod
    def cancel(self, task_id: str) -> bool:
        """Cancel a running generation task.

        Args:
            task_id: The task ID to cancel.

        Returns:
            bool: True if the task was successfully cancelled, False otherwise.
        """
        ...


class EngineNotAvailableError(Exception):
    """Raised when an AI engine is not installed or not configured."""

    def __init__(self, engine_name: str, reason: str = "") -> None:
        self.engine_name = engine_name
        self.reason = reason
        message = f"Engine '{engine_name}' is not available."
        if reason:
            message += f" Reason: {reason}"
        super().__init__(message)
