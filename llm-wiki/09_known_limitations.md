# Known Limitations

## Linux Wayland Text Injection

**Status:** Blocked by design

Wayland's security model prevents cross-application synthetic input. There is no X11 `SendEvent` equivalent.

**Workarounds (all limited):**
- `ydotool` — uinput-based, ASCII only, requires root
- `wtype` — limited compositor support
- `dotool` — uinput-based

**Recommendation:** Use X11 session for now.

## VibeVoice-ASR on CPU

**Status:** Impractical

- Model size: ~16 GB weights
- RAM required: >16 GB
- Speed on CPU: ~0.01x-0.1x real-time
- Loading time: several minutes

**Recommendation:** Use `faster-whisper` for real-time dictation. VibeVoice-ASR is kept as an experimental backend for batch transcription on GPU.

## VibeVoice-Realtime TTS First-Load Delay

**Status:** Acceptable

The PyTorch model takes 10-30 seconds to load on CPU depending on disk speed. Subsequent generations are fast (~300ms first chunk after loading).

**Mitigation:** Model stays loaded in memory while app is running.

## Global Hotkeys

**Status:** Not implemented

Qt's native global hotkey support is limited. `pynput` could be used but requires careful threading integration with Qt's event loop.

**Planned:** Phase 4

## Noise Suppression

**Status:** Not implemented

Current VAD uses webrtcvad or simple energy threshold. No RNNoise or spectral gating is applied.

**Mitigation:** Whisper models are robust to moderate noise. Use a headset for best results.

## No Audio Storage Policy

**Status:** By design

Audio is processed in memory and discarded. There is no way to review or replay past dictation sessions.

**Rationale:** Privacy-first design — no audio ever touches disk.
