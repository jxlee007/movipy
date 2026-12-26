# Directing a Movipy Film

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

## 3. Upfront Gate & Two-Pass Rule (Mandatory for New Story Films)

Never invent story beats and rendering math in the same generation pass. Split authoring into **two physical passes**:

1. **Pass 1 — Narrative Lock (No Python Code Allowed):** Write a physical `shot_graph.json` (or `TREATMENT.json`) plus optional `TREATMENT.md` inside the film folder *before* reading `DEMO.md` or writing `film.py`. Every shot entry must declare:
   - `shot_id` (unique ID, e.g. `"01A"`, `"02B"`), `dur`, `shot_size` (`EWS`/`WS`/`MS`/`MCU`/`CU`/`ECU`), `camera_move`
   - `incoming_state`: What the protagonist or world holds/believes at frame 0.
   - `visual_turn` (`Therefore:` or `But:`): The exact visual delta inside the frame that breaks or advances the state.
   - `outgoing_state`: How the visual world is altered when the cut happens (inherited by Shot `N+1`).
   - `motifs`: Values for 2–3 recurring `StoryMotif` variables (e.g., `warmth_ratio`, `character_gap`, `shadow_cover`).
   - `audio_lead_sec`: Optional J-cut (`> 0`) or L-cut (`< 0`) audio bridge in seconds (equal-power cosine crossfade; clamped to `0.0` on Scene 0).
   - `hi` / `en`: Bilingual script lines (Hindi top, English below).
2. **Pass 2 — Deterministic Engine Mapping:** Map every `shot_id` from `shot_graph.json` into `Scene(...)` + `StoryMotif(...)` inside `film.py` using `API_CHEATSHEET.md`. Cross-check with:
   ```sh
   movipy contract --film films/<name>/film.py --shot-graph films/<name>/shot_graph.json --strict
   ```
   *(Legacy `styles/*/demo/film.py` tech demos keep optional `None` narrative fields for 100% backward compatibility; `--strict` fails loudly if causality is broken or a JSON `shot_id` is missing from `film.py`.)*

## 4. Sound & Rhythm

- **Every visible action gets a sound:** `film.hit(...)` (`click`, `clack`, `whoosh`, `thump`, `ding`, `pop`, `step`, `brush`, `ignite`).
- **Score in the style's palette:** Choose authentic voices from `movipy.audio` (`sitar`, `sarod`, `santoor`, `tanpura`, `guqin`, `pipa`, `koto`, `banjo`, `harp`, `kalimba`, `music_box`, `nylon_guitar`, `brass`, `bell`, `bass`, `pad`, `bansuri`, `chip`, `tabla`, `piano`, `marimba`, `electric`).
- **At least two silences or near-silences** before key turns, plus equal-power cosine J/L-cut bridges (`Scene(..., audio_lead_sec=...)`).
- **Reading time:** Hold every Hindi+English caption at least `max(1.8 s, hi_chars / 6.5 + en_chars / 15.0 + 1.5 s)`. Verify via `--check` (`--exact` runs at full `1920×1080` and `1/fps`).

## 5. Camera & Staging

- Use at least **four distinct camera moves** (`cam.dolly`, `cam.pan`, `cam.shake`, `cam.iso_project`, `cam.project_3d`) and true scale compensation (`cam.zoom_inv`).
- Design transitions inside the medium (`fx.doors_wipe`, `fx.ink_bloom`, shape matches) rather than generic fades.
- Keep subjects filling at least a third of frame height at emotional peaks.

## 6. Visual Proofing, Clean Plates & Delivery

1. Run `movipy contract --film film.py --shot-graph shot_graph.json --strict` to verify causality and `shot_id` parity.
2. Run `movipy storyboard film.py --out out/storyboard.png --slice-dir out/keyframes` — cells render **captions OFF** with metadata in a dedicated footer gutter so `slice_grid()` yields clean unannotated 16:9 keyframes. Audit the sheet silently to confirm beginning → turn → ending reads without sound.
3. Run `python film.py --check --exact` (`readcheck` + `.srt` verification; default `--subs burn`, use `--subs srt` or `--subs both` for clean plates and sidecars — `--passes` auto-forces `--subs srt`).
4. Iterate visually with `--draft` and `--still <t>`, then render final `--hd` MP4 + `.srt` outside `styles/` and inspect the QC report (`ffprobe`, duration, loudness, contrast, dead frames).
