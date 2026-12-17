---
name: lemo-opuscar
description: Direct and produce a short film made entirely in pure Python using the opus/ engine across 99 visual styles (Hindi + English bilingual standard). Use when the user asks for a video, film, short, promo, explainer, or animation in a named style, or wants to design a custom style. Not for plain trimming or converting existing videos.
---

# Lemo-Opuscar (Pure-Python `opus/` Edition)

The styles, guides, and unified Python engine live in the Lemo-Opuscar library (`opus/`, `styles/`).

1. **Read the fast cheatsheet first:** Open `API_CHEATSHEET.md` (<1,200 tokens) and `AGENTS.md`.
2. **Environment:** Pure Python 3.11+ with `uv pip install -e .` (zero Node.js, zero OS FFmpeg install required—`imageio-ffmpeg` bundles static FFmpeg). Optional `[voice]` extra adds `edge-tts` and `kokoro-onnx`.
3. **Explore styles:** Run `python -m opus list`, `python -m opus info <slug>`, or `python -m opus preview <slug> --mode draft`.
4. **Produce a film:** Write a compact declarative 45–90 line Python script (`from opus import Film, Scene, cam, ui, fx`) in `films/<name>/film.py`, validate with `--check` and `--draft`, then render final `--hd` (`1920x1080 @ 24fps`).
5. **Bilingual Standard:** Subtitles and typography follow Hindi (Devanagari, top) + English (bottom), shaped cleanly with HarfBuzz (`opus.fonts`) and checked by `opus.checks.readcheck`.
