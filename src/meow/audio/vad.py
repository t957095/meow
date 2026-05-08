"""Voice Activity Detection using webrtcvad."""

import collections
import logging
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)


class VAD:
    """Voice Activity Detection wrapper."""

    def __init__(self, aggressiveness: int = 2, sample_rate: int = 16000) -> None:
        self.sample_rate = sample_rate
        self._vad: Optional[object] = None

        try:
            import webrtcvad

            self._vad = webrtcvad.Vad(aggressiveness)
        except ImportError:
            logger.warning("webrtcvad not installed, VAD disabled")

    def is_speech(self, audio: np.ndarray) -> bool:
        """Check if audio contains speech."""
        if self._vad is None:
            # Fallback: simple energy threshold
            energy = np.sqrt(np.mean(audio.astype(np.float32) ** 2))
            return energy > 500.0

        # Convert to 16-bit PCM bytes
        if audio.dtype == np.int16:
            pcm = audio.tobytes()
        else:
            # Float input (e.g., float32/float64) — scale to int16
            pcm = (audio * 32767).astype(np.int16).tobytes()

        # webrtcvad requires specific frame durations: 10, 20, or 30 ms
        frame_duration_ms = 30
        frame_length = int(self.sample_rate * frame_duration_ms / 1000) * 2  # bytes

        if len(pcm) < frame_length:
            return False

        return self._vad.is_speech(pcm[:frame_length], self.sample_rate)
