# Movipy · Pure-Python Filmmaking Library (Hindi + English)

A 100% Python-native library of **99 film styles** (`movipy/`), engineered for AI coding agents and low-RAM CPU laptops (4–8 GB RAM, no dedicated GPU, zero JavaScript/Node.js).

## Quick Start

```sh
uv venv .venv && uv pip install --python .venv/bin/python -e .
movipy list
movipy preview art-deco --mode draft
movipy serve
movipy verify-hindi
python styles/swiss-motion/demo/film.py --hd --out out/swiss.mp4
```
*(Or invoke directly via `python -m movipy ...`.)*

## Key Features

- **Zero JavaScript / Zero OS Headaches:** Uses pure Python wheels (`numpy`, `numba`, `pillow` + `HarfBuzz/raqm`, `skia-python`, `moderngl`, `scipy`, `soundfile`, `soxr`, `imageio-ffmpeg` with bundled FFmpeg).
- **Low-RAM Streaming Pipeline:** Draws into a single pre-allocated RGBA frame buffer (<150 MB peak RAM) and pipes raw pixels directly into FFmpeg with zero temporary PNG writes.
- **Draft & HD Workflows:** Every film script supports `--draft` (`854×480 @ 15fps`, `ultrafast`) and `--hd` (`1920×1080 @ 24fps`, hardware encoder auto-detection with `libx264 -preset veryfast` fallback).
- **Hindi (`hi`) + English (`en`) Native:** HarfBuzz-shaped Devanagari typography stacked above English, automated Devanagari reading-time verification (`movipy.checks.readcheck`), synchronized `.srt` generation, and optional `--tts none | edge | kokoro` (`hi-IN-SwaraNeural`, `en-IN-NeerjaNeural`).
- **Compact AI DSL:** Write complete films in 45–80 lines of Python (`from movipy import Film, Scene, cam, ui, fx`) using [`API_CHEATSHEET.md`](API_CHEATSHEET.md) (<1,200 tokens).

## Guides

- [`API_CHEATSHEET.md`](API_CHEATSHEET.md) — Compact `movipy` Python DSL reference
- [`AGENTS.md`](AGENTS.md) — Master instructions for AI coding agents (with IDE pointers for Claude, Gemini, Cursor, Windsurf, Copilot)
- [`DIRECTOR.md`](DIRECTOR.md) — Storytelling, sound, camera grammar, and Hindi/English pacing rules
- [`TECHNIQUE.md`](TECHNIQUE.md) — Engine architecture, shaders, 3D fallback, audio synthesis, and mastering
- [`styles/README.md`](styles/README.md) — Index of all 99 styles (English + Hindi)
