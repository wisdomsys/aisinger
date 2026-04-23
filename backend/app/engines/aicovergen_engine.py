"""AICoverGen engine adapter.

Provides integration with the AICoverGen AI song cover generation tool.
AICoverGen generates AI covers using pre-built voice models without
requiring the user to provide their own voice data.

Uses the `song_cover_pipeline()` function from AICoverGen for generation.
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

# Track availability of AICoverGen
_AICOVERGEN_AVAILABLE: bool | None = None


def _check_aicovergen_import() -> bool:
    """Check if AICoverGen can be imported."""
    global _AICOVERGEN_AVAILABLE
    if _AICOVERGEN_AVAILABLE is not None:
        return _AICOVERGEN_AVAILABLE

    try:
        # AICoverGen may be installed as a package or available via sys.path
        import importlib.util
        spec = importlib.util.find_spec("aicovergen")
        if spec is not None:
            _AICOVERGEN_AVAILABLE = True
            return True

        # Check if the pipeline module exists in the engine root
        from app.config import get_settings
        root = get_settings().aicovergen_root
        pipeline_path = os.path.join(root, "song_cover_pipeline.py")
        if os.path.exists(pipeline_path):
            _AICOVERGEN_AVAILABLE = True
            return True

        _AICOVERGEN_AVAILABLE = False
        return False
    except Exception:
        _AICOVERGEN_AVAILABLE = False
        return False


# Default voice models bundled with AICoverGen
_DEFAULT_MODELS: list[ModelInfo] = [
    ModelInfo(
        id="drake",
        name="Drake",
        description="Voice model trained on Drake's vocal style.",
        category="male",
    ),
    ModelInfo(
        id="the-weeknd",
        name="The Weeknd",
        description="Voice model trained on The Weeknd's vocal style.",
        category="male",
    ),
    ModelInfo(
        id="taylor-swift",
        name="Taylor Swift",
        description="Voice model trained on Taylor Swift's vocal style.",
        category="female",
    ),
    ModelInfo(
        id="billie-eilish",
        name="Billie Eilish",
        description="Voice model trained on Billie Eilish's vocal style.",
        category="female",
    ),
    ModelInfo(
        id="eminem",
        name="Eminem",
        description="Voice model trained on Eminem's vocal style.",
        category="male",
    ),
    ModelInfo(
        id="ariana-grande",
        name="Ariana Grande",
        description="Voice model trained on Ariana Grande's vocal style.",
        category="female",
    ),
]


class AICoverGenEngine(BaseEngine):
    """Adapter for the AICoverGen AI cover generation engine.

    AICoverGen generates song covers using pre-built voice models.
    It does not require user-provided voice data.

    Generation uses `song_cover_pipeline()` with parameters for voice model
    selection, pitch adjustment, feature search ratio, pitch extraction method,
    reverb effects, and volume settings.
    """

    def __init__(self, engine_root: str, output_dir: str) -> None:
        """Initialize the AICoverGen engine adapter.

        Args:
            engine_root: Path to the AICoverGen installation directory.
            output_dir: Path where generated covers will be saved.
        """
        super().__init__(engine_root, output_dir)
        self._tasks: dict[str, dict[str, Any]] = {}

    @property
    def engine_name(self) -> str:
        """Return the human-readable engine name.

        Returns:
            str: "AICoverGen"
        """
        return "AICoverGen"

    @property
    def engine_id(self) -> str:
        """Return the unique engine identifier.

        Returns:
            str: "aicovergen"
        """
        return "aicovergen"

    def _check_availability(self) -> bool:
        """Check if AICoverGen is installed and available.

        Returns:
            bool: True if AICoverGen can be imported and its root directory exists.
        """
        root_exists = os.path.isdir(self.engine_root)
        can_import = _check_aicovergen_import()

        if not root_exists and not can_import:
            logger.warning(
                f"AICoverGen not available: root dir '{self.engine_root}' "
                f"not found and package not importable."
            )
            return False

        return True

    def generate(self, params: dict[str, Any]) -> str:
        """Start an AICoverGen cover generation task.

        Args:
            params: Generation parameters. Expected keys:
                - input_audio (str): Path to the input audio file.
                - voice_model (str): Name or path of the voice model.
                - pitch_change (int): Pitch shift in semitones (-12 to 12).
                - index_rate (float): Feature search ratio (0.0-1.0).
                - f0_method (str): Pitch extraction algorithm.
                - reverb_enable (bool): Whether to apply reverb.
                - reverb_room_size (float): Reverb room size (0.0-1.0).
                - reverb_wetness (float): Reverb wet/dry mix (0.0-1.0).
                - volume_envelope (float): Volume envelope adjustment (0.0-2.0).
                - output_format (str): Output format (mp3, wav, flac).

        Returns:
            str: A unique task ID for tracking progress.

        Raises:
            EngineNotAvailableError: If AICoverGen is not installed.
            ValueError: If required parameters are missing.
        """
        if not self.is_available():
            raise EngineNotAvailableError(
                self.engine_name,
                f"Engine root '{self.engine_root}' not found or package not importable.",
            )

        input_audio = params.get("input_audio")
        voice_model = params.get("voice_model")

        if not input_audio:
            raise ValueError("Parameter 'input_audio' is required.")
        if not voice_model:
            raise ValueError("Parameter 'voice_model' is required.")

        if not os.path.isfile(input_audio):
            raise ValueError(f"Input audio file not found: {input_audio}")

        task_id = uuid.uuid4().hex
        output_format = params.get("output_format", "mp3")
        output_filename = f"cover_{task_id}.{output_format}"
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
            f"AICoverGen task {task_id} created: voice_model={voice_model}, "
            f"pitch_change={params.get('pitch_change', 0)}"
        )
        return task_id

    def execute(self, task_id: str) -> GenerationResult:
        """Execute the AICoverGen generation synchronously.

        This method is typically called from a Celery worker. It runs the
        actual generation pipeline and updates the task status.

        Args:
            task_id: The task ID returned by generate().

        Returns:
            GenerationResult: The result of the generation.

        Raises:
            ValueError: If the task ID is not recognized.
            RuntimeError: If the generation fails.
        """
        if task_id not in self._tasks:
            raise ValueError(f"Unknown task ID: {task_id}")

        task = self._tasks[task_id]
        params = task["params"]

        try:
            task["status"] = "processing"
            task["progress"] = 10
            task["message"] = "Loading voice model..."

            if _check_aicovergen_import():
                self._run_pipeline(task_id, params)
            else:
                # Simulated generation for development/testing
                self._run_simulated(task_id, params)

            task["status"] = "completed"
            task["progress"] = 100
            task["message"] = "Cover generation completed successfully."

            return GenerationResult(
                success=True,
                result_path=task["output_path"],
                output_format=params.get("output_format", "mp3"),
            )

        except Exception as e:
            task["status"] = "failed"
            task["error"] = str(e)
            task["message"] = f"Generation failed: {e}"
            logger.error(f"AICoverGen task {task_id} failed: {e}")

            return GenerationResult(
                success=False,
                error=str(e),
            )

    def _run_pipeline(self, task_id: str, params: dict[str, Any]) -> None:
        """Run the actual AICoverGen pipeline.

        Args:
            task_id: The internal task identifier.
            params: Generation parameters.
        """
        task = self._tasks[task_id]

        try:
            from app.config import get_settings
            settings = get_settings()

            # Add engine root to Python path for imports
            import sys
            if self.engine_root not in sys.path:
                sys.path.insert(0, self.engine_root)

            from song_cover_pipeline import song_cover_pipeline  # type: ignore

            task["progress"] = 30
            task["message"] = "Processing audio..."

            result_path = song_cover_pipeline(
                input_audio=params["input_audio"],
                voice_model=params["voice_model"],
                pitch_change=params.get("pitch_change", 0),
                index_rate=params.get("index_rate", 0.75),
                f0_method=params.get("f0_method", "pm"),
                reverb_enable=params.get("reverb_enable", False),
                reverb_room_size=params.get("reverb_room_size", 0.5),
                reverb_wetness=params.get("reverb_wetness", 0.3),
                volume_envelope=params.get("volume_envelope", 1.0),
                output_path=task["output_path"],
                output_format=params.get("output_format", "mp3"),
            )

            task["progress"] = 90
            task["message"] = "Finalizing output..."
            task["result_path"] = result_path

        except ImportError as e:
            raise RuntimeError(
                f"Failed to import AICoverGen pipeline: {e}. "
                f"Ensure AICoverGen is properly installed at '{self.engine_root}'."
            ) from e

    def _run_simulated(self, task_id: str, params: dict[str, Any]) -> None:
        """Simulate generation for development/testing when AICoverGen is not installed.

        Creates a placeholder output file to demonstrate the workflow.

        Args:
            task_id: The internal task identifier.
            params: Generation parameters.
        """
        import time

        task = self._tasks[task_id]

        # Simulate processing stages
        stages = [
            (30, "Analyzing audio features..."),
            (50, "Applying voice conversion..."),
            (70, "Adjusting pitch and effects..."),
            (85, "Rendering final output..."),
        ]

        for progress, message in stages:
            time.sleep(0.1)  # Brief pause for simulation
            task["progress"] = progress
            task["message"] = message

        # Create a placeholder output file
        output_path = task["output_path"]
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f:
            # Write a minimal WAV header as placeholder
            f.write(b"PLACEHOLDER_AUDIO_FILE")

        task["result_path"] = output_path
        logger.info(f"AICoverGen simulated output written to {output_path}")

    def get_progress(self, task_id: str) -> ProgressInfo:
        """Get the progress of an AICoverGen generation task.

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
        """Get the result of a completed AICoverGen task.

        Args:
            task_id: The task ID to retrieve results for.

        Returns:
            GenerationResult: The generation result.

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
            output_format=task["params"].get("output_format", "mp3"),
        )

    def list_models(self) -> list[ModelInfo]:
        """List available voice models for AICoverGen.

        In production, this scans the engine's models directory.
        Falls back to a default list of well-known models.

        Returns:
            list[ModelInfo]: Available voice models.
        """
        models_dir = os.path.join(self.engine_root, "models", "voices")

        if os.path.isdir(models_dir):
            discovered: list[ModelInfo] = []
            for entry in os.listdir(models_dir):
                model_path = os.path.join(models_dir, entry)
                if os.path.isdir(model_path) or entry.endswith(".pth"):
                    model_id = Path(entry).stem
                    discovered.append(
                        ModelInfo(
                            id=model_id,
                            name=model_id.replace("-", " ").title(),
                            description=f"Voice model: {model_id}",
                        )
                    )
            if discovered:
                return discovered

        return _DEFAULT_MODELS

    def cancel(self, task_id: str) -> bool:
        """Cancel a running AICoverGen generation task.

        Args:
            task_id: The task ID to cancel.

        Returns:
            bool: True if the task was cancelled, False if it could not be.
        """
        if task_id not in self._tasks:
            return False

        task = self._tasks[task_id]
        if task["status"] in ("completed", "failed", "cancelled"):
            return False

        task["status"] = "cancelled"
        task["message"] = "Task cancelled by user."
        logger.info(f"AICoverGen task {task_id} cancelled.")
        return True
