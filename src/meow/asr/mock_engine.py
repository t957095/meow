"""Mock ASR engine for testing without a model."""

import random
import time
from typing import TYPE_CHECKING

import numpy as np

from .base import BaseASREngine, TranscriptionResult

if TYPE_CHECKING:
    pass

logger = __import__("logging").getLogger(__name__)


class MockEngine(BaseASREngine):
    """Mock ASR engine that returns rotating canned responses."""

    RESPONSES = [
        "This is a test transcription from the mock engine.",
        "Hello world, dictation is working great!",
        "The quick brown fox jumps over the lazy dog.",
        "Meow is a lightweight cross-platform dictation app.",
        "Local-only processing means your voice stays private.",
        "Real-time speech to text without the cloud.",
    ]

    def __init__(self) -> None:
        self._index = 0

    @property
    def name(self) -> str:
        return "mock"

    def is_available(self) -> bool:
        return True

    def transcribe(self, audio: np.ndarray) -> TranscriptionResult:
        """Return a rotating canned response."""
        # Simulate processing delay
        time.sleep(random.uniform(0.1, 0.3))
        text = self.RESPONSES[self._index % len(self.RESPONSES)]
        self._index += 1
        return TranscriptionResult(text=text, is_final=True)

    def unload(self) -> None:
        pass
