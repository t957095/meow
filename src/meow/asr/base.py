"""Base classes for ASR engines."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class TranscriptionResult:
    """Result from ASR engine."""

    text: str = ""
    is_final: bool = True
    confidence: Optional[float] = None


class BaseASREngine(ABC):
    """Abstract base for all ASR engines."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Engine name."""
        ...

    @abstractmethod
    def transcribe(self, audio: "np.ndarray") -> TranscriptionResult:
        """Transcribe audio to text."""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check if engine is ready to use."""
        ...

    @abstractmethod
    def unload(self) -> None:
        """Release resources."""
        ...
