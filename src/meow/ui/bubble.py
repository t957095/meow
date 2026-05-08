"""Floating bubble UI for dictation display."""

import logging
from typing import Optional

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QColor, QFont, QMouseEvent, QPainter, QPainterPath
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget

from .theme import Theme, load_theme

logger = logging.getLogger(__name__)


class BubbleWindow(QWidget):
    """Frameless, draggable floating bubble with taskbar visibility."""

    # Internal signals to marshal UI updates from background threads
    _set_partial = Signal(str)
    _set_final = Signal(str)

    def __init__(self, theme: Optional[Theme] = None) -> None:
        super().__init__()
        self.theme = theme or load_theme("dark")
        self._drag_pos: Optional[QPoint] = None
        self._partial_text = ""
        self._final_text = ""

        self._setup_ui()
        self._setup_window()

        # Connect signals so updates always run on the main (GUI) thread
        self._set_partial.connect(self._do_set_partial_text)
        self._set_final.connect(self._do_set_final_text)

    def _setup_window(self) -> None:
        self.setWindowTitle("Meow")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowMinimizeButtonHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(self.theme.min_width, self.theme.min_height)
        self.setMaximumWidth(self.theme.max_width)

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        self._partial_label = QLabel("")
        self._partial_label.setWordWrap(True)
        self._partial_label.setStyleSheet(
            f"color: {self.theme.partial_text_color}; font-size: {self.theme.font_size}px;"
        )
        layout.addWidget(self._partial_label)

        self._final_label = QLabel("")
        self._final_label.setWordWrap(True)
        self._final_label.setStyleSheet(
            f"color: {self.theme.final_text_color}; font-size: {self.theme.font_size}px;"
            f" font-weight: bold;"
        )
        layout.addWidget(self._final_label)

        # Dictation toggle button
        self._mic_button = QPushButton("🎤 Start Dictation")
        self._mic_button.setStyleSheet(
            f"background-color: {self.theme.accent_color}; color: white;"
            f" border-radius: 6px; padding: 6px;"
        )
        self._mic_button.setCheckable(True)
        layout.addWidget(self._mic_button)

        self.setLayout(layout)

    def set_partial_text(self, text: str) -> None:
        """Update partial (interim) text display — safe from any thread."""
        self._set_partial.emit(text)

    def _do_set_partial_text(self, text: str) -> None:
        """Slot: actually updates the UI (runs on main thread)."""
        self._partial_text = text
        self._partial_label.setText(text)
        self.adjustSize()

    def set_final_text(self, text: str) -> None:
        """Update final text display — safe from any thread."""
        self._set_final.emit(text)

    def _do_set_final_text(self, text: str) -> None:
        """Slot: actually updates the UI (runs on main thread)."""
        self._final_text = text
        self._final_label.setText(text)
        self._partial_label.setText("")
        self._partial_text = ""
        self.adjustSize()

    def set_recording(self, recording: bool) -> None:
        """Update mic button state."""
        self._mic_button.setChecked(recording)
        if recording:
            self._mic_button.setText("⏹ Stop Dictation")
            self._mic_button.setStyleSheet(
                f"background-color: {self.theme.stop_color}; color: white;"
                f" border-radius: 6px; padding: 6px;"
            )
        else:
            self._mic_button.setText("🎤 Start Dictation")
            self._mic_button.setStyleSheet(
                f"background-color: {self.theme.accent_color}; color: white;"
                f" border-radius: 6px; padding: 6px;"
            )

    def set_error_text(self, text: str) -> None:
        """Show a temporary error in the partial text area."""
        self._set_partial.emit(f"⚠️ {text}")

    @property
    def mic_button(self) -> QPushButton:
        return self._mic_button

    def paintEvent(self, event: object) -> None:
        """Custom rounded rect background."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(
            self.rect(),
            self.theme.border_radius,
            self.theme.border_radius,
        )

        color = QColor(self.theme.bg_color)
        color.setAlpha(self.theme.bg_alpha)
        painter.fillPath(path, color)

        pen = painter.pen()
        pen.setColor(QColor(self.theme.border_color))
        pen.setWidth(1)
        painter.setPen(pen)
        painter.drawPath(path)

        painter.end()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_pos is not None and event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_pos = None
