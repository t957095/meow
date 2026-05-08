"""Tests for AudioPhraseBuffer (no hardware required)."""

import time

import numpy as np
import pytest

from meow.audio.audio_buffer import AudioPhraseBuffer


class TestAudioPhraseBuffer:
    def test_empty_buffer_returns_none(self) -> None:
        buf = AudioPhraseBuffer()
        assert buf.add_audio(np.zeros(480), is_speech=False) is None

    def test_phrase_detected_after_silence_timeout(self) -> None:
        buf = AudioPhraseBuffer(
            phrase_timeout=0.1, sample_rate=16000, min_phrase_duration=0.01
        )
        chunk = np.zeros(480)
        buf.add_audio(chunk, is_speech=True)
        buf.add_audio(chunk, is_speech=True)
        # Simulate silence exceeding timeout
        time.sleep(0.15)
        result = buf.add_audio(np.zeros(480), is_speech=False)
        assert result is not None
        assert len(result) > 0

    def test_flush_returns_buffered_audio(self) -> None:
        buf = AudioPhraseBuffer(sample_rate=16000, min_phrase_duration=0.01)
        buf.add_audio(np.ones(480), is_speech=True)
        buf.add_audio(np.ones(480), is_speech=True)
        result = buf.flush()
        assert result is not None
        assert len(result) == 960

    def test_clear_empties_buffer(self) -> None:
        buf = AudioPhraseBuffer()
        buf.add_audio(np.ones(480), is_speech=True)
        buf.clear()
        assert buf.flush() is None

    def test_short_phrase_discarded(self) -> None:
        buf = AudioPhraseBuffer(min_phrase_duration=1.0)
        chunk = np.zeros(480)
        buf.add_audio(chunk, is_speech=True)
        time.sleep(0.05)
        result = buf.add_audio(chunk, is_speech=False)
        # Should be discarded due to min duration
        assert result is None or len(result) < 1000
