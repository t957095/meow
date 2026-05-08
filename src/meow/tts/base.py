"""Base classes for TTS engines."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass
class SynthesisResult:
    """Result from TTS engine."""

    audio: Optional[np.ndarray] = None
    sample_rate: int = 24000
    text: str = ""


class BaseTTSEngine(ABC):
    """Abstract base for all TTS engines."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Engine name."""
        ...

    @abstractmethod
    def synthesize(self, text: str) -> SynthesisResult:
        """Synthesize text to speech."""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check if engine is available."""
        ...

    @abstractmethod
    def unload(self) -> None:
        """Release resources."""
        ...
