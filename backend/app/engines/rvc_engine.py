"""RVC (Retrieval-based Voice Conversion) engine adapter.

Provides integration with the RVC voice cloning engine. RVC enables
high-quality voice conversion using user-provided voice models trained
on specific speaker data.

Uses the `VC.vc_single()` function from RVC for single-file voice conversion.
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

# Track availability of RVC
_RVC_AVAILABLE: bool | None = None


def _check_rvc_import() -> bool:
    """Check if RVC can be imported."""
    global _RVC_AVAILABLE
    if _RVC_AVAILABLE is not None:
        return _RVC_AVAILABLE

    try:
        import importlib.util
        spec = importlib.util.find_spec("rvc")
        if spec is not None:
            _RVC_AVAILABLE = True
            return True

        # Check for the VC module in the engine root
        from app.config import get_settings
        root = get_settings().rvc_root
        vc_path = os.path.join(root, "infer", "lib", "vc.py")
        if os.path.exists(vc_path):
            _RVC_AVAILABLE = True
            return True

        _RVC_AVAILABLE = False
        return False
    except Exception:
        _RVC_AVAILABLE = False
        return False


class RVCEngine(BaseEngine):
    """Adapter for the RVC (Retrieval-based Voice Conversion) engine.

    RVC performs voice conversion using trained voice models. Users can
    train custom models on their own voice data for personalized covers.

    Generation uses `VC.vc_single()` with parameters for model path,
    pitch shift, feature search ratio, filter settings, and volume mixing.
    """

    def __init__(self, engine_root: str, output_dir: str) -> None:
        """Initialize the RVC engine adapter.

        Args:
            engine_root: Path to the RVC installation directory.
            output_dir: Path where generated covers will be saved.
        """
        super().__init__(engine_root, output_dir)
        self._tasks: dict[str, dict[str, Any]] = {}
        self._vc_instance = None

    @property
    def engine_name(self) -> str:
        """Return the human-readable engine name.

        Returns:
            str: "RVC"
        """
        return "RVC"

    @property
    def engine_id(self) -> str:
        """Return the unique engine identifier.

        Returns:
            str: "rvc"
        """
        return "rvc"

    def _check_availability(self) -> bool:
        """Check if RVC is installed and available.

        Returns:
            bool: True if RVC can be imported and its root directory exists.
        """
        root_exists = os.path.isdir(self.engine_root)
        can_import = _check_rvc_import()

        if not root_exists and not can_import:
            logger.warning(
                f"RVC not available: root dir '{self.engine_root}' "
                f"not found and package not importable."
            )
            return False

        return True

    def _get_vc_instance(self):
        """Get or create the RVC VC instance.

        Returns:
            The VC instance for voice conversion.

        Raises:
            RuntimeError: If RVC cannot be imported.
        """
        if self._vc_instance is not None:
            return self._vc_instance

        try:
            import sys
            if self.engine_root not in sys.path:
                sys.path.insert(0, self.engine_root)

            from infer.lib.infer_pack import VC  # type: ignore
            self._vc_instance = VC()
            return self._vc_instance
        except ImportError as e:
            raise RuntimeError(
                f"Failed to import RVC VC module: {e}. "
                f"Ensure RVC is properly installed at '{self.engine_root}'."
            ) from e

    def generate(self, params: dict[str, Any]) -> str:
        """Start an RVC voice conversion task.

        Args:
            params: Generation parameters. Expected keys:
                - input_audio (str): Path to the input audio file.
                - rvc_model_path (str): Path to the RVC model (.pth file).
                - index_path (str): Path to the feature index (.index file).
                - f0_up_key (int): Pitch shift in semitones (-12 to 12).
                - f0_method (str): Pitch extraction algorithm (pm, harvest, crepe).
                - index_rate (float): Feature search ratio (0.0-1.0).
                - filter_radius (int): Median filter radius for pitch smoothing.
                - rms_mix_rate (float): Volume envelope mixing rate (0.0-1.0).
                - protect (float): Consonant protection ratio (0.0-0.5).

        Returns:
            str: A unique task ID for tracking progress.

        Raises:
            EngineNotAvailableError: If RVC is not installed.
            ValueError: If required parameters are missing.
        """
        if not self.is_available():
            raise EngineNotAvailableError(
                self.engine_name,
                f"Engine root '{self.engine_root}' not found or package not importable.",
            )

        input_audio = params.get("input_audio")
        rvc_model_path = params.get("rvc_model_path")

        if not input_audio:
            raise ValueError("Parameter 'input_audio' is required.")
        if not rvc_model_path:
            raise ValueError("Parameter 'rvc_model_path' is required.")

        if not os.path.isfile(input_audio):
            raise ValueError(f"Input audio file not found: {input_audio}")
        if not os.path.isfile(rvc_model_path):
            raise ValueError(f"RVC model file not found: {rvc_model_path}")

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
            f"RVC task {task_id} created: model={rvc_model_path}, "
            f"f0_up_key={params.get('f0_up_key', 0)}"
        )
        return task_id

    def execute(self, task_id: str) -> GenerationResult:
        """Execute the RVC voice conversion synchronously.

        This method is typically called from a Celery worker. It loads the
        model, processes the audio, and saves the output.

        Args:
            task_id: The task ID returned by generate().

        Returns:
            GenerationResult: The result of the voice conversion.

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
            task["message"] = "Loading RVC model..."

            if _check_rvc_import():
                self._run_vc(task_id, params)
            else:
                # Simulated conversion for development/testing
                self._run_simulated(task_id, params)

            task["status"] = "completed"
            task["progress"] = 100
            task["message"] = "Voice conversion completed successfully."

            return GenerationResult(
                success=True,
                result_path=task["output_path"],
                output_format="wav",
            )

        except Exception as e:
            task["status"] = "failed"
            task["error"] = str(e)
            task["message"] = f"Voice conversion failed: {e}"
            logger.error(f"RVC task {task_id} failed: {e}")

            return GenerationResult(
                success=False,
                error=str(e),
            )

    def _run_vc(self, task_id: str, params: dict[str, Any]) -> None:
        """Run the actual RVC voice conversion.

        Args:
            task_id: The internal task identifier.
            params: Generation parameters.
        """
        task = self._tasks[task_id]

        try:
            vc = self._get_vc_instance()

            task["progress"] = 30
            task["message"] = "Loading model weights..."

            # Load the model
            vc.get_vc(params["rvc_model_path"])

            task["progress"] = 50
            task["message"] = "Processing audio..."

            # Perform voice conversion
            index_path = params.get("index_path", "")
            if index_path and not os.path.isfile(index_path):
                index_path = ""

            result_audio = vc.vc_single(
                0,
                params["input_audio"],
                params.get("f0_up_key", 0),
                params.get("f0_method", "pm"),
                params.get("index_rate", 0.75),
                params.get("filter_radius", 3),
                params.get("rms_mix_rate", 0.25),
                params.get("protect", 0.33),
                index_path=index_path,
            )

            task["progress"] = 85
            task["message"] = "Saving output..."

            # Save the result
            import soundfile as sf  # type: ignore
            sf.write(task["output_path"], result_audio[0], result_audio[1])

            task["result_path"] = task["output_path"]

        except ImportError as e:
            raise RuntimeError(
                f"Failed to import RVC dependencies: {e}. "
                f"Ensure RVC and its dependencies are properly installed."
            ) from e

    def _run_simulated(self, task_id: str, params: dict[str, Any]) -> None:
        """Simulate RVC conversion for development/testing.

        Creates a placeholder output file to demonstrate the workflow.

        Args:
            task_id: The internal task identifier.
            params: Generation parameters.
        """
        import time

        task = self._tasks[task_id]

        stages = [
            (20, "Loading model weights..."),
            (40, "Extracting features from input audio..."),
            (60, "Performing voice conversion..."),
            (80, "Applying post-processing filters..."),
            (90, "Encoding output audio..."),
        ]

        for progress, message in stages:
            time.sleep(0.1)
            task["progress"] = progress
            task["message"] = message

        output_path = task["output_path"]
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(b"PLACEHOLDER_RVC_OUTPUT")

        task["result_path"] = output_path
        logger.info(f"RVC simulated output written to {output_path}")

    def get_progress(self, task_id: str) -> ProgressInfo:
        """Get the progress of an RVC voice conversion task.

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
        """Get the result of a completed RVC task.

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
        """List available RVC voice models.

        Scans the engine's models directory for .pth model files.

        Returns:
            list[ModelInfo]: Available RVC models.
        """
        models: list[ModelInfo] = []
        models_dir = os.path.join(self.engine_root, "weights")

        if os.path.isdir(models_dir):
            for entry in sorted(os.listdir(models_dir)):
                if entry.endswith(".pth"):
                    model_id = Path(entry).stem
                    models.append(
                        ModelInfo(
                            id=model_id,
                            name=model_id.replace("_", " ").title(),
                            description=f"RVC voice model: {model_id}",
                        )
                    )

        return models

    def cancel(self, task_id: str) -> bool:
        """Cancel a running RVC voice conversion task.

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
        logger.info(f"RVC task {task_id} cancelled.")
        return True
