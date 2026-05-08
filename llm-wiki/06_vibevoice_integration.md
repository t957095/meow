# VibeVoice Integration

## Overview

Meow integrates Microsoft's VibeVoice family of models:

| Model | Type | Use in Meow |
|-------|------|-------------|
| VibeVoice-Realtime-0.5B | TTS | Readback — speaks transcribed text aloud |
| VibeVoice-ASR | ASR | Experimental batch transcription backend |

## VibeVoice-Realtime-0.5B TTS

### Architecture

- **Parameter size:** 0.5B (deployment-friendly)
- **Latency:** ~300ms first audible audio
- **Max generation:** ~10 minutes continuous speech
- **Sample rate:** 24 kHz
- **Backbone:** Qwen2 decoder + diffusion head

### Loading Pattern

```python
from vibevoice.modular.modeling_vibevoice_streaming_inference import (
    VibeVoiceStreamingForConditionalGenerationInference,
)
from vibevoice.processor.vibevoice_streaming_processor import (
    VibeVoiceStreamingProcessor,
)

processor = VibeVoiceStreamingProcessor.from_pretrained(model_path)
model = VibeVoiceStreamingForConditionalGenerationInference.from_pretrained(
    model_path,
    torch_dtype=torch.float32,      # CPU-safe
    device_map="cpu",
    attn_implementation="sdpa",
)
model.eval()
model.set_ddpm_inference_steps(num_steps=5)  # Fast inference
```

### Voice Presets

Voice presets are pre-computed speaker embeddings stored as `.pt` files:

```python
prefilled_outputs = torch.load("en-Carter_man.pt", map_location="cpu", weights_only=False)

inputs = processor.process_input_with_cached_prompt(
    text="Hello world",
    cached_prompt=prefilled_outputs,
    return_tensors="pt",
)

outputs = model.generate(
    **inputs,
    cfg_scale=1.5,
    tokenizer=processor.tokenizer,
    generation_config={"do_sample": False},
    all_prefilled_outputs=copy.deepcopy(prefilled_outputs),
)
```

### CPU Performance

On a modern CPU:
- First chunk latency: ~2-5 seconds (model loading + first generation)
- RTF (real-time factor): ~0.5x to 2x depending on CPU
- Usable for short phrases and readback

## VibeVoice-ASR

### Architecture

- **Parameter size:** ~7B decoder + tokenizers
- **Total weights:** ~16 GB
- **Max audio:** 60 minutes in a single pass
- **Output:** Structured transcription (speaker, timestamps, text)
- **Backbone:** Qwen2.5-7B decoder

### Loading Pattern

```python
from vibevoice.modular.modeling_vibevoice_asr import VibeVoiceASRForConditionalGeneration
from vibevoice.processor.vibevoice_asr_processor import VibeVoiceASRProcessor

processor = VibeVoiceASRProcessor.from_pretrained(
    model_path,
    language_model_pretrained_name="Qwen/Qwen2.5-1.5B",
)

model = VibeVoiceASRForConditionalGeneration.from_pretrained(
    model_path,
    dtype=torch.float32,
    attn_implementation="sdpa",
    trust_remote_code=True,
)
```

### CPU Warning

This model is **not practical for real-time dictation on CPU**:
- Loading time: several minutes
- Transcription speed: ~0.01x to 0.1x real-time
- RAM usage: >16 GB

It is provided as an experimental backend for batch transcription use cases.

## Model Download Paths

Default local paths (auto-detected):

```
~/models/VibeVoice-Realtime-0.5B/
~/models/VibeVoice-ASR/
```

Override with environment variables:

```powershell
$env:MEOW_TTS_MODEL_PATH="D:\models\VibeVoice-Realtime-0.5B"
```
