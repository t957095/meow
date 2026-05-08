"""Tests for MockEngine (no model required)."""

import numpy as np
import pytest

from meow.asr.mock_engine import MockEngine


class TestMockEngine:
    def test_name(self) -> None:
        engine = MockEngine()
        assert engine.name == "mock"

    def test_is_available(self) -> None:
        engine = MockEngine()
        assert engine.is_available() is True

    def test_transcribe_returns_text(self) -> None:
        engine = MockEngine()
        audio = np.zeros(16000)
        result = engine.transcribe(audio)
        assert result.text
        assert result.is_final is True

    def test_transcribe_returns_different_responses(self) -> None:
        engine = MockEngine()
        audio = np.zeros(16000)
        results = [engine.transcribe(audio).text for _ in range(10)]
        assert len(set(results)) > 1  # Should rotate through responses

    def test_unload(self) -> None:
        engine = MockEngine()
        engine.unload()  # Should not raise
