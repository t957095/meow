# Model Backends

## ASR Backends

### faster-whisper (Default)

| Property | Value |
|----------|-------|
| Model | SYSTRAN/faster-whisper |
| Size | 74M (base) |
| Speed | ~2-3x real-time on modern CPU |
| RAM | ~1-1.5 GB |
| GPU | Optional (CPU INT8 by default) |
| Install | `pip install faster-whisper` |

**Best for:** General dictation, real-time streaming

```env
MEOW_ASR_BACKEND=faster_whisper
MEOW_MODEL_SIZE=base
```

### Mock

| Property | Value |
|----------|-------|
| Size | 0 |
| Speed | Instant |
| RAM | 0 |
| Install | Built-in |

**Best for:** UI testing, development without models

```env
MEOW_ASR_BACKEND=mock
```

### VibeVoice-ASR (Experimental)

| Property | Value |
|----------|-------|
| Model | microsoft/VibeVoice-ASR |
| Size | ~16 GB |
| Speed | Very slow on CPU |
| RAM | >16 GB recommended |
| GPU | Strongly recommended |
| Install | `pip install -e ".[vibevoice]"` |

**Best for:** Long-form transcription, batch processing, diarization

```env
MEOW_ASR_BACKEND=vibevoice_asr
```

**Warning:** This model is designed for 60-minute batch transcription, not real-time streaming. CPU inference is impractical for dictation.

## TTS Backends

### VibeVoice-Realtime-0.5B

| Property | Value |
|----------|-------|
| Model | microsoft/VibeVoice-Realtime-0.5B |
| Size | ~1.9 GB |
| Speed | ~300ms first-audio latency |
| RAM | ~2-4 GB |
| GPU | Optional |
| Sample Rate | 24 kHz |
| Install | `pip install -e ".[vibevoice]"` |

**Best for:** TTS readback, streaming speech synthesis

Auto-enabled when model is found at `~/models/VibeVoice-Realtime-0.5B`.

**Voice Presets:** The engine requires `.pt` voice preset files. These are auto-discovered from:
1. `MEOW_TTS_VOICES_DIR` environment variable
2. `~/Downloads/VibeVoice-main/VibeVoice-main/demo/voices/streaming_model/`
3. Model path's `voices/streaming_model/` subdirectory

Available voices include: `en-Carter_man`, `en-Emma_woman`, `de-Spk0_man`, `fr-Spk1_woman`, etc.
