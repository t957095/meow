"""Shared pytest fixtures."""

import pytest


@pytest.fixture
def sample_audio():
    """Return a sample silent audio chunk."""
    import numpy as np

    return np.zeros(16000, dtype=np.float32)
