# Configuration

## Environment Variables

All settings use the `MEOW_` prefix. Create a `.env` file in the project root:

```env
# ASR Backend: faster_whisper | mock | vibevoice_asr
MEOW_ASR_BACKEND=faster_whisper

# Whisper model size: tiny | base | small | medium | large
MEOW_MODEL_SIZE=base

# Device: auto | cpu | cuda
MEOW_DEVICE=auto

# Language code (en, zh, de, etc.)
MEOW_LANGUAGE=en

# VAD aggressiveness (0-3, higher = more aggressive filtering)
MEOW_VAD_AGGRESSIVENESS=2

# Silence timeout before phrase is finalized (seconds)
MEOW_PHRASE_TIMEOUT=1.5

# Sample rate for audio capture (Hz)
MEOW_SAMPLE_RATE=16000

# Log level: DEBUG | INFO | WARNING | ERROR
MEOW_LOG_LEVEL=INFO

# TTS model path (optional)
MEOW_TTS_MODEL_PATH=C:\Users\sinof\models\VibeVoice-Realtime-0.5B

# TTS voices directory (optional, auto-discovered if not set)
MEOW_TTS_VOICES_DIR=C:\Users\sinof\Downloads\VibeVoice-main\VibeVoice-main\demo\voices\streaming_model
```

## Pydantic Settings

Settings are defined in `src/meow/app/config.py` using `pydantic-settings`:

```python
from meow.app.config import Settings

config = Settings()
print(config.asr_backend)      # ASRBackend.FASTER_WHISPER
print(config.model_size)       # "base"
print(config.vad_aggressiveness)  # 2
```

Validation:
- `model_size` must be one of: `tiny`, `base`, `small`, `medium`, `large`
- `vad_aggressiveness` must be 0-3
- `phrase_timeout` must be > 0

## Runtime Overrides

You can override any setting via environment variable at runtime:

```powershell
$env:MEOW_ASR_BACKEND="mock"
$env:MEOW_PHRASE_TIMEOUT="2.0"
python -m meow
```

```bash
MEOW_ASR_BACKEND=mock MEOW_LOG_LEVEL=DEBUG python -m meow
```
