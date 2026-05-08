"""Main entry point for Meow dictation app."""

import logging
import os
import signal
import sys
from typing import Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from .app.config import Settings
from .asr.factory import create_asr_engine
from .input.factory import create_text_injector
from .realtime_session import RealtimeSession
from .tts.base import BaseTTSEngine
from .ui.bubble import BubbleWindow
from .ui.tray import TrayIcon
from .utils.logging_config import setup_logging

logger = logging.getLogger(__name__)


class SingleInstance:
    """Windows named mutex for single-instance enforcement."""

    def __init__(self, name: str = "MeowDictationApp_SingleInstance") -> None:
        self.name = name
        self._mutex = None

    def try_lock(self) -> bool:
        try:
            import ctypes
            from ctypes import wintypes

            kernel32 = ctypes.windll.kernel32
            self._mutex = kernel32.CreateMutexW(None, wintypes.BOOL(True), self.name)
            return kernel32.GetLastError() != 183  # ERROR_ALREADY_EXISTS
        except Exception:
            # Fallback: always allow on non-Windows
            return True

    def unlock(self) -> None:
        if self._mutex:
            try:
                import ctypes
                ctypes.windll.kernel32.ReleaseMutex(self._mutex)
                ctypes.windll.kernel32.CloseHandle(self._mutex)
            except Exception:
                pass
            self._mutex = None


class MeowApp:
    """Application controller."""

    def __init__(self) -> None:
        self.settings = Settings()
        setup_logging(self.settings.log_level)

        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.app.setApplicationName("Meow")
        self.app.setApplicationDisplayName("Meow Dictation")

        self.bubble = BubbleWindow()
        self.tray = TrayIcon()

        self.asr_engine = create_asr_engine(
            backend=self.settings.asr_backend.value,
            model_size=self.settings.model_size,
            device=self.settings.device,
            language=self.settings.language,
        )
        self.text_injector = create_text_injector()

        # TTS readback engine (VibeVoice-Realtime)
        self.tts_engine: Optional[BaseTTSEngine] = self._create_tts_engine()

        self.session: RealtimeSession = RealtimeSession(
            asr_engine=self.asr_engine,
            text_injector=self.text_injector,
            settings=self.settings,
            tts_engine=self.tts_engine,
            on_partial=self.bubble.set_partial_text,
            on_final=self.bubble.set_final_text,
            tts_readback=self.tts_engine is not None,
        )

        self._connect_signals()
        self._start_focus_tracker()

    def _start_focus_tracker(self) -> None:
        """Track the real target window so injection goes to the right app."""
        if hasattr(self.text_injector, "update_target"):
            timer = QTimer(self.app)
            timer.timeout.connect(self.text_injector.update_target)
            timer.start(200)

    def _create_tts_engine(self) -> Optional[BaseTTSEngine]:
        """Create TTS engine if model is available."""
        tts_path = os.environ.get(
            "MEOW_TTS_MODEL_PATH",
            os.path.expanduser("~/models/VibeVoice-Realtime-0.5B"),
        )
        if not os.path.isdir(tts_path):
            logger.info("TTS model not found at %s, skipping readback", tts_path)
            return None

        try:
            from .tts.vibevoice_realtime_engine import VibeVoiceRealtimeEngine

            device = self.settings.device if self.settings.device != "auto" else "cpu"
            engine = VibeVoiceRealtimeEngine(
                model_path=tts_path,
                device=device,
                inference_steps=5,
            )
            logger.info("TTS engine created: %s", engine.name)
            return engine
        except Exception as exc:
            logger.warning("Failed to create TTS engine: %s", exc)
            return None

    def _connect_signals(self) -> None:
        self.tray.toggle_dictation_requested.connect(self._toggle_dictation)
        self.tray.show_hide_requested.connect(self._toggle_bubble)
        self.tray.quit_requested.connect(self.quit)
        self.bubble.mic_button.clicked.connect(self._toggle_dictation)

    def _toggle_dictation(self) -> None:
        if self.session._running:
            self.session.stop()
            self.tray.set_recording(False)
            self.bubble.set_recording(False)
        else:
            ok = self.session.start()
            if ok:
                self.tray.set_recording(True)
                self.bubble.set_recording(True)
            else:
                self.bubble.set_error_text("Mic error — check log")

    def _toggle_bubble(self) -> None:
        if self.bubble.isVisible():
            self.bubble.hide()
        else:
            self.bubble.show()
            self.bubble.raise_()
            self.bubble.activateWindow()

    def run(self) -> int:
        """Run the application."""
        tts_name = self.tts_engine.name if self.tts_engine else "none"
        logger.info(
            "Meow starting - ASR: %s, TTS: %s",
            self.asr_engine.name,
            tts_name,
        )
        self.bubble.show()
        self.tray.show()
        return self.app.exec()

    def quit(self) -> None:
        """Clean shutdown."""
        self.session.stop()
        self.asr_engine.unload()
        if self.tts_engine:
            self.tts_engine.unload()
        self.app.quit()


def main() -> int:
    """CLI entry point."""
    # Single-instance check
    single = SingleInstance()
    if not single.try_lock():
        app = QApplication(sys.argv)
        QMessageBox.warning(
            None,
            "Meow Already Running",
            "Meow is already running.\nCheck the system tray icon.",
        )
        return 1

    meow_app = MeowApp()

    # Handle Ctrl+C gracefully
    signal.signal(signal.SIGINT, lambda *args: meow_app.quit())

    try:
        return meow_app.run()
    finally:
        single.unlock()


if __name__ == "__main__":
    sys.exit(main())
