# Maintaining the library

For repository maintainers. If you are directing a film for a user, see `AGENTS.md` and `API_CHEATSHEET.md`.

## Structure of `styles/<slug>/`

Each of the 99 styles contains:
- `style.json`: Metadata source (`slug`, `num`, `en`, `hi`, `category_en`, `category_hi`, `family`, `palette`, `film`, `film_hi`, `line`, `line_hi`, `uses`, `dur`).
- `STYLE.md`: Pure visual, motion, camera, typographic (Hindi + English), and sound invariants.
- `DEMO.md`: Story, shots, palette, and `movipy` implementation notes.
- `demo/film.py`: Self-contained declarative Python script (`from movipy import ...`) runnable with `--check`, `--draft`, `--hd`, `--still <t>`, `--tts none|edge|kokoro`.

## Quality Gates

- **Syntax & Compilation:** `python -m compileall movipy styles` passes with zero errors.
- **Bilingual Readcheck:** Every demo passes `python styles/<slug>/demo/film.py --check` (Devanagari chars / 6.5 + English chars / 15 + 1.5 s, min 1.8 s hold) and produces `.srt` with Hindi on top, English below.
- **Shaping:** Devanagari is always shaped via HarfBuzz (`movipy.fonts`), never raw glyph drawing.
- **Low-RAM Pipe:** All renders stream raw frames from a single RGBA buffer directly to bundled FFmpeg via `imageio-ffmpeg` with `-14 LUFS` loudnorm audio muxing.
