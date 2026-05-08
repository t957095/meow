"""Security and privacy utilities."""

import logging

logger = logging.getLogger(__name__)


def sanitize_log_message(msg: str) -> str:
    """Sanitize a message for logging (remove potential PII)."""
    # For now, just return as-is. In production, could redact patterns.
    return msg


def ensure_no_audio_storage() -> None:
    """Ensure audio data is never written to disk."""
    # This is a policy marker function.
    logger.debug("Audio storage policy: in-memory only")
