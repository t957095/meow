#!/usr/bin/env bash
set -e

echo "Setting up Meow on Linux..."

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
if [[ ! "$PYTHON_VERSION" =~ ^3\.(11|12|13)$ ]]; then
    echo "Error: Python 3.11-3.13 required. Found: $PYTHON_VERSION"
    exit 1
fi

# Create venv
python3 -m venv .venv
source .venv/bin/activate

# System dependencies
if command -v apt-get &>/dev/null; then
    sudo apt-get update
    sudo apt-get install -y portaudio19-dev xdotool
fi

# Upgrade pip
pip install --upgrade pip

# Install
pip install -e ".[dev]"

echo "Setup complete! Run with: python -m meow"
