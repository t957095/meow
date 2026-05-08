# Windows Setup Guide

## Prerequisites

- Windows 10 or 11
- Python 3.11, 3.12, or 3.13 (3.14 is NOT supported)
- Microphone
- ~5 GB free disk space (base install)
- ~25 GB free disk space (with VibeVoice models)

## Step-by-Step Installation

### 1. Clone the repository

```powershell
git clone https://github.com/t957095/meow.git
cd meow
```

### 2. Create virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If `python` points to 3.14, use an explicit version:

```powershell
python3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install base dependencies

```powershell
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### 4. (Optional) Install VibeVoice TTS support

If you want TTS readback using VibeVoice-Realtime-0.5B:

```powershell
pip install -e ".[vibevoice]"
```

### 5. (Optional) Download VibeVoice models

```powershell
.venv\Scripts\python -c "
from huggingface_hub import snapshot_download
snapshot_download('microsoft/VibeVoice-Realtime-0.5B', local_dir_use_symlinks=False, local_dir='$HOME/models/VibeVoice-Realtime-0.5B')
"
```

For the ASR model (experimental, very heavy):

```powershell
.venv\Scripts\python -c "
from huggingface_hub import snapshot_download
snapshot_download('microsoft/VibeVoice-ASR', local_dir_use_symlinks=False, local_dir='$HOME/models/VibeVoice-ASR')
"
```

### 6. Run the app

```powershell
# Default: faster-whisper ASR
python -m meow

# With mock ASR (no model download needed)
$env:MEOW_ASR_BACKEND="mock"
python -m meow

# With VibeVoice-ASR (experimental)
$env:MEOW_ASR_BACKEND="vibevoice_asr"
python -m meow
```

## Automated Setup Script

Use `scripts/setup_windows.ps1` for one-command setup:

```powershell
.\scripts\setup_windows.ps1
```

## Dev Mode

```powershell
.\scripts\run_dev.ps1
```

This activates the venv and sets `MEOW_LOG_LEVEL=DEBUG`.

## Common Issues

### `ModuleNotFoundError: No module named 'meow'`
Make sure you installed with `pip install -e ".[dev]"` (editable install).

### Qt platform plugin errors
If running over RDP or without a display:
```powershell
$env:QT_QPA_PLATFORM="offscreen"
```

### PySide6 import errors on headless systems
The app requires a display. For true headless testing, use the mock tests only.
