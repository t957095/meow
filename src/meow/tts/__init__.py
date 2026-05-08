"""TTS module."""

from .base import BaseTTSEngine, SynthesisResult
from .vibevoice_realtime_engine import VibeVoiceRealtimeEngine

__all__ = ["BaseTTSEngine", "SynthesisResult", "VibeVoiceRealtimeEngine"]
