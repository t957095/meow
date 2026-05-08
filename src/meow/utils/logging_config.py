"""Logging configuration."""

import logging
import sys
from pathlib import Path


def setup_logging(level: str = "INFO") -> None:
    """Configure logging for the application."""
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Only log timing/status, never transcript content
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    root_logger = logging.getLogger("meow")
    root_logger.setLevel(log_level)

    # Console handler (visible when running from terminal)
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(formatter)
    root_logger.addHandler(console)

    # File handler (always written so windowed .exe can be diagnosed)
    log_dir = Path.home() / ".meow"
    log_dir.mkdir(exist_ok=True)
    file_handler = logging.FileHandler(log_dir / "meow.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Reduce noise from third-party libs
    logging.getLogger("faster_whisper").setLevel(logging.WARNING)
