"""Tests for platform utilities."""

from meow.utils.platform import get_platform, is_linux, is_windows


class TestPlatform:
    def test_get_platform_returns_string(self) -> None:
        platform = get_platform()
        assert isinstance(platform, str)
        assert platform in ("windows", "linux", "macos", "unknown")

    def test_platform_consistency(self) -> None:
        assert is_windows() == (get_platform() == "windows")
        assert is_linux() == (get_platform() == "linux")
