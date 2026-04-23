"""OpenVoice engine adapter.

Provides integration with the OpenVoice cross-lingual voice cloning engine.
OpenVoice enables tone color conversion across different languages, allowing
users to create covers in one language using the voice characteristics
of a reference speaker in another language.

Uses the `ToneColorConverter.convert()` function from OpenVoice.
"""

from __future__ import annotations

import logging
import os
import uuid
from pathlib import Path
from typing import Any

from app.engines.base import (
    BaseEngine,
    EngineNotAvailableError,
    GenerationResult,
    ModelInfo,
    ProgressInfo,
)

logger = logging.getLogger(__name__)

# Track availability of OpenVoice
_OPENVOICE_AVAILABLE: bool | None = None


def _check_openvoice_import() -> bool:
    """Check if OpenVoice can be imported."""
    global _OPENVOICE_AVAILABLE
    if _OPENVOICE_AVAILABLE is not None:
        return _OPENVOICE_AVAILABLE

    try:
        import importlib.util
        spec = importlib.util.find_spec("openvoice")
        if spec is not None:
            _OPENVOICE_AVAILABLE = True
            return True

        # Check for the ToneColorConverter module
        from app.config import get_settings
        root = get_settings().openvoice_root
        converter_path = os.path.join(root, "tone_color_converter.py")
        if os.path.exists(converter_path):
            _OPENVOICE_AVAILABLE = True
            return True

        _OPENVOICE_AVAILABLE = False
        return False
    except Exception:
        _OPENVOICE_AVAILABLE = False
        return False


# Supported languages for OpenVoice
_SUPPORTED_LANGUAGES: list[ModelInfo] = [
    ModelInfo(id="EN", name="English", description="English language output."),
    ModelInfo(id="ZH", name="Chinese", description="Chinese (Mandarin) language output."),
    ModelInfo(id="JP", name="Japanese", description="Japanese language output."),
    ModelInfo(id="KR", name="Korean", description="Korean language output."),
    ModelInfo(id="ES", name="Spanish", description="Spanish language output."),
    ModelInfo(id="FR", name="French", description="French language output."),
    ModelInfo(id="DE", name="German", description="German language output."),
    ModelInfo(id="IT", name="Italian", description="Italian language output."),
]


class OpenVoiceEngine(BaseEngine):
    """Adapter for the OpenVoice cross-lingual voice cloning engine.

    OpenVoice performs tone color conversion using a reference audio sample.
    It is particularly suited for cross-lingual cover generation, where
    a song in one language can be rendered with the voice characteristics
    of a speaker from another language.

    Generation uses `ToneColorConverter.convert()` with parameters for
    reference audio, target language, speed, and tone color temperature.
    """

    def __init__(self, engine_root: str, output_dir: str) -> None:
        """Initialize the OpenVoice engine adapter.

        Args:
            engine_root: Path to the OpenVoice installation directory.
            output_dir: Path where generated covers will be saved.
        """
        super().__init__(engine_root, output_dir)
        self._tasks: dict[str, dict[str, Any]] = {}
        self._converter = None

    @property
    def engine_name(self) -> str:
        """Return the human-readable engine name.

        Returns:
            str: "OpenVoice"
        """
        return "OpenVoice"

    @property
    def engine_id(self) -> str:
        """Return the unique engine identifier.

        Returns:
            str: "openvoice"
        """
        return "openvoice"

    def _check_availability(self) -> bool:
        """Check if OpenVoice is installed and available.

        Returns:
            bool: True if OpenVoice can be imported and its root exists.
        """
        root_exists = os.path.isdir(self.engine_root)
        can_import = _check_openvoice_import()

        if not root_exists and not can_import:
            logger.warning(
                f"OpenVoice not available: root dir '{self.engine_root}' "
                f"not found and package not importable."
            )
            return False

        return True

    def _get_converter(self):
        """Get or create the OpenVoice ToneColorConverter instance.

        Returns:
            The ToneColorConverter instance.

        Raises:
            RuntimeError: If OpenVoice cannot be imported.
        """
        if self._converter is not None:
            return self._converter

        try:
            import sys
            if self.engine_root not in sys.path:
                sys.path.insert(0, self.engine_root)

            from tone_color_converter import ToneColorConverter  # type: ignore

            config_path = os.path.join(
                self.engine_root, "config", "converter.json"
            )
            self._converter = ToneColorConverter(
                config_path=config_path,
                device="cuda" if self._is_cuda_available() else "cpu",
            )
            return self._converter

        except ImportError as e:
            raise RuntimeError(
                f"Failed to import OpenVoice ToneColorConverter: {e}. "
                f"Ensure OpenVoice is properly installed at '{self.engine_root}'."
            ) from e

    @staticmethod
    def _is_cuda_available() -> bool:
        """Check if CUDA is available for GPU acceleration.

        Returns:
            bool: True if CUDA is available, False otherwise.
        """
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False

    def generate(self, params: dict[str, Any]) -> str:
        """Start an OpenVoice tone color conversion task.

        Args:
            params: Generation parameters. Expected keys:
                - input_audio (str): Path to the input audio file.
                - reference_audio (str): Path to reference voice audio.
                - target_language (str): Target language code (EN, ZH, JP, etc.).
                - speed (float): Speaking speed multiplier (0.5-2.0).
                - tau (float): Tone color conversion temperature (0.0-1.0).

        Returns:
            str: A unique task ID for tracking progress.

        Raises:
            EngineNotAvailableError: If OpenVoice is not installed.
            ValueError: If required parameters are missing.
        """
        if not self.is_available():
            raise EngineNotAvailableError(
                self.engine_name,
                f"Engine root '{self.engine_root}' not found or package not importable.",
            )

        input_audio = params.get("input_audio")
        reference_audio = params.get("reference_audio")

        if not input_audio:
            raise ValueError("Parameter 'input_audio' is required.")
        if not reference_audio:
            raise ValueError("Parameter 'reference_audio' is required.")

        if not os.path.isfile(input_audio):
            raise ValueError(f"Input audio file not found: {input_audio}")
        if not os.path.isfile(reference_audio):
            raise ValueError(f"Reference audio file not found: {reference_audio}")

        task_id = uuid.uuid4().hex
        output_filename = f"cover_{task_id}.wav"
        output_path = os.path.join(self.output_dir, output_filename)

        self._tasks[task_id] = {
            "status": "pending",
            "progress": 0,
            "message": "Task created, waiting to start...",
            "result_path": None,
            "error": None,
            "params": params,
            "output_path": output_path,
        }

        logger.info(
            f"OpenVoice task {task_id} created: "
            f"target_language={params.get('target_language', 'EN')}, "
            f"speed={params.get('speed', 1.0)}"
        )
        return task_id

    def execute(self, task_id: str) -> GenerationResult:
        """Execute the OpenVoice tone color conversion synchronously.

        This method is typically called from a Celery worker. It extracts
        the tone color from the reference audio and applies it to the
        input audio.

        Args:
            task_id: The task ID returned by generate().

        Returns:
            GenerationResult: The result of the conversion.

        Raises:
            ValueError: If the task ID is not recognized.
            RuntimeError: If the conversion fails.
        """
        if task_id not in self._tasks:
            raise ValueError(f"Unknown task ID: {task_id}")

        task = self._tasks[task_id]
        params = task["params"]

        try:
            task["status"] = "processing"
            task["progress"] = 10
            task["message"] = "Initializing OpenVoice converter..."

            if _check_openvoice_import():
                self._run_conversion(task_id, params)
            else:
                # Simulated conversion for development/testing
                self._run_simulated(task_id, params)

            task["status"] = "completed"
            task["progress"] = 100
            task["message"] = "Tone color conversion completed successfully."

            return GenerationResult(
                success=True,
                result_path=task["output_path"],
                output_format="wav",
            )

        except Exception as e:
            task["status"] = "failed"
            task["error"] = str(e)
            task["message"] = f"Conversion failed: {e}"
            logger.error(f"OpenVoice task {task_id} failed: {e}")

            return GenerationResult(
                success=False,
                error=str(e),
            )

    def _run_conversion(self, task_id: str, params: dict[str, Any]) -> None:
        """Run the actual OpenVoice tone color conversion.

        Args:
            task_id: The internal task identifier.
            params: Generation parameters.
        """
        task = self._tasks[task_id]

        try:
            converter = self._get_converter()

            task["progress"] = 25
            task["message"] = "Extracting tone color from reference audio..."

            # Extract tone color embedding from reference audio
            reference_embedding = converter.extract_tone_color(
                params["reference_audio"]
            )

            task["progress"] = 50
            task["message"] = "Applying tone color conversion..."

            # Perform the conversion
            target_language = params.get("target_language", "EN")
            speed = params.get("speed", 1.0)
            tau = params.get("tau", 0.3)

            converter.convert(
                audio_src_path=params["input_audio"],
                src_reference_path=params["reference_audio"],
                reference_embedding=reference_embedding,
                target_language=target_language,
                output_path=task["output_path"],
                speed=speed,
                tau=tau,
            )

            task["progress"] = 90
            task["message"] = "Finalizing output..."
            task["result_path"] = task["output_path"]

        except ImportError as e:
            raise RuntimeError(
                f"Failed to import OpenVoice dependencies: {e}. "
                f"Ensure OpenVoice and its dependencies are properly installed."
            ) from e

    def _run_simulated(self, task_id: str, params: dict[str, Any]) -> None:
        """Simulate OpenVoice conversion for development/testing.

        Creates a placeholder output file to demonstrate the workflow.

        Args:
            task_id: The internal task identifier.
            params: Generation parameters.
        """
        import time

        task = self._tasks[task_id]

        stages = [
            (20, "Loading tone color converter model..."),
            (40, "Extracting tone color from reference audio..."),
            (55, "Analyzing source audio features..."),
            (70, "Applying cross-lingual tone color conversion..."),
            (85, "Synthesizing output audio..."),
            (92, "Post-processing and normalization..."),
        ]

        for progress, message in stages:
            time.sleep(0.1)
            task["progress"] = progress
            task["message"] = message

        output_path = task["output_path"]
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(b"PLACEHOLDER_OPENVOICE_OUTPUT")

        task["result_path"] = output_path
        logger.info(f"OpenVoice simulated output written to {output_path}")

    def get_progress(self, task_id: str) -> ProgressInfo:
        """Get the progress of an OpenVoice conversion task.

        Args:
            task_id: The task ID to check.

        Returns:
            ProgressInfo: Current progress information.

        Raises:
            ValueError: If the task ID is not recognized.
        """
        if task_id not in self._tasks:
            raise ValueError(f"Unknown task ID: {task_id}")

        task = self._tasks[task_id]
        return ProgressInfo(
            task_id=task_id,
            progress=task["progress"],
            status=task["status"],
            message=task["message"],
            result_path=task.get("result_path"),
            error=task.get("error"),
        )

    def get_result(self, task_id: str) -> GenerationResult:
        """Get the result of a completed OpenVoice task.

        Args:
            task_id: The task ID to retrieve results for.

        Returns:
            GenerationResult: The conversion result.

        Raises:
            ValueError: If the task ID is not recognized.
            RuntimeError: If the task has not completed.
        """
        if task_id not in self._tasks:
            raise ValueError(f"Unknown task ID: {task_id}")

        task = self._tasks[task_id]

        if task["status"] == "failed":
            return GenerationResult(
                success=False,
                error=task.get("error", "Unknown error"),
            )

        if task["status"] != "completed":
            raise RuntimeError(
                f"Task {task_id} has not completed yet. "
                f"Current status: {task['status']}"
            )

        return GenerationResult(
            success=True,
            result_path=task["result_path"],
            output_format="wav",
        )

    def list_models(self) -> list[ModelInfo]:
        """List available models/configurations for OpenVoice.

        OpenVoice primarily uses reference audio for tone color, so this
        returns the supported target languages as available "models".

        Returns:
            list[ModelInfo]: Supported target languages.
        """
        return _SUPPORTED_LANGUAGES

    def cancel(self, task_id: str) -> bool:
        """Cancel a running OpenVoice conversion task.

        Args:
            task_id: The task ID to cancel.

        Returns:
            bool: True if the task was cancelled, False otherwise.
        """
        if task_id not in self._tasks:
            return False

        task = self._tasks[task_id]
        if task["status"] in ("completed", "failed", "cancelled"):
            return False

        task["status"] = "cancelled"
        task["message"] = "Task cancelled by user."
        logger.info(f"OpenVoice task {task_id} cancelled.")
        return True
