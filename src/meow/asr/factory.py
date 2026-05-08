"""ASR engine factory."""

import logging
import os
from typing import Optional

from .base import BaseASREngine
from .mock_engine import MockEngine

logger = logging.getLogger(__name__)


def create_asr_engine(
    backend: str = "faster_whisper",
    model_size: str = "base",
    device: str = "auto",
    language: str = "en",
    model_path: Optional[str] = None,
) -> BaseASREngine:
    """Create an ASR engine by name."""
    backend = backend.lower()

    if backend == "mock":
        return MockEngine()

    if backend == "faster_whisper":
        from .faster_whisper_engine import FasterWhisperEngine

        return FasterWhisperEngine(
            model_size=model_size,
            device=device,
            language=language,
        )

    if backend == "vibevoice_asr":
        from .vibevoice_engine import VibeVoiceASREngine

        path = model_path or os.path.expanduser(
            "~/models/VibeVoice-ASR"
        )
        return VibeVoiceASREngine(
            model_path=path,
            device=device if device != "auto" else "cpu",
        )

    raise ValueError(f"Unknown ASR backend: {backend}")
