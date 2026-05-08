#!/usr/bin/env pwsh
# Setup script for Windows
$ErrorActionPreference = "Stop"
Write-Host "Setting up Meow on Windows..." -ForegroundColor Green

# Check Python version
$pyVersion = python --version 2>&1
if ($pyVersion -notmatch "3\.(11|12|13)") {
    Write-Error "Python 3.11-3.13 required. Found: $pyVersion"
    exit 1
}

# Create venv
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
\.venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install
pip install -e ".[dev]"

Write-Host "Setup complete! Run with: python -m meow" -ForegroundColor Green
