# Project Goal: Meow Dictation App

## What is Meow?

Meow is a lightweight, cross-platform real-time dictation application that types what you speak into any focused text field. It features a tiny floating bubble UI that stays accessible without getting in the way.

## Core Purpose

- **Hands-free text input** — Speak naturally and watch your words appear in any application
- **Privacy-first** — All processing happens locally; your voice never leaves your machine
- **Cross-platform** — Works on Windows 10/11 and Linux (X11)
- **Pluggable backends** — Swap ASR/TTS engines without changing the app

## Key Design Principles

1. **Local-only by default** — No cloud APIs, no telemetry, no audio storage
2. **CPU-friendly** — Runs on consumer hardware without requiring a GPU
3. **Minimal UI** — Frameless draggable bubble + system tray icon
4. **Modular architecture** — ASR, Audio, UI, Input, and TTS are separate modules

## Target Users

- Writers who want to draft by voice
- Developers who want to avoid typing fatigue
- Accessibility users who need speech-to-text input
- Anyone who wants private, local dictation

## Non-Goals

- Cloud-based transcription (use Whisper API or similar instead)
- Mobile support (desktop only)
- Video conferencing features (use dedicated apps)
- General-purpose voice assistant (Siri/Alexa replacement)
