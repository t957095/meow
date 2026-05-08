# Linux Setup Guide

## Prerequisites

- Linux with X11 (Wayland is not fully supported for text injection)
- Python 3.11, 3.12, or 3.13
- Microphone
- `portaudio19-dev` and `xdotool` system packages

## Step-by-Step Installation

### 1. System dependencies (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install -y portaudio19-dev xdotool ffmpeg
```

For Fedora/RHEL:
```bash
sudo dnf install portaudio-devel xdotool ffmpeg
```

### 2. Clone and create venv

```bash
git clone https://github.com/t957095/meow.git
cd meow
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install --upgrade pip
pip install -e ".[dev]"
```

### 4. (Optional) VibeVoice TTS support

```bash
pip install -e ".[vibevoice]"
```

### 5. Download models (optional)

```bash
.venv/bin/python -c "
from huggingface_hub import snapshot_download
snapshot_download('microsoft/VibeVoice-Realtime-0.5B', local_dir='$HOME/models/VibeVoice-Realtime-0.5B', local_dir_use_symlinks=False)
"
```

### 6. Run

```bash
python -m meow
```

## Wayland Limitations

Linux Wayland prevents cross-application input injection by design. There is no equivalent to X11's `SendEvent`.

Workarounds (all limited):
- `ydotool` — uses uinput, ASCII only, requires root
- `wtype` — limited compositor support
- `dotool` — similar to ydotool

Recommendation: Use X11 for now. See `src/meow/input/linux_wayland_notes.md`.

## Automated Script

```bash
chmod +x scripts/setup_linux.sh
./scripts/setup_linux.sh
```
