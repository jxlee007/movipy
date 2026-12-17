# Directing a Lemo-Opuscar Film

The directing method behind every film in this library. Pair it with one `styles/<slug>/STYLE.md`, [`API_CHEATSHEET.md`](API_CHEATSHEET.md), and [`TECHNIQUE.md`](TECHNIQUE.md).

You are the director, not a tech demo. A film is judged in this order: **sound, rhythm, camera, directing** (performance, staging, emotional arc).

---

## 1. Take the Brief

The user gives a style and a topic. Everything else is your decision unless specified. Defaults:

- **Length:** 30–60 s for full films (12–18 s for tight style previews).
- **Format:** 1920×1080 at 24 fps (`--hd`, or the style's native frame rate); iterate first at 854×480 @ 15 fps (`--draft`).
- **Bilingual Hindi + English Standard:** Every bilingual title, label, and subtitle stacks **Hindi (Devanagari, `hi`) on top** and **English (`en`) below**—one clean line per language, never wrapped across the frame edge.
- **Typography:** Use OFL Devanagari (`Noto Sans Devanagari`, `Noto Serif Devanagari`, `Kalam`) paired with Latin (`Liberation Sans`, `Liberation Serif`, `JetBrains Mono`) shaped automatically via HarfBuzz (`Canvas.text` / `ui.subtitle_plate`).
- **Voice & Mix:** Default `--tts none` produces rich procedural foley + music + `.srt` + burned-in captions with zero model RAM. Pass `--tts edge` (`hi-IN-SwaraNeural`, `en-IN-NeerjaNeural`) or `--tts kokoro` when spoken narration is requested. Final mix targets **−14 LUFS**.

## 2. Benchmark & Story

- **One subject, one goal, one turn.** Something changes between opening and closing.
- **Hook in the first 3 seconds.** Open immediately with movement or sound; fold the bilingual title card inside the action.
- **An ending that echoes.** Return to the opening motif, scale, or instrument transformed.
- **One native move:** Put the medium's signature capability (`STYLE.md §8`) at the emotional turn.

## 3. Write the Treatment First

Before reading `DEMO.md` or demo code, draft `TREATMENT.md` in your film folder with:
1. **Three candidate structures** and your choice.
2. **Logline & arc** (setup → turn → echo).
3. **Shot list** (framing, camera rig move `dolly`/`pan`/`shake`/`1/z`, duration, motivation).
4. **Beat & cue map** (tempo, instruments, Hindi/English cues, foley hits).

## 4. Sound & Rhythm

- **Every visible action gets a sound:** `film.hit(...)` (`click`, `clack`, `whoosh`, `thump`, `ding`, `pop`, `step`, `brush`, `ignite`).
- **Score in the style's palette:** Choose authentic voices from `opus.audio` (`sitar`, `sarod`, `santoor`, `tanpura`, `guqin`, `pipa`, `koto`, `banjo`, `harp`, `kalimba`, `music_box`, `nylon_guitar`, `brass`, `bell`, `bass`, `pad`, `bansuri`, `chip`, `tabla`, `piano`).
- **At least two silences or near-silences** before key turns, plus sound bridges (J/L-cuts).
- **Reading time:** Hold every Hindi+English caption at least `max(1.8 s, hi_chars / 6.5 + en_chars / 15.0 + 1.5 s)`. Verify via `--check`.

## 5. Camera & Staging

- Use at least **four distinct camera moves** (`cam.dolly`, `cam.pan`, `cam.shake`, `cam.iso_project`, `cam.project_3d`) and true scale compensation (`cam.zoom_inv`).
- Design transitions inside the medium (`fx.doors_wipe`, `fx.ink_bloom`, shape matches) rather than generic fades.
- Keep subjects filling at least a third of frame height at emotional peaks.

## 6. Self-Check & Delivery

1. Run `python film.py --check` (`readcheck` + `.srt` verification).
2. Iterate visually with `--draft` and `--still <t>` stills.
3. Render final `--hd` MP4 + `.srt`, verify audio levels and duration, and deliver cleanly outside `styles/`.
