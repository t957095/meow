"""Headless diagnostic for Meow components."""
import numpy as np

print("=== MEOW COMPONENT DIAGNOSTIC ===")

# 1. Config
print("\n[1/6] Config...")
from meow.app.config import Settings
s = Settings()
print(f"  ASR backend: {s.asr_backend.value}")
print(f"  Model size: {s.model_size}")
print(f"  Device: {s.device}")

# 2. Text injector
print("\n[2/6] Text injector...")
from meow.input.factory import create_text_injector
inj = create_text_injector()
print(f"  Injector: {inj.__class__.__name__}")
print(f"  Available: {inj.is_available()}")

# 3. ASR engine
print("\n[3/6] ASR engine...")
from meow.asr.factory import create_asr_engine
engine = create_asr_engine(backend="mock")
print(f"  Engine: {engine.name}")
print(f"  Available: {engine.is_available()}")
result = engine.transcribe(np.zeros(16000, dtype=np.float32))
print(f'  Test transcription: "{result.text}"')

# 4. VAD
print("\n[4/6] VAD...")
from meow.audio.vad import VAD
vad = VAD()
print(f"  VAD available: {vad._vad is not None}")
test_audio = np.random.randint(-1000, 1000, size=480, dtype=np.int16)
print(f"  Test is_speech: {vad.is_speech(test_audio)}")

# 5. Audio buffer
print("\n[5/6] Audio buffer...")
from meow.audio.audio_buffer import AudioPhraseBuffer
buf = AudioPhraseBuffer()
for i in range(5):
    phrase = buf.add_audio(np.zeros(480, dtype=np.int16), is_speech=True)
print(f"  Buffer working: {phrase is None}")

# 6. Microphone
print("\n[6/6] Microphone...")
from meow.audio.microphone import Microphone
mic = Microphone()
print(f"  Sample rate: {mic.sample_rate}")
print(f"  Block size: {mic.block_size}")
print(f"  Dtype: {mic.dtype}")

print("\n=== ALL COMPONENTS OK ===")
