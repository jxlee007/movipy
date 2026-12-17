# `movipy` Python DSL Cheatsheet

Write deterministic 45–80 line Python films with zero JS/Node and <150 MB RAM.
Import: `from movipy import Film, Scene, cam, ui, fx, seg, lerp, eio, eo, ss, spring, env`

## 1. Film & CLI
```python
film = Film(title_hi="शीर्षक", title_en="Title", style="swiss-motion", dur=16.0)
film.cue(t0=1.0, t1=4.5, hi="हिंदी उपशीर्षक", en="English subtitle")
film.note(t=0.5, inst="sitar", pitch="D4", dur=1.2, vel=0.8, pan=-0.2)
film.hit("whoosh", at=3.2, gain=0.7, pan=0.0)
film.scene("open", dur=6.0, draw=draw_open)
# or single callback: film.on_frame(draw)
if __name__ == "__main__":
    film.cli()  # --draft (480p@15) | --hd (1080p@24) | --tts none|edge|kokoro | --still t | --check
```

## 2. Canvas Primitives (`c: Canvas`)
- `c.w`, `c.h`, `c.scale` (auto 1080p scale factor), `c.clear(color)`, `c.gradient_v(top, bottom)`
- `c.rect(x, y, w, h, fill=None, stroke=None, width=2, radius=0)`
- `c.circle(cx, cy, r, fill=None, stroke=None, width=2)`
- `c.line(x0, y0, x1, y1, color="#f3d98b", width=2)`
- `c.polyline(pts, color=..., width=2, closed=False)`
- `c.polygon(pts, fill=None, stroke=None, width=2)`
- `c.bezier(p0, p1, p2, p3, color=..., width=2, progress=1.0)`
- `c.arc(cx, cy, r, start_deg, end_deg, color=..., width=3)`
- `c.gline(x0, y0, x1, y1, gold="#c9a24b", hi="#fff4d2", width=3)` (engraved metallic line)
- `c.airbrush(pts, dark, light, rim=None)` (stepped shaded polygon)
- `c.grid(step_px=64, color=..., width=1)`, `c.arrow(x0, y0, x1, y1, color=..., width=3)`
- `c.chart_bar(x, y, w, h, values, colors=None, progress=1.0)`
- `c.chart_line(x, y, w, h, values, color=..., width=3.5, progress=1.0)`
- `c.text(txt, x, y, size=40, color=..., role="hi_sans", bold=False, align="center", alpha=1.0, track_id=None, pass_check=False)`
  - Roles: `"hi_sans"`, `"hi_serif"`, `"en_sans"`, `"en_serif"`, `"mono"`, `"sketch"` (HarfBuzz Devanagari shaping built-in).

## 3. Camera (`cam`) & Easing (`math`)
- `cam.dolly(t, t0, t1, z0=1.0, z1=1.18, ease=eio)` -> zoom
- `cam.pan(t, t0, t1, p0, p1, ease=eio)` -> `(x, y)`
- `cam.shake(t, amp=8.0, freq=18.0, decay_from=None)` -> `(sx, sy)`
- `cam.rig(t, dur, zoom=(1.0,1.08), pan_xy=((0,0),(0,0)), shake_amp=0.0)` -> `CamState` (`state.world_to_screen(wx, wy, c.w, c.h)`, `state.inv_zoom_stroke(px, c.w, c.h)`)
- `cam.project_3d(x, y, z, cam_pos=(0,0,5), yaw=0, pitch=0, w=c.w, h=c.h)` -> `(sx, sy, depth)`
- `cam.iso_project(x, y, z, scale=60, w=c.w, h=c.h)` -> `(sx, sy)`
- Easing: `clamp`, `lerp`, `seg(t, a, b)`, `ss`, `eio`, `eo`, `ei`, `back`, `spring`, `env(t, a, b)`, `mulberry(seed)`

## 4. UI Plates (`ui`) & Visual FX (`fx`)
- `ui.title_card(c, hi, en, t, t0=0, t1=4, accent=..., bg=..., ink=...)`
- `ui.subtitle_plate(c, hi, en, alpha=1.0, bg=..., border=...)` (Hindi top, English bottom)
- `ui.badge(c, hi, en, x, y, accent=..., track_id=...)`
- `ui.dial(c, cx, cy, r, progress, value_label="", color=...)`
- `ui.progress_bar(c, x, y, w, h, progress, color=...)`
- `ui.stat_callout(c, number, hi, en, x, y, color=..., track_id=...)`
- `ui.end_card(c, hi, en, credit, t, t0, accent=..., bg=...)`
- `fx.blueprint_grid(c)`, `fx.particles(c, t, count=85, color=...)`, `fx.flow_lines(c, t, count=36)`
- `fx.oscilloscope(c, t, fx=3, fy=4)`, `fx.radar_sweep(c, t)`, `fx.ink_bloom(c, cx, cy, r, p)`
- `fx.paper_cut_layers(c, t)`, `fx.iso_city(c, t)`, `fx.doors_wipe(c, p)`
- `fx.post_pass(c, mode, t, frame_idx, grain=0.0)` (`mode`: `"crt"`, `"halftone"`, `"dither"`, `"paper"`, `"thermal"`, `"xray"`)

## 5. Audio Instruments & Foley (`film.note` / `film.hit`)
- Instruments: `"sitar"`, `"sarod"`, `"santoor"`, `"tanpura"`, `"guqin"`, `"pipa"`, `"koto"`, `"banjo"`, `"harp"`, `"kalimba"`, `"music_box"`, `"nylon_guitar"`, `"brass"`, `"bell"`, `"bass"`, `"pad"`, `"woodwind"`, `"bansuri"`, `"chip"`, `"tabla"`, `"piano"`
- Foley: `"click"`, `"clack"`, `"whoosh"`, `"thump"`, `"ding"`, `"pop"`, `"step"`, `"brush"`, `"ignite"`

## 6. CLI Commands
- `movipy list` (or `python -m movipy styles [--cat ...] [--search ...]`)
- `movipy preview <slug> [--mode draft|hd] [--still t]`
- `movipy render-demos --mode draft|hd [--styles all|<slug>]`
- `movipy serve [--host 127.0.0.1] [--port 3000]`
- `movipy verify-hindi`
