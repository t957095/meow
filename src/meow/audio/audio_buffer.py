"""Audio buffer with phrase detection."""

import time
from collections import deque
from typing import Optional

import numpy as np


class AudioPhraseBuffer:
    """Buffer that detects phrases based on VAD and silence timeout."""

    def __init__(
        self,
        phrase_timeout: float = 1.5,
        max_phrase_duration: float = 30.0,
        min_phrase_duration: float = 0.5,
        sample_rate: int = 16000,
    ) -> None:
        self.phrase_timeout = phrase_timeout
        self.max_phrase_duration = max_phrase_duration
        self.min_phrase_duration = min_phrase_duration
        self.sample_rate = sample_rate

        self._buffer: deque[np.ndarray] = deque()
        self._last_speech_time: Optional[float] = None
        self._phrase_start_time: Optional[float] = None
        self._in_phrase = False

    def add_audio(
        self, audio: np.ndarray, is_speech: bool
    ) -> Optional[np.ndarray]:
        """Add audio chunk. Returns complete phrase if detected."""
        now = time.time()

        if is_speech:
            self._buffer.append(audio)
            self._last_speech_time = now
            if not self._in_phrase:
                self._in_phrase = True
                self._phrase_start_time = now
            return None

        # Silence
        if not self._in_phrase:
            return None

        self._buffer.append(audio)

        # Check timeout
        if self._last_speech_time is not None:
            silence_duration = now - self._last_speech_time
            if silence_duration >= self.phrase_timeout:
                return self._finalize_phrase()

        # Check max duration
        if self._phrase_start_time is not None:
            duration = now - self._phrase_start_time
            if duration >= self.max_phrase_duration:
                return self._finalize_phrase()

        return None

    def _finalize_phrase(self) -> Optional[np.ndarray]:
        """Finalize current phrase and return audio."""
        if not self._buffer:
            return None

        audio = np.concatenate(list(self._buffer))
        self._buffer.clear()
        self._in_phrase = False
        self._last_speech_time = None
        self._phrase_start_time = None

        duration = len(audio) / self.sample_rate
        if duration < self.min_phrase_duration:
            return None

        return audio

    def flush(self) -> Optional[np.ndarray]:
        """Force finalize any buffered audio."""
        return self._finalize_phrase()

    def clear(self) -> None:
        """Clear the buffer."""
        self._buffer.clear()
        self._in_phrase = False
        self._last_speech_time = None
        self._phrase_start_time = None
