# Testing

## Test Philosophy

All tests must work **without hardware** — no microphone, no GPU, no model weights required.

## Test Inventory

| Test File | Coverage | Hardware Required |
|-----------|----------|-------------------|
| `test_audio_buffer.py` | AudioPhraseBuffer phrase detection, flush, clear | No |
| `test_mock_asr.py` | MockEngine responses, rotation, unload | No |
| `test_config.py` | Pydantic settings validation | No |
| `test_text_injector.py` | NoOpInjector fallback | No |
| `test_platform.py` | Platform detection consistency | No |
| `test_vibevoice_engines.py` | Import and name validation only | No |

## Running Tests

```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_audio_buffer.py -v

# With coverage
pytest tests/ --cov=src/meow --cov-report=html
```

## CI Pipeline

GitHub Actions runs on:
- OS: `ubuntu-latest`, `windows-latest`
- Python: `3.11`, `3.12`, `3.13`

Steps:
1. Checkout
2. Install system deps (Ubuntu only: `portaudio19-dev`)
3. `pip install -e ".[dev]"`
4. `ruff check src/`
5. `pytest tests/ -v`

## Adding Tests

When adding a new engine, provide at minimum:

```python
def test_import(self) -> None:
    from meow.asr.my_engine import MyEngine
    assert MyEngine is not None

def test_name(self) -> None:
    from meow.asr.my_engine import MyEngine
    engine = MyEngine()
    assert engine.name == "my_engine"
```

Full integration tests that load actual models should be skipped by default:

```python
@pytest.mark.skipif(
    not os.path.isdir(os.path.expanduser("~/models/VibeVoice-Realtime-0.5B")),
    reason="Model not downloaded"
)
def test_tts_synthesize():
    ...
```
