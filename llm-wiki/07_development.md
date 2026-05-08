# Development Guide

## Project Structure

```
meow/
├── src/meow/               # Main source code
│   ├── __init__.py
│   ├── __main__.py         # python -m meow entry point
│   ├── main.py             # Qt app controller
│   ├── realtime_session.py # Pipeline orchestration
│   ├── app/
│   │   └── config.py       # Pydantic settings
│   ├── asr/
│   │   ├── base.py
│   │   ├── factory.py
│   │   ├── mock_engine.py
│   │   ├── faster_whisper_engine.py
│   │   └── vibevoice_engine.py
│   ├── audio/
│   │   ├── audio_buffer.py
│   │   ├── microphone.py
│   │   └── vad.py
│   ├── input/
│   │   ├── base.py
│   │   ├── factory.py
│   │   ├── text_injector.py
│   │   └── linux_wayland_notes.md
│   ├── tts/
│   │   ├── base.py
│   │   └── vibevoice_realtime_engine.py
│   ├── ui/
│   │   ├── bubble.py
│   │   ├── tray.py
│   │   └── theme.py
│   └── utils/
│       ├── platform.py
│       ├── security.py
│       └── logging_config.py
├── tests/                  # pytest suite
├── scripts/                # Setup and dev scripts
├── .github/workflows/      # CI/CD
├── llm-wiki/              # This documentation
├── pyproject.toml
├── README.md
└── .env.example
```

## Adding a New ASR Backend

1. Create `src/meow/asr/my_engine.py`:

```python
from .base import BaseASREngine, TranscriptionResult
import numpy as np

class MyEngine(BaseASREngine):
    @property
    def name(self) -> str:
        return "my_engine"

    def is_available(self) -> bool:
        return True

    def transcribe(self, audio: np.ndarray) -> TranscriptionResult:
        return TranscriptionResult(text="transcribed", is_final=True)

    def unload(self) -> None:
        pass
```

2. Register in `src/meow/asr/factory.py`:

```python
if backend == "my_engine":
    from .my_engine import MyEngine
    return MyEngine()
```

3. Add to `src/meow/app/config.py`:

```python
class ASRBackend(str, Enum):
    FASTER_WHISPER = "faster_whisper"
    MOCK = "mock"
    MY_ENGINE = "my_engine"
```

4. Add tests in `tests/test_my_engine.py`

## Adding a New TTS Backend

Same pattern in `src/meow/tts/`.

## Code Style

- Line length: 100 characters (ruff)
- Type hints on all public functions
- No hardcoded paths or secrets
- Docstrings for all classes and public methods

## Running Tests

```bash
pytest tests/ -v
```

With coverage:
```bash
pytest tests/ -v --cov=src/meow --cov-report=term-missing
```

## Linting

```bash
ruff check src/
ruff format src/
```

## Type Checking

```bash
mypy src/meow/
```
