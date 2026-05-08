"""Microphone input handling."""

import logging
import queue
import threading
from typing import Callable, Optional

import numpy as np
import sounddevice as sd

logger = logging.getLogger(__name__)


class Microphone:
    """Microphone stream handler."""

    def __init__(
        self,
        sample_rate: int = 16000,
        block_size: int = 480,
        channels: int = 1,
        dtype: str = "int16",
    ) -> None:
        self.sample_rate = sample_rate
        self.block_size = block_size
        self.channels = channels
        self.dtype = dtype
        self._stream: Optional[sd.RawInputStream] = None
        self._queue: queue.Queue[np.ndarray] = queue.Queue()
        self._callback: Optional[Callable[[np.ndarray], None]] = None
        self._thread: Optional[threading.Thread] = None
        self._running = False

    def _audio_callback(
        self, indata: np.ndarray, frames: int, time_info: object, status: object
    ) -> None:
        """SoundDevice callback.

        In PyInstaller bundles sounddevice may pass a raw CFFI buffer
        instead of a numpy array, so we try multiple conversion paths.
        """
        if status:
            logger.warning("Audio status: %s", status)

        if isinstance(indata, np.ndarray):
            audio = indata.copy().flatten()
        else:
            # CFFI buffer fallback — PyInstaller / no-numpy-c-api path
            try:
                audio = np.frombuffer(indata, dtype=self.dtype).copy().flatten()
            except Exception:
                # Last resort: np.array() handles CFFI buffers with
                # __array_interface__ / buffer protocol
                audio = np.array(indata, dtype=self.dtype).copy().flatten()

        logger.debug("Audio callback: frames=%d dtype=%s", frames, audio.dtype)

        if self._callback:
            self._callback(audio)
        else:
            self._queue.put(audio)

    def start(self, callback: Optional[Callable[[np.ndarray], None]] = None) -> bool:
        """Start microphone stream. Returns True on success."""
        if self._running:
            return True

        self._callback = callback
        try:
            self._stream = sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=self.block_size,
                channels=self.channels,
                dtype=self.dtype,
                callback=self._audio_callback,
            )
            self._stream.start()
            self._running = True
            logger.info("Microphone started")
            return True
        except Exception as exc:
            logger.error("Failed to start microphone: %s", exc)
            self._stream = None
            return False

    def stop(self) -> None:
        """Stop microphone stream."""
        if not self._running:
            return

        self._running = False
        if self._stream:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception as exc:
                logger.warning("Error stopping microphone: %s", exc)
            self._stream = None
        logger.info("Microphone stopped")

    def get_audio(self, timeout: Optional[float] = None) -> Optional[np.ndarray]:
        """Get audio chunk from queue."""
        try:
            return self._queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def is_running(self) -> bool:
        return self._running
