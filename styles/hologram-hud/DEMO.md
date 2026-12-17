# Sci-fi Hologram HUD — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *Volt · Spec Scan* (39 s: a 34 s scene plus a 5 s end card) · `hologram-hud.mp4` · source in [`demo/`](demo/)

## Story & structure

The spec walkthrough of a fictional city e-bike, the first use case of STYLE.md §11: a hardware product is scanned into a glowing wireframe, three parts are locked one at a time (battery, motor, brakes), and at the end the wireframe lights up into a solid hologram and settles into a spec sheet you could use as a poster.

Shot structure: scan-in → title → 3 × (lock → camera move → local explode → leader → value) → regroup → solid-hologram turn → spec-sheet lockup → end card. Part 1 gets 3 bars, the others 2 bars each. Each value stays on the big card ≥ 2.5 s, then docks in the left rail until the end, so every spec is on screen for 10–25 s.

**Signature shot**: part 1 as one move. Lock, push, the cover slides, the cells glow, the leader pulls out, and "80 km" rolls amber.

## Shots

| Beat | Camera | Why |
|---|---|---|
| Hook (0–2.6 s) | 3/4 front, pitch 14°, slow **orbit** yaw 57° → 24° while it **cranes down** | From above, the scan plane reads as an ellipse rising. Then it drops to near eye level and leaves room for the title on the left. Frame 1 already shows the plane at wheel height |
| Part 1 (slow) | **Push-in** 2.85 → 1.6 (1.5 s ease-out), then drift | The first spec gets the most time |
| Part 2 | **Whip** (following the box) + **orbit** around the hub axis, yaw −11° → 46° | An axial explode only reads when you orbit around the axis |
| Part 3 (fast) | **Pull back** to full + **loupe** (×4.3, its own counter-orbit) | Brakes are small: both scales on screen at once |
| Regroup | **Pull back + crane down** to pitch 0 | A low angle makes the object stand up before the light-up |
| High point | **Turntable 360°** + **crane up** 0 → 13° + slight push | The only moment the viewer sees every side |
| Lockup | Nearly static, a slow **dolly** 3.5 → 3.4 | The viewer reads |
| End | **Scan-erase** top-down, then the end card | Mirrors the hook |

Why this route, for this product: the hook's orbit craning down made the rising scan plane read as an ellipse; the regroup pulled back and craned down to eye level so the bike stood up before the light-up; the turntable was the only moment every side showed; the ending scan-erased top-down to mirror the hook. Each is one choice from STYLE.md §6, not the style's default opening or ending. The title rolled in after the scan and returned in the same place in the final lockup; the three-frame glitch was spent at ignition.

Framing numbers: fov 0.6. Big cards at x ≥ 1240, the rail at x 110–470, subtitles fixed at the bottom centre (baseline y 962), the loupe above y 580. In the wide loupe shot the target sits at x 0.49 → 0.475 of the frame.

Motion numbers: the target box starts at 1.9× the rest-pose bounding box, at 30 % alpha, snaps in 0.22 s; tag `TGT 0N · LOCK`. Explodes: the battery cover slides *along the down tube* while the cells stay and turn hot; the motor splits axially (cap / rotor / stator / cap) while rotor and stator counter-rotate; the brake caliper halves part on either side of the rotor, pistons separating *less* than the body so they appear to extend. Open over 1 beat (part 1: 2 beats), close over 0.5 s. Rolling value: 0.5 s (part 1: 1 s). Chip dock: card fades 0.35 s, chip slides x 140 → 110; rail step `min(112, 410 / (n − 1))` px, so 5 chips fit. Whip: 0.5 s cubic in-out, starting 0.45 s before the next lock; 5 sub-frames over 1/48 s.

## Score structure

- Score arc: sparse on the first spec, a layer added per part, deceleration before the high point, one beat of true silence, the drop at ignition (the loudest moment), half-time under the lockup.
- 120 BPM (1 bar = 2 s); `tools/cuecheck.py` checks every key event against `music/score.json` (all on the 1/16 grid, 0 ms offset).
- Original numpy synthesis, D minor with Dorian colour; chords Dm9 → B♭maj7 → Fmaj9 → G6. A D1 square pulse on quarters.
- No drums on part 1, + hats on part 2, + claps and the arpeggio up an octave on part 3. Regroup decelerates (16ths → 8ths → one quarter gliding down). One beat of true silence. Drop at ignition (808-style sine glide + 7-voice wide saw chord). Half-time under the lockup. The arpeggio is removed note by note under the end card.
- Silences: the half beat before the first lock (only the room hum remains; the lock hit is the first sound after it) and one full beat of true zero before ignition.
- Detect blips D–F–A; amber confirm = D6 + A6 + E7. J/L-cuts: the motor whine starts 0.4 s before the whip lands on the motor, the hydraulic hiss 0.4 s before the brake lock; hum and chord tail carry over the scan-erase into the end card.
- Voice: Kokoro `af_heart`, speed 1.0 (not `af_nicole`: too breathy and slow, 7.0 s against 4.4 s for the same line). Music ducks −16.5 dB and foley −15 dB under the voice, with a 0.5 s max-filter hold; only the first 0.2 s of lock / confirm hits escape.

## Palette & props

- Stage `hsl(hue+12, 70%, 2.4%)` with a radial lift `hsl(hue+6, 65%, 7%)`; 48 px dot grid (parallax 0.2); vignette 0.5.
- Pad rings at r = 0.7 / 1.05 (bright) / 1.12 (dashed) / 1.45 / 2.1, 120 ticks (every 10th long), 24 radial rays, rotating 0.12 rad/s.
- Wireframe: `lighter` strokes 1.3 px in 7 alpha levels; glow ¼-res blur 3 px ×0.85 and ⅛-res blur 4 px ×0.7; colour `hsla(hue, 100%, 50–80%, a)`; hot edges `hsla(hue, 70%, 92%)`, the 7 cm under the scan front.
- Solid: Fresnel `0.3 + 0.7·(1 − facing)^1.6` (facing = projected area / edge product), interlace 2 px full / 2 px at 38 % scrolling 1 px per frame; line width ×1.5 at ignition easing to ×1.12; light wave ±7 cm at ignition and on the chord change. Beam gradient 10 % → 0, 26 rays, 70 dust motes.
- Colour: `hue` 188 (cyan), `accent` 38 (amber); the alternate content uses 204 / 18 (blue / orange).
- Type: Rajdhani 300 for big numbers and the product name (26 px tracking), 500/600 labels (2–3 px tracking); Share Tech Mono 20–22 px. Plates `rgba(1,8,12.72)`, border 28 %, 10 px corner ticks (`plate()` in demo/film.py).
- HUD: 46 px corner brackets 44 px from the edge; rulers tick every 24 px (every 5th long). Top-left: product // SPEC SCAN. Status: SCANNING 042% → SCAN COMPLETE · 3 SYSTEMS → TARGET 2/3 · MOTOR → HOLO SOLID · 360° → SPEC SHEET · READY.
- Subtitles: plate `rgba(1,8,12.62)`, two diagonal cyan brackets, four voiceprint bars, Rajdhani Medium 38 px, wrap 1180 px; in 0.1 s before the voice, out 0.12 s before the next line.
- The e-bike model: tube frame, wheels with tyre (3 rings + cross ribs), rim, spokes and hub; battery in the down tube; hub motor; disc brake with caliper. The caliper needs an arc-shaped body hugging the rotor edge, round piston faces, pads following the rotor curve and vent holes on the rotor.

## End card

After the lockup: film title, SCI-FI HOLOGRAM HUD, Movipy,and credits, each line rolling in.

## Build notes

- Declarative pure-Python script: `styles/hologram-hud/demo/film.py` (`from movipy import Film, cam, ui, fx`).
- Validate reading time and `.srt` cues: `python styles/hologram-hud/demo/film.py --check`
- Preview draft (`854×480 @ 15fps`): `movipy preview hologram-hud --mode draft`
- Render HD (`1920×1080 @ 24fps`): `python styles/hologram-hud/demo/film.py --hd --out out/hologram-hud.mp4`

## content.json fields

Every word, number, colour and the model come from `demo/content.json`; the code holds no copy text. Swapping it re-flows the timeline, music, cues and rail spacing, which makes it a good **technical check** of the engine. It is not how a user's film is made: a user's film gets its own treatment, order, camera path and timeline (STYLE.md §11).

| Field | Type | Allowed | If out of range |
|---|---|---|---|
| `product` | string | 1–10 chars | Longer names still roll, but 176 px type will overflow the 410 px column: keep it short or lower the size in `titleBlock` |
| `model_code`, `category` | string | ≤ 30 chars together | Shown in mono 22 px on one line |
| `tagline` | string | ≤ 60 chars | Auto-wraps at 420 px and shrinks to 20 px |
| `model` | path | a model JSON (below) | Any size: it is normalised. Parts named in `callouts[].part` must exist |
| `hue`, `accent` | 0–360 | any | The whole film re-themes |
| `voice` | `{id, speed}` | a Kokoro voice | Check with whisper |
| `intro_vo`, `outro_vo`, `callouts[].vo` | string | intro ≤ 5 s spoken; part 1 ≤ 4.8 s; other parts ≤ 3.5 s | Subtitles are clamped to the next line; longer lines overlap the next lock |
| `*_vo_asr` / `callouts[].vo_asr` | string | optional | What whisper should hear (digits etc.) |
| `callouts[]` | array | **2–5** items: `part`, `label` (≤ 24 chars), `value` (≤ 6 chars), `unit` (≤ 4), `detail` (≤ 40, optional), `vo` | Part 1 gets 3 bars, the others 2 bars each. More than 5 won't fit the rail |
| `footer.weight`, `footer.price` | `{label, value, unit}` | value ≤ 7 chars | Auto-fits down to 40 px |
| `footer.cta` | string | ≤ 34 chars | Auto-fits down to 14 px |
| `film_title`, `credits[]` | strings | | End card |

Parts in the model can set `tagDir: -1` so the lockup hotspot chip sits to the left of its ring.

The check, from the repo root (voice, whisper check, score, cue check, mix, subtitles, render and mux for the other content):
```
CONTENT=content_alt.json NAME=kite sh styles/hologram-hud/demo/film.py
```
Outputs go to `demo/out/kite/` (`kite.mp4`, `kite.srt`, `poster.jpg`). The swap test (a four-part folding drone in blue / orange) runs 43 s, 4 parts, −14.0 LUFS, 0 cue mismatches; stills `demo/stills/alt_title.jpg`, `alt_signature.jpg`, `alt_lockup.jpg`. Preview content without building: `python demo/film.py demo/film.py --draft|--hd|--still styles/hologram-hud/demo 12 --q content=<file>.json`.

Minimal content example (two parts):
```json
{ "product": "ORBIT", "model_code": "S1", "category": "Smart speaker", "tagline": "Room-filling sound.",
 "model": "models/orbit.json", "hue": 170, "accent": 40,
 "voice": { "id": "af_heart", "speed": 1.0 }, "intro_vo": "This is Orbit.",
 "callouts": [
 { "part": "driver", "label": "Woofer", "value": "4", "unit": "in", "vo": "A four inch woofer." },
 { "part": "mics", "label": "Far-field mics", "value": "6", "unit": "", "vo": "Six microphones hear you across the room." } ],
 "footer": { "weight": { "label": "Weight", "value": "1.2", "unit": "kg" }, "price": { "label": "From", "value": "199", "unit": "USD" }, "cta": "Available now" },
 "outro_vo": "Orbit. Available now.", "film_title": "Orbit · Spec Scan", "credits": ["…"] }
```

## Build notes

- Declarative pure-Python script: `styles/hologram-hud/demo/film.py` (`from movipy import Film, cam, ui, fx`).
- Validate reading time and `.srt` cues: `python styles/hologram-hud/demo/film.py --check`
- Preview draft (`854×480 @ 15fps`): `movipy preview hologram-hud --mode draft`
- Render HD (`1920×1080 @ 24fps`): `python styles/hologram-hud/demo/film.py --hd --out out/hologram-hud.mp4`
