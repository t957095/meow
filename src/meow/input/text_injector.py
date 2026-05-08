"""Platform-specific text injectors."""

import logging
import subprocess
import time
from typing import Optional

import pyperclip

from .base import BaseTextInjector

logger = logging.getLogger(__name__)


def _get_foreground_window() -> int:
    """Get current foreground window handle."""
    import ctypes

    return ctypes.windll.user32.GetForegroundWindow()


def _get_window_title(hwnd: int) -> str:
    """Get window title from handle."""
    import ctypes
    from ctypes import wintypes

    length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
    if length == 0:
        return ""
    buf = ctypes.create_unicode_buffer(length + 1)
    ctypes.windll.user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def _set_foreground_window(hwnd: int) -> None:
    """Activate a window by handle."""
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    # Attach to the foreground thread to get permission
    fg = user32.GetForegroundWindow()
    fg_thread = user32.GetWindowThreadProcessId(fg, None)
    target_thread = user32.GetWindowThreadProcessId(hwnd, None)
    if fg_thread != target_thread:
        user32.AttachThreadInput(fg_thread, target_thread, True)
    user32.SetForegroundWindow(hwnd)
    if fg_thread != target_thread:
        user32.AttachThreadInput(fg_thread, target_thread, False)


class NoOpInjector(BaseTextInjector):
    """Fallback injector that does nothing."""

    def inject(self, text: str) -> bool:
        logger.info("[NoOpInjector] Would inject: %s", text)
        return False

    def is_available(self) -> bool:
        return True


class WindowsInjector(BaseTextInjector):
    """Windows text injection using clipboard + Ctrl+V.

    Remembers the last non-Meow foreground window so dictation
    text goes to the correct app even after clicking the bubble.
    """

    def __init__(self) -> None:
        self._last_target_hwnd: Optional[int] = None
        self._meow_titles = {"Meow", "Meow Dictation"}

    def update_target(self) -> None:
        """Call this periodically to track the real target window."""
        hwnd = _get_foreground_window()
        title = _get_window_title(hwnd)
        if title and not any(m in title for m in self._meow_titles):
            self._last_target_hwnd = hwnd
            logger.debug("Tracking target window: %s", title)

    def inject(self, text: str) -> bool:
        try:
            import pyautogui

            # If current foreground is Meow bubble, switch to tracked target
            current = _get_foreground_window()
            current_title = _get_window_title(current)
            if any(m in current_title for m in self._meow_titles):
                if self._last_target_hwnd:
                    logger.info("Switching focus to target window for injection")
                    _set_foreground_window(self._last_target_hwnd)
                    time.sleep(0.05)
                else:
                    logger.warning("No tracked target window — click your target app first")
                    return False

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
