"""Base class for text injection."""

from abc import ABC, abstractmethod


class BaseTextInjector(ABC):
    """Abstract base for text injectors."""

    @abstractmethod
    def inject(self, text: str) -> bool:
        """Type text into the focused application."""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check if injector is available on this platform."""
        ...
