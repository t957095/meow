"""Headless integration test of the full dictation pipeline."""
import time
import numpy as np
import threading

from meow.app.config import Settings
from meow.asr.factory import create_asr_engine
from meow.input.factory import create_text_injector
from meow.realtime_session import RealtimeSession

settings = Settings()
settings.asr_backend = settings.asr_backend.__class__("mock")

asr = create_asr_engine(backend="mock")
injector = create_text_injector()

results = []

def on_partial(text):
    print(f"[PARTIAL] {text}")

def on_final(text):
    print(f"[FINAL] {text}")
    results.append(text)

session = RealtimeSession(
    asr_engine=asr,
    text_injector=injector,
    settings=settings,
    on_partial=on_partial,
    on_final=on_final,
    tts_readback=False,
)

print("Starting session...")
session.start()
time.sleep(2)

# Simulate speech by feeding audio directly into the buffer
print("Simulating speech audio...")
for i in range(50):
    # Fake speech audio (non-zero amplitude)
    audio = np.random.randint(-5000, 5000, size=480, dtype=np.int16)
    session._on_audio(audio)
    time.sleep(0.03)

# Simulate silence to trigger phrase finalization
print("Simulating silence...")
for i in range(60):
    audio = np.zeros(480, dtype=np.int16)
    session._on_audio(audio)
    time.sleep(0.03)

time.sleep(1)

print("Stopping session...")
session.stop()

print(f"\nResults: {results}")
if results:
    print("✅ PIPELINE WORKS — audio → VAD → buffer → ASR → injection")
else:
    print("❌ No results — pipeline broken")
