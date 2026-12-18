"""Batch 5 specialized engines: cyanotype blueprint, flat 3-tone isometric prisms, cutaway leaders,
involute gears, pen-plotter gantry, dark keynote stage, hologram wireframe HUD, and 1-bit ordered dither.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

from movipy.canvas import Canvas, Color, parse_color
from movipy.math import clamp

_BAYER8 = (
    np.array(
        [
            [0, 32, 8, 40, 2, 34, 10, 42],
            [48, 16, 56, 24, 50, 18, 58, 26],
            [12, 44, 4, 36, 14, 46, 6, 38],
            [60, 28, 52, 20, 62, 30, 54, 22],
            [3, 35, 11, 43, 1, 33, 9, 41],
            [51, 19, 59, 27, 49, 17, 57, 25],
            [15, 47, 7, 39, 13, 45, 5, 37],
            [63, 31, 55, 23, 61, 29, 53, 21],
        ],
        dtype=np.float32,
    )
    / 64.0
)


def draw_blueprint_sheet(c: Canvas, rev: str = "REV 04 · SCALE 1:5") -> None:
    """Prussian blue cyanotype sheet with drafting margin grid, tick ruler, and patent corner block."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#0D2C58")
    # Fine grid
    step = 64.0 * s
    x = step
    while x < c.w:
        c.line(x, 0, x, c.h, color=(122, 178, 255, 42), width=1.0 * s)
        x += step
    y = step
    while y < c.h:
        c.line(0, y, c.w, y, color=(122, 178, 255, 42), width=1.0 * s)
        y += step
    # Double drafting border
    m = 36.0 * s
    c.rect(m, m, c.w - 2 * m, c.h - 2 * m, stroke=(230, 243, 255, 210), width=2.4 * s)
    c.rect(m + 8 * s, m + 8 * s, c.w - 2 * m - 16 * s, c.h - 2 * m - 16 * s, stroke=(150, 200, 255, 130), width=1.1 * s)
    # Engineering title stamp top-right inside sheet
    c.rect(c.w - 390 * s, m + 8 * s, 346 * s, 54 * s, fill=(9, 32, 68, 220), stroke=(230, 243, 255, 210), width=1.8 * s)
    c.text(rev, c.w - 217 * s, m + 35 * s, size=18, color="#CBE2FF", role="mono", bold=True, shadow=None)


def draw_iso_prism(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    h: float,
    top_col: Color,
    left_col: Color,
    right_col: Color,
    stroke: Color | None = None,
    width: float = 1.6,
) -> None:
    """True 30-degree flat-shaded 3-tone isometric box anchored at top face center."""
    dx = rx * 0.866
    dy = ry * 0.5
    top_pts = [(cx, cy - dy), (cx + dx, cy), (cx, cy + dy), (cx - dx, cy)]
    left_pts = [(cx - dx, cy), (cx, cy + dy), (cx, cy + dy + h), (cx - dx, cy + h)]
    right_pts = [(cx, cy + dy), (cx + dx, cy), (cx + dx, cy + h), (cx, cy + dy + h)]
    c.polygon(left_pts, fill=left_col, stroke=stroke, width=width)
    c.polygon(right_pts, fill=right_col, stroke=stroke, width=width)
    c.polygon(top_pts, fill=top_col, stroke=stroke, width=width)


def draw_leader_callout(
    c: Canvas,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    end_x: float,
    label: str,
    color: Color = "#18191C",
    dot_col: Color = "#D92626",
) -> None:
    """Draws anchored dot + diagonal knee + horizontal shelf + monospace spec label."""
    s = c.scale
    c.circle(ax, ay, 5.5 * s, fill=dot_col, stroke=color, width=1.6 * s)
    c.polyline([(ax, ay), (bx, by), (end_x, by)], color=color, width=2.0 * s)
    align_x = (bx + end_x) * 0.5
    c.text(label, align_x, by - 18 * s, size=19, color=color, role="mono", bold=True, shadow=None, pass_check=True)


def draw_gear(
    c: Canvas,
    cx: float,
    cy: float,
    r_outer: float,
    teeth: int,
    angle: float,
    fill: Color,
    stroke: Color,
    hole_r: float | None = None,
) -> None:
    """Precision involute-style gear polygon."""
    s = c.scale
    r_inner = r_outer * 0.80
    pts: list[tuple[float, float]] = []
    for k in range(teeth * 4):
        ang = angle + (k / (teeth * 4)) * math.tau
        rad = r_outer if (k % 4 in (1, 2)) else r_inner
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    c.polygon(pts, fill=fill, stroke=stroke, width=max(1.8, 2.4 * s))
    hr = hole_r if hole_r is not None else r_outer * 0.28
    c.circle(cx, cy, hr, fill="#F4F2EC", stroke=stroke, width=max(1.6, 2.2 * s))


def draw_hatched_section(c: Canvas, x: float, y: float, w: float, h: float, stroke: Color = "#2B2D33", spacing: float = 14.0) -> None:
    """Technical 45-degree section hatching inside a cut box."""
    s = c.scale
    sp = spacing * s
    d = 0.0
    while d < w + h:
        x0 = x + max(0.0, d - h)
        y0 = y + min(h, d)
        x1 = x + min(w, d)
        y1 = y + max(0.0, d - w)
        c.line(x0, y0, x1, y1, color=stroke, width=1.4 * s)
        d += sp


def draw_plotter_gantry(c: Canvas, pen_x: float, pen_y: float, pen_col: Color = "#162A56") -> None:
    """Physical flatbed pen-plotter vertical aluminum bridge & sliding pen carriage holding real pen at (pen_x, pen_y)."""
    s = c.scale
    # Horizontal top rail shadow + brass guide rod
    c.rect(0, 18 * s, c.w, 24 * s, fill="#D4CFC4", stroke="#38342E", width=2.2 * s)
    # Vertical moving X-gantry rail aligned with pen_x
    c.rect(pen_x - 16 * s, 14 * s, 32 * s, c.h * 0.78, fill=(214, 210, 202, 225), stroke="#38342E", width=2.4 * s)
    # Pen carriage sled riding Y at pen_y
    c.rect(pen_x - 30 * s, pen_y - 34 * s, 60 * s, 68 * s, fill="#2A2C32", stroke="#141518", width=2.5 * s, radius=6 * s)
    c.circle(pen_x, pen_y, 13 * s, fill=pen_col, stroke="#FFFFFF", width=2.4 * s)
    c.circle(pen_x, pen_y, 4 * s, fill="#FFFFFF")


def draw_dark_keynote_stage(c: Canvas, accent: Color = "#4DA6FF", glow_x: float = 0.65) -> None:
    """Linear/Apple-inspired near-black keynote stage with subtle soft radial lift & hairline architectural grid."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#090B10")
    for frac, a in ((0.46, 0.018), (0.37, 0.020), (0.29, 0.022), (0.21, 0.024), (0.13, 0.026)):
        c.circle(c.w * glow_x, c.h * 0.34, c.w * frac, fill=parse_color(accent, a))
    for frac, a in ((0.52, 4), (0.40, 5), (0.28, 6), (0.18, 6)):
        c.circle(c.w * 0.50, c.h * 0.10, c.w * frac, fill=(140, 165, 220, a))
    # Subtle hairline UI grid
    step = 96.0 * s
    gx = step
    while gx < c.w:
        c.line(gx, 0, gx, c.h, color=(255, 255, 255, 16), width=1.0 * s)
        gx += step
    gy = step
    while gy < c.h:
        c.line(0, gy, c.w, gy, color=(255, 255, 255, 16), width=1.0 * s)
        gy += step


def draw_holo_wire_cylinder(c: Canvas, cx: float, cy: float, rx: float, h: float, col: Color = "#3CE6FF", rings: int = 5) -> None:
    """True wireframe CAD cylinder made of concentric ellipses + vertical longitudinal ribs."""
    s = c.scale
    ry = rx * 0.34
    for i in range(rings):
        yy = cy - h * 0.5 + (i / max(1, rings - 1)) * h
        c.ellipse(cx, yy, rx, ry, stroke=parse_color(col, 0.72), width=1.8 * s)
    for k in range(8):
        ang = (k / 8.0) * math.tau
        lx = cx + math.cos(ang) * rx
        ly_off = math.sin(ang) * ry
        c.line(lx, cy - h * 0.5 + ly_off, lx, cy + h * 0.5 + ly_off, color=parse_color(col, 0.55), width=1.5 * s)


def apply_onebit_bayer(c: Canvas, low_w: int = 480, low_h: int = 270) -> None:
    """Strict 1-bit two-ink renderer (#F2EDE0 paper vs #111111 ink): zero grey, zero AA, 8x8 Bayer ordered dither scaled nearest."""
    c.sync_to_buf()
    small = Image.fromarray(c.buf[:, :, :3], mode="RGB").resize((low_w, low_h), resample=Image.BILINEAR)
    arr = np.array(small, dtype=np.float32)
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
    yy = np.arange(low_h)[:, None] % 8
    xx = np.arange(low_w)[None, :] % 8
    thresh = _BAYER8[yy, xx]
    paper_mask = lum > clamp(0.18, 0.0, 1.0) * 0.0 + thresh
    out = np.empty((low_h, low_w, 3), dtype=np.uint8)
    out[paper_mask] = (242, 237, 224)  # #F2EDE0
    out[~paper_mask] = (17, 17, 17)    # #111111
    up = Image.fromarray(out, mode="RGB").resize((c.w, c.h), resample=Image.NEAREST)
    c.buf[:, :, :3] = np.array(up, dtype=np.uint8)
    c.buf[:, :, 3] = 255
    c.sync_from_buf()
