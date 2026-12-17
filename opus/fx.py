"""High-level style-family visual effects (particles, flow lines, oscilloscope, radar, ink, isometric, transitions)."""
from __future__ import annotations

import math
from typing import Sequence

from . import gl3d, shaders
from .canvas import Canvas, Color, parse_color
from .math import TAU, clamp, eo, hash1


def bg_gradient(c: Canvas, top: Color, bottom: Color) -> None:
    c.gradient_v(top, bottom)


def blueprint_grid(c: Canvas, bg: Color = "#0d2b45", line: Color = (160, 215, 255, 45), major: Color = (210, 240, 255, 95)) -> None:
    c.clear(bg)
    c.grid(32.0, color=line, width=1.0)
    c.grid(160.0, color=major, width=1.6)


def particles(c: Canvas, t: float, count: int = 85, color: Color = "#f5e076", glow: float = 1.0) -> None:
    col = parse_color(color)
    c.sync_to_buf()
    shaders.firefly_field(c.buf, t, count=count, color=col[:3], glow=glow)
    c.sync_from_buf()


def flow_lines(
    c: Canvas,
    t: float,
    count: int = 44,
    color: Color = "#7ee0c6",
    speed: float = 0.65,
    amp: float = 95.0,
) -> None:
    s = c.scale
    for i in range(count):
        y0 = (i + 0.5) / count * c.h
        pts = []
        phase = i * 0.43 + t * speed
        for k in range(28):
            u = k / 27.0
            x = u * c.w
            dy = math.sin(u * 5.0 + phase) * amp * s * 0.45 + math.cos(u * 9.0 - phase * 0.7) * amp * s * 0.2
            pts.append((x, y0 + dy))
        col = parse_color(color, alpha=0.25 + 0.55 * (i % 4) / 3.0)
        c.polyline(pts, color=col, width=max(1.2, 2.2 * s))


def oscilloscope(
    c: Canvas,
    t: float,
    freq_x: float = 3.0,
    freq_y: float = 4.0,
    phase: float = 0.8,
    color: Color = "#4af79b",
    glow: Color = (74, 247, 155, 55),
) -> None:
    cx, cy = c.w * 0.5, c.h * 0.48
    rx, ry = c.w * 0.30, c.h * 0.32
    pts = []
    steps = 220
    for i in range(steps + 1):
        u = (i / steps) * TAU
        x = cx + math.sin(freq_x * u + t * 1.4 + phase) * rx
        y = cy + math.sin(freq_y * u + t * 0.9) * ry
        pts.append((x, y))
    c.polyline(pts, color=glow, width=9.0 * c.scale)
    c.polyline(pts, color=color, width=2.8 * c.scale)


def radar_sweep(
    c: Canvas,
    t: float,
    cx: float | None = None,
    cy: float | None = None,
    r: float | None = None,
    color: Color = "#3ff28e",
) -> None:
    cx = c.w * 0.5 if cx is None else cx
    cy = c.h * 0.47 if cy is None else cy
    r = min(c.w, c.h) * 0.34 if r is None else r
    for k in range(1, 5):
        c.circle(cx, cy, r * (k / 4.0), stroke=parse_color(color, 0.35), width=1.6 * c.scale)
    c.line(cx - r, cy, cx + r, cy, color=parse_color(color, 0.25), width=1.2 * c.scale)
    c.line(cx, cy - r, cx, cy + r, color=parse_color(color, 0.25), width=1.2 * c.scale)
    ang = (t * 1.6) % TAU
    c.line(cx, cy, cx + math.cos(ang) * r, cy + math.sin(ang) * r, color=color, width=3.0 * c.scale)
    for j in range(6):
        ba = j * 1.05 + 0.4
        br = r * (0.28 + 0.11 * j)
        bx = cx + math.cos(ba) * br
        by = cy + math.sin(ba) * br
        diff = (ang - ba) % TAU
        fade = max(0.15, 1.0 - diff / 3.5)
        c.circle(bx, by, 6.0 * c.scale, fill=parse_color(color, fade))


def ink_bloom(
    c: Canvas,
    cx: float,
    cy: float,
    radius: float,
    progress: float,
    color: Color = "#1a1917",
    seed: int = 1,
) -> None:
    u = eo(clamp(progress))
    r = radius * u * c.scale
    for k in range(6):
        ang = k * (TAU / 6.0) + hash1(seed + k) * 0.7
        ox = math.cos(ang) * r * 0.22
        oy = math.sin(ang) * r * 0.22
        rk = r * (0.58 + 0.25 * hash1(seed * 7 + k))
        c.circle(cx + ox, cy + oy, rk, fill=parse_color(color, 0.26 * (1.0 - 0.1 * k)))


def paper_cut_layers(
    c: Canvas,
    t: float,
    palette: Sequence[Color] = ("#3b0f14", "#6e181e", "#a82428", "#df4b3b"),
) -> None:
    s = c.scale
    for i, col in enumerate(palette):
        y_base = c.h * (0.26 + i * 0.14)
        shift = math.sin(t * 0.6 + i * 0.8) * 18.0 * s
        pts = [(0, c.h), (0, y_base)]
        for k in range(1, 9):
            px = (k / 8.0) * c.w
            py = y_base - (55.0 + 35.0 * hash1(i * 13 + k)) * s * (0.6 + 0.4 * math.sin(t * 0.7 + k))
            pts.append((px + shift * (0.3 * (i + 1)), py))
        pts.extend([(c.w, y_base), (c.w, c.h)])
        c.polygon(pts, fill=col, stroke="#1e0608", width=2.0 * s)


def iso_city(c: Canvas, t: float, colors: Sequence[Color] = ("#e07a5f", "#81b29a", "#f2cc8f"), count: int = 5) -> None:
    for i in range(count):
        gx = (i - count * 0.5) * 1.4
        gz = ((i * 2) % 3 - 1) * 1.4
        h = 1.0 + 1.4 * abs(math.sin(t * 0.9 + i * 0.8))
        gl3d.draw_iso_box(c, gx, -0.5, gz, sx=0.95, sy=h, sz=0.95, scale=88.0, color=colors[i % len(colors)], oy=110.0)


def doors_wipe(c: Canvas, p: float, color: Color = "#0d0b09", border: Color = "#c9a24b") -> None:
    u = clamp(p)
    half = c.w * 0.5 * u
    if half <= 1.0:
        return
    c.rect(0, 0, half, c.h, fill=color, stroke=border, width=3.0 * c.scale)
    c.rect(c.w - half, 0, half, c.h, fill=color, stroke=border, width=3.0 * c.scale)


def post_pass(c: Canvas, mode: str, t: float = 0.0, frame_idx: int = 0, grain: float = 0.0) -> None:
    c.sync_to_buf()
    if mode == "crt":
        shaders.crt_scanlines(c.buf, t=t)
    elif mode == "halftone":
        shaders.halftone(c.buf, step=max(4, int(7 * c.scale)))
    elif mode == "dither":
        shaders.dither_1bit(c.buf, scale=max(1, int(2 * c.scale)))
    elif mode == "paper":
        shaders.paper_tooth(c.buf, intensity=0.65)
    elif mode == "thermal":
        shaders.thermal_lut(c.buf)
    elif mode == "xray":
        shaders.xray_lut(c.buf)
    if grain > 0.01:
        shaders.grain(c.buf, strength=grain, frame_idx=frame_idx)
    c.sync_from_buf()
