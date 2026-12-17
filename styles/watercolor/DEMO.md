# Watercolor Brush — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *Follow the Rain* (113.6 s, 1920×1080, 60 fps) · `watercolor.mp4` · source in [`demo/`](demo/) · engine: movipy.Canvas stroke engine (`demo/film.py` `mk`/`drawS`, variable-width ribbon + dashed bristle tracks), procedural plant generators, per-plant sprite cache, headless Chrome frame capture.

The demo is a naturalist's field journal: one long sideways walk through the Australian landscape along a rainfall gradient, hand-written notes and a quiet rainfall gauge, then a pull-out to a painted map that moves through deep time.

## Story & structure

A film that looks like a hand-painted field journal being painted in front of you. Everything sits on one sheet of warm, fibrous paper (`#f1e9da`). Every object — a spinifex hummock, a gum tree, a kangaroo, a cloud, the horizon, a coastline — is made of **individual brush strokes**: a variable-width ribbon laid down at partial opacity, plus 3–9 thin **bristle tracks** that break into dashes (dry-brush *flying white*). Strokes overlap and darken where they cross, like real transparent pigment. Nothing has a vector outline; the darker edge stroke on a trunk (`edgeOf`) is the only "line".

Things **paint themselves in** as they enter the frame: stroke by stroke, trunk before branches before leaves. Once finished, a plant is cached as a sprite and only sways. The landscape is a single long painted world that the camera walks across, in four parallax layers of washes and plants, while an **annotation layer** (handwritten Caveat labels with pen leader lines, a rainfall gauge in mono type, a biome title in Cormorant Garamond) explains what we are seeing. The film ends by washing the landscape away with paper-coloured mist and drawing the whole continent as a painted map.

Tone: calm, curious, precise. It is a documentary, not a fairy tale: numbers are real, labels are Latin names, the palette follows the data.

How the demo used the medium:

| Native power | Story use |
|---|---|
| **A walk along one gradient** | Map one measurable quantity to horizontal distance and walk it: rainfall (demo), altitude up a mountain, depth down a reef wall, distance from a city centre, latitude from equator to pole, time along a river. The camera move *is* the argument. |
| **Painting-in as reveal** | Each new zone is literally painted in as it arrives — the audience watches a new kind of life appear stroke by stroke. Use `burst` to make a whole zone erupt at once for the climax zone (the rainforest). |
| **Zone palettes** | Colour carries the data: red-ochre desert → sage mulga → straw woodland → blue-grey wet forest → deep green rainforest. The sky, ground, hills and far trees all blend by zone. |
| **Specimen + note** | One hero specimen per zone, labelled by hand with a leader line (`spinifex · Triodia`, `mountain ash · Eucalyptus regnans`). A small animal per zone gives life and scale (kangaroos, budgies, koala, cassowary, a tiny human for scale). |
| **One event per zone** | Each zone gets one small demonstrative event: rain running down mulga branches to the roots, a fire front and epicormic regrowth, a tilt-up measuring a 100 m tree, a layer diagram of the rainforest. |
| **Pull-out to the map** | After the walk, wash the landscape away and paint the map; draw "our walk" on it. The map can then move in **time** (50 Ma → today), which turns a spatial walk into a historical one. |

**Story shape (as in the demo):** cold paper → horizon brushed in → vermilion sun "stamped" like a seal → title → landscape revealed with a brush-edge wipe → 5 zones (≈ 10–18 s each) with a rising gauge → mist washes everything back to paper → coastline painted → map filled → "our walk" arrow → rewind to 50 million years ago (all green) → drift and dry back to today (dry heart, green edge) → end title over the faded map + credits.

Adapting a topic: pick the gradient; list 4–6 zones with a real value at each boundary; give each zone a palette, a hero specimen, a small animal and one event; end on a map or diagram that re-frames the walk (in space, then in time).

## Shots

| Beat | Camera |
|---|---|
| Title (0–10.9 s) | Static on blank paper; horizon brushed across, sun stamped (1.6 s), title wiped in. |
| Walk (10.3–73 s) | One continuous sideways dolly: `camXf = monotone([[0,700],[10.3,700],[16,1400],…,[66,9300],[73,9800]])` in world px; speeds up between zones and slows on events (fire, ash tree). Four parallax layers + clouds at 0.2. |
| Tall tree | A vertical tilt `camYf`: up 980 px over 54.2–57.8 s along the mountain ash with a dimension line drawing "≈ 100 m", then back down 58.4–60.9 s. |
| Mist | 70.3–73.6 s: two wavy paper layers rise from the bottom and erase the world (no cut). |
| Map | Static, centred continent (equirectangular, cos 26° correction, 24 px/°), slight 90 px vertical settle when rewinding in time. |
| End | The map fades to 30 % and the title block returns over it. |

No cuts anywhere: the whole film is one painted sheet.

- **Painting in**: `plantP` — a plant's progress is `(REV(t) − screenX) / (span × max(.55, parallax))`. `REV` sweeps from −300 to 1650 px during the reveal (10.2–13.4 s); afterwards everything entering from the right is painted over ~380 px of travel. `drawList` draws N strokes in order, each taking `clamp(4/N.12.5)` of the progress, so trunks come first and leaf clumps last.
- **Sway**: a horizontal skew `sway × (sin(1.15t+φ) + .4 sin(2.7t+2φ))`, 0.006 for trees, 0.01–0.03 for grass and ferns.
- **Brush-edge wipes**: the whole landscape is revealed by a vertical wavy clip (`drawStripAt(..., reveal)`), the horizon by a left-to-right `drawS` progress, the coastline segment by segment, labels by a rectangle clip that opens left-to-right (`hand`), leader lines by growing point count (`leader`).
- **Music-locked animation**: kangaroo hops are phased to the score's beat grid (`BEAT0 = 11.865`, `BEAT = .5805` s, one hop per 2 beats) so every landing hits a beat.
- **Events**: raindrops fall onto mulga tips and slide down the stems (14 drops, 0.36 s apart) while a wet patch and a dashed tap root spread; fire front sweeps 5650→6900 world px in 3 s, trees cross-fade to a `#2a2320` burnt sprite, an ash band darkens the ground, then green epicormic shoots `drawList` back in; the rainforest `burst` paints every visible rainforest plant within 0.9 s.
- **Map**: the rainfall field is recomputed per frame from station values with a time multiplier (`mapTau`), so 50 Ma → today is a continuous "drying" with a radial fill reveal; fires flicker in the 500–900 mm band while it dries.
- Ease functions: `ss`, `eio`, `eo`, `ei` in `demo/film.py`; everything is a pure function of `t`.

## Score structure

- **Voice**: Kokoro (`kokoro-onnx`, model `movipy/tts/kokoro-v1.0.onnx`), voice **`af_heart`**, **speed 0.93**, `lang en-us` — warm, unhurried documentary read. Trim to 1 % of peak with 10 ms head / 100 ms tail. Numbers are spelled out in the TTS text ("two hundred and fifty millimetres") and written as digits in the subtitles. 13 lines, one per beat of the story, 1.7–7.4 s each.
- **Check**: `asr.py` transcribes every line with faster-whisper `base.en`; all 13 read back correctly (only spelling variants: "millimeters", "Red Center", "1%").
- **Music**: Scott Buckley — *Wildflowers* (CC BY 4.0). The 322 s track is cut to 117.8 s with **one beat-aligned jump**: `analyze.py` (librosa beat track, 103.4 BPM, 502 beats; chroma + MFCC beat-synchronous self-similarity) → `jump.py` ranks jump pairs whose result lands at 100–128 s → chosen pair beat 85 (61.23 s) → beat 437 (265.61 s), chroma similarity 0.915, 4-beat phase aligned, 0.18 s equal-power crossfade starting 60 ms before the beat (`edit.py`). The picture's beat constants come from the same `wf_beats.json`.
- **SFX**: all synthesised in `demo/film.py` (numpy/scipy): paper brush rustle (band-passed noise, 9 Hz tremolo, panned sweep), a thump for the sun stamp, desert wind, 46 budgie chirps, 14 raindrop plinks timed to the mulga drops, fire roar + crackle, rising rain, two eastern whipbird calls, a mist swell and a quiet map-fire crackle. Short convolution reverb from a filtered noise IR.
- **Mix** (`demo/film.py`): voice → 48 kHz, 90 Hz high-pass, RMS compressor (−24 dB, 3:1). **Kokoro's peak-to-RMS is ~17 dB**, so a **5 ms look-ahead peak limiter** (ceiling = speech RMS + 11 dB) runs *before* the level match; then voice RMS = music RMS + 8 dB during speech; music ducks ×0.62 (≈ −4 dB) under voice with a 0.3 s smoothed envelope; mix normalised to 0.89 peak. Final loudness in `movipy.film`: single-pass `loudnorm=I=-14:TP=-1` → −14.2 LUFS, −1.0 dBFS peak.

## Palette & props

**Paper**: `demo/paper.jpg`, generated by `paper.py` — base `#f1e9da`, three octaves of smooth noise (±3.5 %), 2,600 short curved fibres (±3.5 % light/dark), fine grain, 5 % vignette. It is drawn first every frame and is also the mist that erases the landscape (`drawMist` clips `PAPER_IMG` with a wavy rising edge).

**Ink**: `INK #2b2520` (lines, text, trunk edges), `INK2 #3d3129` (branches, stems). Accent: vermilion sun `#cf4f2c` with 7 horizontal `#b8401f` dry-brush bars (it reads as a seal); rain blue `#3f7fa8` (drops, gauge fill).

**Zone palettes** (`demo/film.py` `ZCOL`, blended by camera position with `mixZone`/`zoneGrad`):

| Zone | sky | far hills | mid ground | main ground |
|---|---|---|---|---|
| desert | `#f0d6b8` | `#dcae8e` | `#dba47e` | `#dda27a` |
| mulga | `#efdcc6` | `#c89b8c` | `#d0ae80` | `#dbb584` |
| wood | `#ece2cd` | `#bdb99c` | `#cbc28f` | `#dccb92` |
| wet | `#dfe3dc` | `#9fb1b8` | `#98aa8a` | `#a7b48e` |
| rain | `#dbe3d8` | `#9ab19f` | `#6f8d6d` | `#6e8b69` |

Plant colour sets live in `demo/film.py` `COL` (straw, mulga, salt, gum, gold, ash, fern, rain, rainLite, palm, wattle). Map rainfall ramp (`demo/film.py` `MSTOP`): 150 mm `#cf7c4f` → 300 `#cda35f` → 650 `#b3b07a` → 1150 `#7f9a6c` → 2000 `#46705a` → 4000 `#2f5a45`, quantised into 5 bands on the map.

**Stroke material** (`demo/film.py`): a ribbon whose width follows a profile (`brush`, `leaf`, `even`, `tip`, `trunk`) with ±22 % value-noise roughness, filled at `a × rib` (≈ 0.57 when bristles are present, so the body is a thin wash) plus `nb` bristle tracks at 30–85 % opacity, each with a random dash pattern (long runs of 18–90 px, gaps up to w/2) and a random early end — that is the flying white. Washes (`washPoly`) are 3 passes of the same polygon with jittered vertices at `a/3 × 1.6`, so edges darken where passes disagree, like a pooled watercolour edge.

**Layers** (`LAY`): far (parallax 0.25, ground y 640, scale 0.38, alpha 0.5) · mid (0.55, 690, 0.62, 0.78) · main (1.0, 745, 1.0, 1.0) · fg (1.55, 1115, 1.75, 0.95). Distance = smaller, lighter, less saturated; two mist bands (`mistBand`) sit between the layers in the wet zones.

**Type**: Cormorant Garamond (biome titles 500 52 px, subtitles italic 500 36 px, title italic 124 px, map year 150 px / "today" italic 104 px), Caveat 500/600 (hand notes, 26–42 px, drawn twice over a paper-coloured 12 px shadow halo), IBM Plex Mono 400 (labels such as `ANNUAL RAINFALL`, `01 / 05`, 3 px letter-spacing), Noto Sans Devanagari 400 (Hindi subtitles line). Self-hosted in `demo/fonts/` via `demo/film.py`; Noto Sans Devanagari is **subset to the CJK characters that appear in `demo/film.py` + `demo/film.py`**.

## Titles, subtitles & end card

- **Burned-in, bilingual**, centred at the bottom: English italic Cormorant Garamond 36 px (auto-wrapped to 2 balanced lines at 1400 px, baseline 1000 or 962/1000) + Hindi Noto Sans Devanagari 24 px at 1042, `INK` at 78 %, both over an 18 px paper-coloured shadow halo, drawn twice for density. Visible from `start − .15` to `start + dur + .45` with 0.25/0.35 s fades. The same table (`VO` in `demo/film.py`) drives the mix and `watercolor.srt`.
- **Biome card** (top-left): a short painted colour swatch, `01 / 05` mono, name in Cormorant 52 px, italic subtitle. **Gauge** (top-right): `ANNUAL RAINFALL`, value in Cormorant 54 px (`< 250 mm`, `≈ 1,600 mm`), a log-scale bar 100–4,000 mm with a blue drop marker.
- **Title**: "Follow the Rain" italic Cormorant 124 px wiped in, then the spaced caps subtitle and the Hindi line.
- **End card**: title block over the faded map + credits in IBM Plex Mono 15 px (music with licence, voice, coastline source, "rainfall bands are schematic"), centred at y 1010, fading in with the credits (105–106.2 s), kept clear of the map (Tasmania sits at y ≈ 845–915).

## Pitfalls

- **Strip canvases too short flatten the hills**: the far/mid washes are pre-painted into long offscreen strips. If a strip's `yTop` is too low, the tall ridges and the rainforest canopy wall get cut into flat tops, and the 980 px tilt-up exposes the cut. The far strip spans y 150–1500 and starts at world x −6000; the mid strip spans 200–1500.
- **Semi-transparent strip bottoms show a hard edge**: a wash that stops at the bottom of its canvas leaves a visible horizontal seam when a translucent layer is drawn over it. Extend every strip below the frame (to 1500 px) and fade the main ground to paper with a vertical gradient instead of stopping it.
- **Determinism**: use deterministic seeded PRNG (`mulberry(seed)`, `hash1(n)`) in `render_frame(c, t)` rather than mutating global RNG state.
- **Performance**: cache heavy strokes/layers when static across frames so frame streaming stays fast.
- **Kokoro voice is very peaky** (~17 dB peak-to-RMS): limit first, then match (`movipy.audio.sfx.limit` + `duck_speech_band`).
- **Beat-locked animation**: keep the score's beat grid aligned to the film timeline in `demo/film.py`.
- **Devanagari shaping**: render all Hindi + English text via `Canvas.text(...)` (`movipy.fonts` with HarfBuzz RAQM) and verify via `python demo/film.py --check`.

## Build notes

- Declarative pure-Python script: `styles/watercolor/demo/film.py` (`from movipy import Film, cam, ui, fx`).
- Validate reading time and `.srt` cues: `python styles/watercolor/demo/film.py --check`
- Preview draft (`854×480 @ 15fps`): `movipy preview watercolor --mode draft`
- Render HD (`1920×1080 @ 24fps`): `python styles/watercolor/demo/film.py --hd --out out/watercolor.mp4`
