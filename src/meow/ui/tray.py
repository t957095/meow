"""System tray icon and menu."""

import logging
from typing import Callable, Optional

from PySide6.QtCore import Signal
from PySide6.QtGui import QAction, QIcon, QPixmap, QColor, QPainter
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

logger = logging.getLogger(__name__)


class TrayIcon(QSystemTrayIcon):
    """System tray with state indicators."""

    toggle_dictation_requested = Signal()
    show_hide_requested = Signal()
    quit_requested = Signal()

    def __init__(self, parent: Optional[object] = None) -> None:
        super().__init__(parent)
        self._create_icons()
        self.setIcon(self._idle_icon)
        self.setToolTip("Meow - Dictation")
        self._build_menu()
        self.activated.connect(self._on_activated)

    def _create_icons(self) -> None:
        """Generate simple colored circle icons."""
        self._idle_icon = self._create_circle_icon(QColor("#888888"))
        self._recording_icon = self._create_circle_icon(QColor("#f44336"))
        self._ready_icon = self._create_circle_icon(QColor("#4CAF50"))

    def _create_circle_icon(self, color: QColor, size: int = 64) -> QIcon:
        """Create a simple circle icon."""
        pixmap = QPixmap(size, size)
        pixmap.fill(QColor("transparent"))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(color)
        painter.setPen(color)
        painter.drawEllipse(4, 4, size - 8, size - 8)
        painter.end()
        return QIcon(pixmap)

    def _build_menu(self) -> None:
        menu = QMenu()

        self._toggle_action = QAction("Start Dictation", menu)
        self._toggle_action.triggered.connect(self.toggle_dictation_requested.emit)
        menu.addAction(self._toggle_action)

        show_action = QAction("Show/Hide Window", menu)
        show_action.triggered.connect(self.show_hide_requested.emit)
        menu.addAction(show_action)

        menu.addSeparator()

        quit_action = QAction("Quit", menu)
        quit_action.triggered.connect(self.quit_requested.emit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_hide_requested.emit()

    def set_recording(self, recording: bool) -> None:
        """Update icon to reflect recording state."""
        if recording:
            self.setIcon(self._recording_icon)
            self._toggle_action.setText("Stop Dictation")
        else:
            self.setIcon(self._ready_icon)
            self._toggle_action.setText("Start Dictation")
