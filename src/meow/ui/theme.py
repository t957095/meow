"""Theme and styling constants."""

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class Theme:
    """UI theme definition."""

    bg_color: str
    bg_alpha: int
    text_color: str
    partial_text_color: str
    final_text_color: str
    accent_color: str
    stop_color: str
    close_color: str
    border_color: str
    font_family: str
    font_size: int
    button_size: int
    border_radius: int
    min_width: int
    min_height: int
    max_width: int


def load_theme(name: str = "dark") -> Theme:
    """Load a theme by name."""
    themes: Dict[str, Theme] = {
        "dark": Theme(
            bg_color="#2d2d2d",
            bg_alpha=230,
            text_color="#ffffff",
            partial_text_color="#888888",
            final_text_color="#ffffff",
            accent_color="#4CAF50",
            stop_color="#f44336",
            close_color="#888888",
            border_color="#555555",
            font_family="Segoe UI, Arial, sans-serif",
            font_size=13,
            button_size=28,
            border_radius=12,
            min_width=260,
            min_height=100,
            max_width=400,
        ),
        "light": Theme(
            bg_color="#f5f5f5",
            bg_alpha=230,
            text_color="#333333",
            partial_text_color="#999999",
            final_text_color="#333333",
            accent_color="#4CAF50",
            stop_color="#f44336",
            close_color="#888888",
            border_color="#cccccc",
            font_family="Segoe UI, Arial, sans-serif",
            font_size=13,
            button_size=28,
            border_radius=12,
            min_width=260,
            min_height=100,
            max_width=400,
        ),
        "system": Theme(
            bg_color="#2d2d2d",
            bg_alpha=230,
            text_color="#ffffff",
            partial_text_color="#888888",
            final_text_color="#ffffff",
            accent_color="#4CAF50",
            stop_color="#f44336",
            close_color="#888888",
            border_color="#555555",
            font_family="Segoe UI, Arial, sans-serif",
            font_size=13,
            button_size=28,
            border_radius=12,
            min_width=260,
            min_height=100,
            max_width=400,
        ),
    }
    return themes.get(name, themes["dark"])
