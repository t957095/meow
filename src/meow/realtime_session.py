"""Realtime dictation session orchestration."""

import logging
import queue
import threading
from typing import Callable, Optional

import numpy as np
import sounddevice as sd

from .app.config import Settings
from .asr.base import BaseASREngine
from .audio.audio_buffer import AudioPhraseBuffer
from .audio.microphone import Microphone
from .audio.vad import VAD
from .input.base import BaseTextInjector
from .tts.base import BaseTTSEngine

logger = logging.getLogger(__name__)


class RealtimeSession:
    """Orchestrates mic → VAD → buffer → ASR → injection → TTS playback."""

    def __init__(
        self,
        asr_engine: BaseASREngine,
        text_injector: BaseTextInjector,
        settings: Settings,
        tts_engine: Optional[BaseTTSEngine] = None,
        on_partial: Optional[Callable[[str], None]] = None,
        on_final: Optional[Callable[[str], None]] = None,
        tts_readback: bool = True,
    ) -> None:
        self.asr_engine = asr_engine
        self.text_injector = text_injector
        self.tts_engine = tts_engine
        self.settings = settings
        self.on_partial = on_partial
        self.on_final = on_final
        self.tts_readback = tts_readback

        self._vad = VAD(
            aggressiveness=settings.vad_aggressiveness,
            sample_rate=settings.sample_rate,
        )
        self._buffer = AudioPhraseBuffer(
            phrase_timeout=settings.phrase_timeout,
            sample_rate=settings.sample_rate,
        )
        self._mic = Microphone(sample_rate=settings.sample_rate)

        self._phrase_queue: queue.Queue[np.ndarray] = queue.Queue()
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def start(self) -> bool:
        """Start dictation session. Returns True on success."""
        if self._running:
            return True

        mic_ok = self._mic.start(callback=self._on_audio)
        if not mic_ok:
            logger.error("Cannot start session — microphone failed")
            return False

        self._running = True
        self._thread = threading.Thread(target=self._process_loop, daemon=True)
        self._thread.start()
        logger.info("Realtime session started")
        return True

    def stop(self) -> None:
        """Stop dictation session."""
        if not self._running:
            return

        self._running = False
        self._mic.stop()

        # Flush any remaining audio
        remaining = self._buffer.flush()
        if remaining is not None:
            self._transcribe_and_inject(remaining)

        if self._thread:
            self._thread.join(timeout=2.0)

        logger.info("Realtime session stopped")

    def _on_audio(self, audio: np.ndarray) -> None:
        """Callback from microphone — must return quickly."""
        is_speech = self._vad.is_speech(audio)
        phrase = self._buffer.add_audio(audio, is_speech)
        if phrase is not None:
            logger.debug("Phrase finalized: %.2fs", len(phrase) / self.settings.sample_rate)
            # Offload to worker thread; never block the audio callback
            self._phrase_queue.put(phrase)

    def _process_loop(self) -> None:
        """Background worker that drains phrases and runs ASR."""
        while self._running:
            try:
                phrase = self._phrase_queue.get(timeout=0.1)
            except queue.Empty:
                continue
            logger.debug("Processing phrase: %.2fs", len(phrase) / self.settings.sample_rate)
            self._transcribe_and_inject(phrase)

    def _play_audio(self, audio: np.ndarray, sample_rate: int = 24000) -> None:
        """Play audio through speakers."""
        try:
            sd.play(audio.astype(np.float32), samplerate=sample_rate)
            sd.wait()
        except Exception as exc:
            logger.error("Audio playback failed: %s", exc)

    def _speak_text(self, text: str) -> None:
        """Speak text using TTS engine."""
        if not self.tts_engine or not text.strip():
            return
        try:
            result = self.tts_engine.synthesize(text)
            if result.audio is not None:
                logger.info("TTS readback: %d samples at %d Hz", len(result.audio), result.sample_rate)
                self._play_audio(result.audio, result.sample_rate)
        except Exception as exc:
            logger.error("TTS synthesis failed: %s", exc)

    def _transcribe_and_inject(self, audio: np.ndarray) -> None:
        """Transcribe audio, inject text, and optionally speak it back."""
        try:
            if self.on_partial:
                self.on_partial("...")

            result = self.asr_engine.transcribe(audio)

            if result.text.strip():
                if self.on_final:
                    self.on_final(result.text)
                self.text_injector.inject(result.text)
                logger.info("Transcribed and injected: %s", result.text)

                # TTS readback
                if self.tts_readback:
                    self._speak_text(result.text)
        except Exception as exc:
            logger.error("Transcription/injection failed: %s", exc)
