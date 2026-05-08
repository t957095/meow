"""Tests for Pydantic Settings."""

import pytest

from meow.app.config import ASRBackend, Settings


class TestSettings:
    def test_default_backend(self) -> None:
        config = Settings()
        assert config.asr_backend == ASRBackend.FASTER_WHISPER

    def test_default_model_size(self) -> None:
        config = Settings()
        assert config.model_size == "base"

    def test_backend_from_string(self) -> None:
        config = Settings(asr_backend="mock")
        assert config.asr_backend == ASRBackend.MOCK

    def test_vad_aggressiveness_range(self) -> None:
        config = Settings()
        assert 0 <= config.vad_aggressiveness <= 3
