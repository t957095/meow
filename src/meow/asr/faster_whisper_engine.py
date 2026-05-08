"""faster-whisper ASR engine."""

import logging
from typing import TYPE_CHECKING, Optional

import numpy as np

from .base import BaseASREngine, TranscriptionResult

if TYPE_CHECKING:
    from faster_whisper import WhisperModel

logger = logging.getLogger(__name__)


class FasterWhisperEngine(BaseASREngine):
    """ASR engine using faster-whisper."""

    def __init__(
        self,
        model_size: str = "base",
        device: str = "auto",
        language: str = "en",
    ) -> None:
        self.model_size = model_size
        self.device = device
        self.language = language
        self._model: Optional["WhisperModel"] = None

    @property
    def name(self) -> str:
        return "faster_whisper"

    def _load_model(self) -> "WhisperModel":
        if self._model is None:
            try:
                from faster_whisper import WhisperModel
            except ImportError as exc:
                raise RuntimeError(
                    "faster-whisper not installed. Run: pip install faster-whisper"
                ) from exc
            logger.info("Loading faster-whisper model: %s", self.model_size)
            self._model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type="int8",
            )
        return self._model

    def is_available(self) -> bool:
        try:
            self._load_model()
            return True
        except Exception:
            return False

    def transcribe(self, audio: np.ndarray) -> TranscriptionResult:
        """Transcribe audio using faster-whisper."""
        model = self._load_model()
        segments, info = model.transcribe(
            audio.astype(np.float32),
            language=self.language,
            beam_size=5,
            condition_on_previous_text=False,
        )
        text = " ".join(segment.text.strip() for segment in segments)
        return TranscriptionResult(
            text=text,
            is_final=True,
            confidence=getattr(info, "language_probability", None),
        )

    def unload(self) -> None:
        self._model = None
        import gc

        gc.collect()
