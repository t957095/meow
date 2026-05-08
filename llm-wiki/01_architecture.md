# Architecture

## High-Level Data Flow

```
┌─────────────┐     ┌─────┐     ┌──────────────┐     ┌─────────┐     ┌─────────────┐
│  Microphone │────▶│ VAD │────▶│ Audio Buffer │────▶│   ASR   │────▶│ Text Inject │──▶ Active App
│  (16kHz)    │     │     │     │(phrase detect)│     │ Engine  │     │   (typing)  │
└─────────────┘     └─────┘     └──────────────┘     └─────────┘     └─────────────┘
                                                           │
                                                           ▼
                                                    ┌─────────────┐
                                                    │  TTS Engine │──▶ Speakers
                                                    │(readback)   │
                                                    └─────────────┘
                                                           ▲
                                                           │
                                                    ┌─────────────┐
                                                    │  UI Bubble  │
                                                    │(partial/final│
                                                    │  text display│
                                                    └─────────────┘
```

## Module Overview

### `meow.audio`
- **`microphone.py`** — `Microphone` class wraps `sounddevice.RawInputStream`
- **`vad.py`** — `VAD` wrapper around `webrtcvad` with energy fallback
- **`audio_buffer.py`** — `AudioPhraseBuffer` detects phrases based on silence timeout

### `meow.asr`
- **`base.py`** — `BaseASREngine` abstract class + `TranscriptionResult`
- **`factory.py`** — `create_asr_engine()` instantiates backends by name
- **`mock_engine.py`** — `MockEngine` for UI testing without models
- **`faster_whisper_engine.py`** — `FasterWhisperEngine` (default ASR)
- **`vibevoice_engine.py`** — `VibeVoiceASREngine` (experimental, heavy)

### `meow.tts`
- **`base.py`** — `BaseTTSEngine` abstract class + `SynthesisResult`
- **`vibevoice_realtime_engine.py`** — `VibeVoiceRealtimeEngine` using local VibeVoice-Realtime-0.5B

### `meow.ui`
- **`bubble.py`** — `BubbleWindow` frameless draggable Qt widget
- **`tray.py`** — `TrayIcon` system tray with state icons
- **`theme.py`** — `Theme` dataclass + `load_theme()` helper

### `meow.input`
- **`base.py`** — `BaseTextInjector` abstract class
- **`factory.py`** — `create_text_injector()` platform detection
- **`text_injector.py`** — `WindowsInjector`, `LinuxX11Injector`, `NoOpInjector`

### `meow.app`
- **`config.py`** — Pydantic `Settings` with `.env` support

### `meow.utils`
- **`platform.py`** — `get_platform()`, `is_windows()`, `is_linux()`
- **`security.py`** — Log sanitization, audio storage policy markers
- **`logging_config.py`** — `setup_logging()`

### `meow.main`
- **`main.py`** — `MeowApp` Qt application controller
- **`realtime_session.py`** — `RealtimeSession` orchestrates the pipeline

## Technology Stack

| Layer | Technology |
|-------|-----------|
| GUI | PySide6 (Qt6) |
| Audio I/O | sounddevice + PortAudio |
| VAD | webrtcvad-wheels |
| ASR (default) | faster-whisper (CTranslate2) |
| ASR (experimental) | VibeVoice-ASR (PyTorch/Transformers) |
| TTS | VibeVoice-Realtime-0.5B (PyTorch/Transformers) |
| Text injection | pyautogui (Win), xdotool (Linux) |
| Config | pydantic-settings |
| Tests | pytest |
| Lint | ruff |
