"""Tests for VibeVoice engine imports (no model load required)."""

import pytest


class TestVibeVoiceASREngine:
    def test_import(self) -> None:
        from meow.asr.vibevoice_engine import VibeVoiceASREngine

        assert VibeVoiceASREngine is not None

    def test_name(self) -> None:
        from meow.asr.vibevoice_engine import VibeVoiceASREngine

        engine = VibeVoiceASREngine(model_path="/fake/path")
        assert engine.name == "vibevoice_asr"


class TestVibeVoiceTTSEngine:
    def test_import(self) -> None:
        from meow.tts.vibevoice_realtime_engine import VibeVoiceRealtimeEngine

        assert VibeVoiceRealtimeEngine is not None

    def test_name(self) -> None:
        from meow.tts.vibevoice_realtime_engine import VibeVoiceRealtimeEngine

        engine = VibeVoiceRealtimeEngine(model_path="/fake/path")
        assert engine.name == "vibevoice_realtime"
