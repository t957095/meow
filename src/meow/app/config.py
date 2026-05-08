"""Application configuration."""

import sys
from enum import Enum
from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _find_env_file() -> Optional[Path]:
    """Find .env file in likely locations (exe dir, cwd, project root)."""
    candidates = []

    # When running from PyInstaller bundle, check the .exe's directory
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).parent
        candidates.append(exe_dir / ".env")
    else:
        # Development: check cwd and project root
        candidates.append(Path(".env").resolve())
        candidates.append(Path(__file__).parent.parent.parent.parent / ".env")

    for p in candidates:
        if p.exists():
            return p
    return None


class ASRBackend(str, Enum):
    """Available ASR backends."""

    FASTER_WHISPER = "faster_whisper"
    MOCK = "mock"
    VIBEVOICE_ASR = "vibevoice_asr"


class Settings(BaseSettings):
    """Application settings with .env support."""

    model_config = SettingsConfigDict(
        env_file=str(_find_env_file() or ".env"),
        env_file_encoding="utf-8",
        env_prefix="MEOW_",
        extra="ignore",
    )

    asr_backend: ASRBackend = Field(default=ASRBackend.FASTER_WHISPER)
    model_size: str = Field(default="base")
    device: str = Field(default="auto")
    language: str = Field(default="en")
    vad_aggressiveness: int = Field(default=2, ge=0, le=3)
    phrase_timeout: float = Field(default=1.5, gt=0)
    sample_rate: int = Field(default=16000)
    log_level: str = Field(default="INFO")

    @field_validator("asr_backend", mode="before")
    @classmethod
    def validate_backend(cls, v: Optional[str]) -> ASRBackend:
        if isinstance(v, str):
            return ASRBackend(v.lower())
        return v

    @field_validator("model_size")
    @classmethod
    def validate_model_size(cls, v: str) -> str:
        allowed = {"tiny", "base", "small", "medium", "large"}
        if v not in allowed:
            raise ValueError(f"model_size must be one of {allowed}")
        return v
