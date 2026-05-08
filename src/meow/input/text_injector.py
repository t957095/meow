"""Platform-specific text injectors."""

import logging
import subprocess
from typing import Optional

import pyperclip

from .base import BaseTextInjector

logger = logging.getLogger(__name__)


class NoOpInjector(BaseTextInjector):
    """Fallback injector that does nothing."""

    def inject(self, text: str) -> bool:
        logger.info("[NoOpInjector] Would inject: %s", text)
        return False

    def is_available(self) -> bool:
        return True


class WindowsInjector(BaseTextInjector):
    """Windows text injection using clipboard + Ctrl+V."""

    def inject(self, text: str) -> bool:
        try:
            import pyautogui

            old_clipboard = pyperclip.paste()
            pyperclip.copy(text)
            pyautogui.keyDown('ctrl')
            pyautogui.keyDown('v')
            pyautogui.keyUp('v')
            pyautogui.keyUp('ctrl')
            pyperclip.copy(old_clipboard)
            return True
        except Exception as exc:
            logger.error("Windows injection failed: %s", exc)
            return False

    def is_available(self) -> bool:
        try:
            import pyautogui
            import pyperclip

            return True
        except ImportError:
            return False


class LinuxX11Injector(BaseTextInjector):
    """Linux X11 text injection using xdotool."""

    def inject(self, text: str) -> bool:
        try:
            old_clipboard = pyperclip.paste()
            pyperclip.copy(text)
            subprocess.run(["xdotool", "key", "ctrl+v"], check=True, timeout=5)
            pyperclip.copy(old_clipboard)
            return True
        except Exception as exc:
            logger.error("Linux X11 injection failed: %s", exc)
            return False

    def is_available(self) -> bool:
        try:
            subprocess.run(
                ["xdotool", "--version"],
                check=True,
                capture_output=True,
                timeout=2,
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
