"""Text injector factory."""

import logging

from .base import BaseTextInjector
from .text_injector import LinuxX11Injector, NoOpInjector, WindowsInjector
from ..utils.platform import is_linux, is_windows

logger = logging.getLogger(__name__)


def create_text_injector() -> BaseTextInjector:
    """Create the best available text injector for the platform."""
    if is_windows():
        injector = WindowsInjector()
        if injector.is_available():
            return injector

    if is_linux():
        injector = LinuxX11Injector()
        if injector.is_available():
            return injector

    logger.warning("No platform injector available, using NoOp")
    return NoOpInjector()
