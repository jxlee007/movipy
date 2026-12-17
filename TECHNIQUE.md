# Technique: Pure-Python Filmmaking Pipeline (`movipy/`)

Every film is generated deterministically from Python code using `movipy/`—zero JavaScript, zero Node.js, zero headless browsers, and <150 MB peak RAM even on low-end Intel Core i3 laptops (4–8 GB RAM, CPU-only).

Pair this guide with [`API_CHEATSHEET.md`](API_CHEATSHEET.md), [`DIRECTOR.md`](DIRECTOR.md), and one `styles/<slug>/STYLE.md`.

```
Declarative Python Script (45–80 lines, single timeline)
   ├─► picture:   Canvas + HarfBuzz RAQM + Numba SIMD shaders (single reusable RGBA buffer)
   ├─► 3D/iso:    Headless ModernGL 3.3 with automatic CPU isometric/perspective fallback
   ├─► voice:     --tts none (default, 0 RAM) | --tts edge (Hindi/EN cloud) | --tts kokoro
   ├─► music:     Procedural synthesis + Karplus-Strong waveguide (sitar, guqin, piano, brass...)
   ├─► foley:     Sample-accurate procedural SFX (click, whoosh, thump, ding, brush...)
   └─► subtitles: Synced bilingual .srt + burned-in Hindi (top) / English (bottom) plate
          │
          ▼ raw RGBA stdin pipe (zero PNG disk writes)
   imageio-ffmpeg (HW QSV/NVENC/VideoToolbox/VAAPI or libx264) + two-pass -14 LUFS loudnorm ──► film.mp4 + film.srt
```

## 1. Requirements & One-Command Install

Only **Python 3.11+** is required. Binary wheels install cleanly via `uv` or `pip` on Windows, Linux, and macOS, bundling static `ffmpeg` automatically via `imageio-ffmpeg`:

```sh
uv venv .venv && uv pip install --python .venv/bin/python -e .
# Optional voice synthesis tier (only when --tts edge or --tts kokoro is needed):
uv pip install --python .venv/bin/python -e ".[voice]"
```

## 2. Draft vs HD Modes & Low-RAM Architecture

Every `movipy` film script exposes `--draft` and `--hd` automatically via `film.cli()`:

| Mode | Resolution & FPS | Encoder Strategy | Peak RAM |
|---|---|---|---|
| `--draft` | 854×480 @ 15 fps | HW encoder or `libx264 -preset ultrafast` | <80 MB |
| `--hd` (default) | 1920×1080 @ 24 fps | HW encoder (`h264_qsv`, `nvenc`, `videotoolbox`, `vaapi`) or `libx264 -preset veryfast` | <150 MB |
| `--still <t>` | Single PNG at `t` s | Direct buffer snapshot | <80 MB |
| `--check` | No video encode | Validates Hindi+English reading times & `.srt` | <40 MB |

Rules that keep renders fast and deterministic:
- **Single Reusable Buffer:** `Canvas` allocates one `H × W × 4` RGBA array and streams raw frames directly into FFmpeg's stdin pipe. Never write per-frame PNGs to disk.
- **Deterministic in `t`:** Use `mulberry(seed)` and `hash1(n)`—never `random.random()` or `time.time()`.
- **HarfBuzz Devanagari Shaping:** Always use `Canvas.text(...)` or `ui.subtitle_plate(...)`, which shape Devanagari matras and conjuncts through HarfBuzz (`Pillow RAQM`) and system OFL Noto Devanagari fonts. Never call raw unshaped glyph drawing.

## 3. Hindi + English Subtitles & Voice (`--tts`)

- **Default (`--tts none`):** Renders full procedural music score, synchronized foley, burned-in bilingual plates (**Hindi on top, English below**), and `.srt` cues without loading any neural TTS models into RAM.
- **Cloud Neural Voice (`--tts edge`):** Lazy-invokes Microsoft `edge-tts` (`hi-IN-SwaraNeural` / `hi-IN-MadhurNeural` for Devanagari, `en-IN-NeerjaNeural` for English) with 0 local model RAM.
- **Local Neural Voice (`--tts kokoro`):** Lazy-loads `kokoro-onnx` only when explicitly passed.
- Whenever a voice track is active, `movipy.audio.sfx.duck_speech_band` automatically ducks music and foley by **−10 dB** across 300 Hz–4 kHz and masters the final mix to **−14 LUFS**.

## 4. Reading-Time & Quality Checks

`movipy.checks.readcheck` inspects every tracked text box across sampled frames using Devanagari reading density:

$$\text{need} = \max\left(1.8,\ \frac{\text{Hindi chars}}{6.5} + \frac{\text{English chars}}{15.0} + 1.5\right)\ \text{seconds}$$

Run `python path/to/film.py --check` or `movipy render-demos --mode draft --check` to verify every caption stays readable and inside frame bounds before encoding HD.
