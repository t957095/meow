# Troubleshooting

## App won't start

### `ModuleNotFoundError: No module named 'meow'`
```bash
pip install -e ".[dev]"
```

### `ImportError: cannot import name 'VibeVoiceASRForConditionalGeneration'`
```bash
pip install -e ".[vibevoice]"
# or
pip install -e /path/to/VibeVoice
```

### Qt platform plugin errors
```powershell
$env:QT_QPA_PLATFORM="offscreen"   # headless
$env:QT_QPA_PLATFORM="windows"     # force Windows
```

## ASR Issues

### `faster-whisper` not found
```bash
pip install faster-whisper
```

### Transcription is empty
- Check microphone permissions in OS settings
- Increase `MEOW_VAD_AGGRESSIVENESS` (try `0` or `1`)
- Check `MEOW_PHRASE_TIMEOUT` — may be too short

### Mock engine returns same text every time
The mock engine rotates through 6 canned responses. Call `transcribe()` multiple times to see rotation.

## TTS Issues

### No audio playback after dictation
1. Check that `~/models/VibeVoice-Realtime-0.5B` exists
2. Check that voice preset `.pt` files are found in logs
3. Verify speakers are not muted
4. Check `sounddevice` can access audio output:
   ```python
   import sounddevice as sd
   print(sd.query_devices())
   ```

### TTS model loads very slowly
Expected on CPU. First load takes 10-30 seconds. The model stays loaded while app runs.

### `RuntimeError: No voice preset found`
Download voice presets from the VibeVoice repo:
```bash
git clone https://github.com/microsoft/VibeVoice.git
# Or copy from existing download:
cp -r ~/Downloads/VibeVoice-main/VibeVoice-main/demo/voices ~/models/VibeVoice-Realtime-0.5B/
```

## Text Injection Issues

### Text not appearing in target app
1. Check that the target app has keyboard focus
2. Try the NoOpInjector to verify text is being generated:
   ```python
   from meow.input.text_injector import NoOpInjector
   inj = NoOpInjector()
   inj.inject("test")
   ```
3. On Linux, verify `xdotool` is installed:
   ```bash
   xdotool --version
   ```

### Clipboard corruption on Windows
The Windows injector uses clipboard save/set/paste/restore. Very rapid dictation may occasionally interfere with clipboard content.

## Performance Issues

### High CPU usage
- Use `mock` ASR backend for UI testing
- Reduce `MEOW_SAMPLE_RATE` to 8000 (lower quality)
- Close other applications

### Audio latency / choppy playback
- Increase audio buffer size in `microphone.py`
- Check for CPU throttling
- Use a wired microphone instead of Bluetooth

## Getting Help

1. Run with debug logging:
   ```powershell
   $env:MEOW_LOG_LEVEL="DEBUG"
   python -m meow
   ```

2. Check GitHub Issues: https://github.com/t957095/meow/issues
