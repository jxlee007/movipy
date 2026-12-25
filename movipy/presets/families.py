"""4 visual family rendering routines parameterizing all 101 style presets."""
from __future__ import annotations

import math
import warnings

from .. import fx, gl3d, ui
from ..canvas import Canvas, parse_color
from ..math import TAU, clamp, hash1, seg
from . import StylePreset


def _draw_vector_print(c: Canvas, p: StylePreset, t: float, dur: float, beat: float) -> None:
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.46
    c.clear(p.bg)

    if p.motif in ("deco_arch", "spy_band", "constructivist"):
        # Concentric stepped arch / sunburst + metallic engraved lines
        rays = 12
        for i in range(rays):
            a = (i / rays) * math.pi + math.sin(t * 0.4) * 0.06
            c.line(cx, c.h * 0.68, cx + math.cos(a) * c.w * 0.6, c.h * 0.68 - math.sin(a) * c.h * 0.7, color=parse_color(p.accent, 0.18), width=2.0 * s)
        for k in range(3):
            rw = (460 - k * 110) * s
            rh = (300 - k * 65) * s
            c.rect(cx - rw * 0.5, cy - rh * 0.5, rw, rh, stroke=p.accent if k != 1 else p.alt, width=3.0 * s)
        c.gline(cx - 320 * s, cy + 165 * s, cx + 320 * s, cy + 165 * s, gold=p.accent, hi=p.fg, width=3.5 * s)
        c.circle(cx + math.sin(t * 1.1) * 140 * s, cy - 20 * s, (48 + 8 * math.sin(beat * math.pi)) * s, fill=p.accent, stroke=p.fg, width=2.5 * s)

    elif p.motif in ("swiss_grid", "bauhaus", "pictograms", "microgame", "rhythm_bars"):
        c.grid(120.0, color=parse_color(p.fg, 0.12), width=1.4)
        bars = [0.35 + 0.55 * abs(math.sin(t * 1.2 + i * 0.7)) for i in range(6)]
        c.chart_bar(c.w * 0.18, c.h * 0.24, c.w * 0.64, c.h * 0.42, bars, colors=[p.accent, p.alt, p.fg], progress=1.0)
        c.circle(c.w * 0.28 + math.cos(t * 0.9) * 90 * s, c.h * 0.34, 62 * s, fill=parse_color(p.accent, 0.85))
        c.rect(c.w * 0.62, c.h * 0.24, 150 * s, 150 * s, fill=parse_color(p.alt, 0.88), stroke=p.fg, width=3.0 * s)

    elif p.motif == "angular_ninja":
        c.polygon([(c.w * 0.68, c.h * 0.10), (c.w * 0.82, c.h * 0.16), (c.w * 0.79, c.h * 0.33), (c.w * 0.65, c.h * 0.26)], fill=p.fg, stroke="#0B0C10", width=5.0 * s)
        c.polygon([(0, c.h * 0.64), (c.w * 0.42, c.h * 0.56), (c.w * 0.50, c.h), (0, c.h)], fill="#2B3040", stroke="#0B0C10", width=6.0 * s)
        fx.angular_ninja_pose(c, cx - 40 * s, c.h * 0.50, t, pose="crouch")

    elif p.motif == "twilight_cape":
        fx.twilight_bazaar_sky(c, t, px=-t * 24.0 * s)
        fx.twilight_cape_hero(c, cx - 140 * s, c.h * 0.40, t, pose="glide", rim_flash=0.4)
        fx.pen_book_projectiles(c, cx - 80 * s, c.h * 0.38, c.w * 0.76, c.h * 0.42, (t * 0.35) % 1.0)
        fx.truck_art_drone(c, c.w * 0.76, c.h * 0.42, t, hit_p=0.25)

    else:
        # Printmaking / editorial / cartoon / screen framing
        c.rect(c.w * 0.12, c.h * 0.14, c.w * 0.76, c.h * 0.56, fill=parse_color(p.bg), stroke=p.fg, width=3.5 * s, radius=8.0 * s)
        vals = [0.4 + 0.35 * math.sin(t * 1.1 + i * 0.6) + 0.2 * hash1(i) for i in range(10)]
        c.chart_line(c.w * 0.16, c.h * 0.22, c.w * 0.68, c.h * 0.38, vals, color=p.accent, width=4.5 * s)
        for j in range(4):
            ang = t * 0.7 + j * (TAU / 4.0)
            px = cx + math.cos(ang) * 180 * s
            py = cy + math.sin(ang) * 90 * s
            c.circle(px, py, (28 + 6 * math.sin(t * 3 + j)) * s, fill=p.alt if j % 2 else p.accent, stroke=p.fg, width=2.0 * s)


def _draw_sketch_ink(c: Canvas, p: StylePreset, t: float, dur: float, beat: float) -> None:
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.45
    if p.motif == "blueprint":
        fx.blueprint_grid(c, bg=p.bg)
    else:
        c.clear(p.bg)

    if p.motif in ("fireflies",):
        fx.particles(c, t, count=95, color=p.accent, glow=1.15)
        fx.particles(c, t + 1.7, count=35, color=p.alt, glow=0.9)
    elif p.motif in ("flow_field", "pcb", "neon"):
        fx.flow_lines(c, t, count=36, color=p.accent, speed=0.75, amp=90.0)
        fx.flow_lines(c, t * 0.8 + 1.0, count=14, color=p.alt, speed=0.5, amp=55.0)
    elif p.motif in ("lissajous",):
        fx.oscilloscope(c, t, freq_x=3.0, freq_y=4.0, color=p.accent)
    elif p.motif in ("papercut", "lightbox", "shadow_stage"):
        fx.paper_cut_layers(c, t, palette=(p.bg, p.alt, p.accent, p.fg))
    elif p.motif in ("ink_mountain", "watercolor", "impasto", "ukiyoe_wave"):
        for k in range(4):
            fx.ink_bloom(c, cx + (k - 1.5) * 210 * s, cy + math.sin(t + k) * 35 * s, 140.0, clamp(0.4 + 0.6 * seg(t, 0.2 * k, dur * 0.4)), color=p.alt if k % 2 else p.accent, seed=k + 3)
        c.bezier((c.w * 0.14, cy + 90 * s), (c.w * 0.36, cy - 150 * s), (c.w * 0.62, cy + 120 * s), (c.w * 0.86, cy - 60 * s), color=p.fg, width=5.0 * s, progress=clamp(0.25 + 0.75 * (t / max(1.0, dur))))
    else:
        # Blueprint, chalkboard, whiteboard, pen-plotter, one-line
        c.grid(84.0, color=parse_color(p.fg, 0.10), width=1.0)
        pts = [
            (c.w * (0.18 + 0.64 * (k / 24.0)), cy + math.sin(k * 0.55 + t * 1.4) * 115 * s)
            for k in range(25)
        ]
        c.polyline(pts, color=p.accent, width=4.0 * s)
        ui.dial(c, cx, cy - 30 * s, 96 * s, progress=(t / max(1.0, dur)), value_label=f"{int(100 * clamp(t / max(1.0, dur))):02d}%", color=p.fg, bg=p.bg)


def _draw_three_d(c: Canvas, p: StylePreset, t: float, dur: float, beat: float) -> None:
    s = c.scale
    c.gradient_v(p.bg, p.alt if p.family == "three_d" and p.bg.startswith("#0") else p.bg)
    c.grid(96.0, color=parse_color(p.fg, 0.08), width=1.0)
    if p.motif in ("iso_story", "bricks_3d", "popup_3d", "lowpoly", "memphis", "data_phys", "white_model", "crayon_3d"):
        fx.iso_city(c, t, colors=(p.accent, p.alt, p.fg), count=6)
    elif p.motif in ("dataviz", "transit", "blobs", "map_3d"):
        vals = [35 + 45 * abs(math.sin(t * 0.8 + i * 0.75)) for i in range(7)]
        c.chart_bar(c.w * 0.16, c.h * 0.24, c.w * 0.68, c.h * 0.38, vals, colors=[p.accent, p.alt], progress=clamp(t / max(1.0, dur * 0.3) + 0.2))
        c.chart_line(c.w * 0.16, c.h * 0.22, c.w * 0.68, c.h * 0.38, vals, color=p.fg, width=4.0 * s)
    else:
        gl3d.draw_cube_3d(c, center=(-1.1, 0.1, 0.0), size=1.1, yaw=t * 0.8, pitch=0.4, color=p.accent, wire=p.fg)
        gl3d.draw_cube_3d(c, center=(1.1, -0.1, 0.0), size=0.95, yaw=-t * 0.6, pitch=0.5, color=p.alt, wire=p.fg)


def _draw_instruments(c: Canvas, p: StylePreset, t: float, dur: float, beat: float) -> None:
    s = c.scale
    c.clear(p.bg)
    cx, cy = c.w * 0.5, c.h * 0.45
    if p.motif in ("radar", "sat_brief"):
        fx.radar_sweep(c, t, cx=cx, cy=cy, r=min(c.w, c.h) * 0.32, color=p.accent)
    elif p.motif == "lidar":
        pts = [
            (
                math.cos(i * 0.35) * (1.2 + 0.4 * math.sin(i * 0.2)),
                (i / 65.0 - 0.5) * 2.0,
                math.sin(i * 0.35) * (1.2 + 0.4 * math.cos(i * 0.2)),
            )
            for i in range(65)
        ]
        gl3d.draw_point_cloud(c, pts, yaw=t * 0.65, pitch=0.35, color=p.accent, radius=5.0)
    elif p.motif in ("xray_scan", "thermal"):
        c.rect(c.w * 0.22, c.h * 0.18, c.w * 0.56, c.h * 0.54, fill="#402010", stroke=p.accent, width=3.0 * s, radius=12.0 * s)
        c.circle(cx - 120 * s, cy, 85 * s, fill="#b0d8ff", stroke="#ffffff", width=2.0 * s)
        c.circle(cx + 120 * s, cy, 65 * s, fill="#ff9442", stroke="#fff2cc", width=2.0 * s)
        scan_x = c.w * 0.22 + (c.w * 0.56) * ((t * 0.35) % 1.0)
        c.line(scan_x, c.h * 0.16, scan_x, c.h * 0.74, color="#ffffff", width=3.0 * s)
    else:
        c.grid(72.0, color=parse_color(p.accent, 0.14), width=1.0)
        c.rect(c.w * 0.14, c.h * 0.16, c.w * 0.72, c.h * 0.56, stroke=p.accent, width=2.5 * s, radius=6.0 * s)
        vals = [0.5 + 0.4 * math.sin(t * 2.2 + i * 0.55) for i in range(18)]
        c.chart_line(c.w * 0.18, c.h * 0.26, c.w * 0.64, c.h * 0.34, vals, color=p.accent, width=3.2 * s)
        c.text(f"T+{t:05.2f}s  //  CH-01", c.w * 0.18, c.h * 0.20, size=22, color=p.fg, role="mono", align="left", track_id="hud_tc", pass_check=True)


MOTIF_ROUTINES: dict[str, str] = {
    "deco_arch": "deco_arch",
    "spy_band": "deco_arch",
    "constructivist": "deco_arch",
    "swiss_grid": "swiss_grid",
    "bauhaus": "swiss_grid",
    "pictograms": "swiss_grid",
    "microgame": "swiss_grid",
    "rhythm_bars": "swiss_grid",
    "angular_ninja": "angular_ninja",
    "twilight_cape": "twilight_cape",
    "fireflies": "fireflies",
    "flow_field": "flow_field",
    "pcb": "flow_field",
    "neon": "flow_field",
    "lissajous": "lissajous",
    "papercut": "papercut",
    "lightbox": "papercut",
    "shadow_stage": "papercut",
    "ink_mountain": "ink_wash",
    "watercolor": "ink_wash",
    "impasto": "ink_wash",
    "ukiyoe_wave": "ink_wash",
    "blueprint": "blueprint_grid_dial",
    "iso_story": "iso_city",
    "bricks_3d": "iso_city",
    "popup_3d": "iso_city",
    "lowpoly": "iso_city",
    "memphis": "iso_city",
    "data_phys": "iso_city",
    "white_model": "iso_city",
    "crayon_3d": "iso_city",
    "dataviz": "chart_combo",
    "transit": "chart_combo",
    "blobs": "chart_combo",
    "map_3d": "chart_combo",
    "radar": "radar",
    "sat_brief": "radar",
    "lidar": "lidar",
    "xray_scan": "scan_overlay",
    "thermal": "scan_overlay",
}

_ROUTINE_COUNTS: dict[str, int] = {}
for _r in MOTIF_ROUTINES.values():
    _ROUTINE_COUNTS[_r] = _ROUTINE_COUNTS.get(_r, 0) + 1

_WARNED_MOTIFS: set[tuple[str, str]] = set()


def classify_motif(motif: str) -> tuple[str, str]:
    """Return (status, routine_group) where status is 'dedicated', 'shared', or 'generic_fallback'."""
    routine = MOTIF_ROUTINES.get(motif)
    if routine is None:
        return "generic_fallback", "family_generic"
    if _ROUTINE_COUNTS.get(routine, 0) == 1:
        return "dedicated", routine
    return "shared", routine


def render_style_frame(
    c: Canvas,
    p: StylePreset,
    t: float,
    dur: float,
    frame_idx: int = 0,
    strict: bool = False,
) -> None:
    status, routine = classify_motif(p.motif)
    flags = getattr(c, "render_flags", None)
    if flags is None:
        flags = set()
        try:
            c.render_flags = flags  # type: ignore[attr-defined]
        except Exception:
            pass
    if status == "generic_fallback":
        msg = (
            f"Style {p.slug!r} motif {p.motif!r} has no dedicated renderer "
            f"(falling back to generic {p.family!r} layout)."
        )
        if strict:
            raise NotImplementedError(msg)
        flags.add("generic_fallback")
        key = (p.slug, p.motif)
        if key not in _WARNED_MOTIFS:
            _WARNED_MOTIFS.add(key)
            warnings.warn(msg, RuntimeWarning, stacklevel=2)
    elif status == "shared":
        flags.add(f"shared_routine:{routine}")

    beat = (t * 2.0) % 4.0
    if p.family == "vector_print":
        _draw_vector_print(c, p, t, dur, beat)
    elif p.family == "sketch_ink":
        _draw_sketch_ink(c, p, t, dur, beat)
    elif p.family == "three_d":
        _draw_three_d(c, p, t, dur, beat)
    else:
        _draw_instruments(c, p, t, dur, beat)
    fx.post_pass(c, p.post_mode, t=t, frame_idx=frame_idx, grain=p.grain)
