"""Application configuration."""

from enum import Enum
from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ASRBackend(str, Enum):
    """Available ASR backends."""

    FASTER_WHISPER = "faster_whisper"
    MOCK = "mock"
    VIBEVOICE_ASR = "vibevoice_asr"


class Settings(BaseSettings):
    """Application settings with .env support."""

    model_config = SettingsConfigDict(
        env_file=".env",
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
