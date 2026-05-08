"""Tests for text injection (no platform required)."""

from meow.input.base import BaseTextInjector
from meow.input.text_injector import NoOpInjector


class TestNoOpInjector:
    def test_inject_returns_false(self) -> None:
        injector = NoOpInjector()
        assert injector.inject("test text") is False

    def test_is_available(self) -> None:
        injector = NoOpInjector()
        assert injector.is_available() is True
