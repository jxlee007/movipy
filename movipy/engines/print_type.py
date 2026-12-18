"""Authentic Printmaking & Graphic Typography primitives for Batch 3 styles."""
from __future__ import annotations

import math

from movipy.canvas import Canvas, Color, parse_color
from movipy.math import clamp, lerp


def draw_paper_stock(c: Canvas, base: Color = "#F4EFE4", speckle: Color = "#C9C0AF", seed: int = 11) -> None:
    """Matte uncoated press paper stock with sparse fibre flecks."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=base)
    for k in range(85):
        px = (((k * 173 + seed * 37) % 1009) / 1009.0) * c.w
        py = (((k * 293 + seed * 59) % 1009) / 1009.0) * c.h
        r = (0.9 + (k % 3) * 0.55) * s
        c.circle(px, py, r, fill=parse_color(speckle, 0.24 if k % 2 == 0 else 0.14))


def draw_registration_marks(c: Canvas, col1: Color = "#1D56B8", col2: Color = "#F03874", dx: float = 3.0, dy: float = 2.0) -> None:
    """Corner press registration targets and crop ticks showing spot-ink offset."""
    s = c.scale
    for cx, cy in ((34 * s, 34 * s), (c.w - 34 * s, 34 * s), (34 * s, c.h - 34 * s), (c.w - 34 * s, c.h - 34 * s)):
        for ox, oy, col in ((0.0, 0.0, col1), (dx * s, dy * s, col2)):
            c.circle(cx + ox, cy + oy, 10 * s, stroke=parse_color(col, 0.72), width=1.4 * s)
            c.line(cx + ox - 15 * s, cy + oy, cx + ox + 15 * s, cy + oy, color=parse_color(col, 0.72), width=1.2 * s)
            c.line(cx + ox, cy + oy - 15 * s, cx + ox, cy + oy + 15 * s, color=parse_color(col, 0.72), width=1.2 * s)


def draw_halftone_dots(
    c: Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    spacing: float = 16.0,
    dot_r: float = 3.4,
    color: Color = "#181715",
    alpha: float = 0.42,
    stagger: bool = True,
) -> None:
    """45-degree screen-print / newsprint Ben-Day dot grid."""
    s = c.scale
    step = max(8.0 * s, spacing * s)
    r = max(1.2 * s, dot_r * s)
    col = parse_color(color, alpha)
    rows = int(h / (step * 0.85)) + 1
    cols = int(w / step) + 1
    for row in range(rows):
        py = y + row * step * 0.85
        if py < y or py > y + h:
            continue
        off = (step * 0.5) if (stagger and row % 2 == 1) else 0.0
        for col_idx in range(cols):
            px = x + off + col_idx * step
            if px < x or px > x + w:
                continue
            c.circle(px, py, r, fill=col)


def draw_woodcut_sky(
    c: Canvas,
    sun_x: float,
    sun_y: float,
    r_sun: float,
    bg: Color = "#120E0B",
    cream: Color = "#F1E6D0",
    rays: int = 24,
    carve_prog: float = 1.0,
) -> None:
    """Carved relief-print radial sky gouge lines around a sun or moon disc."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=bg)
    rings = int(14 * clamp(carve_prog))
    for ring in range(1, rings + 1):
        rr = r_sun + ring * 52.0 * s
        n_cuts = rays + ring * 3
        for i in range(n_cuts):
            a0 = (i / n_cuts) * math.tau + ring * 0.14
            a1 = a0 + (math.tau / n_cuts) * 0.46
            pts = [
                (sun_x + math.cos(a0) * rr, sun_y + math.sin(a0) * rr),
                (sun_x + math.cos(a1) * rr, sun_y + math.sin(a1) * rr),
            ]
            c.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], color=parse_color(cream, 0.78), width=(2.6 + (ring % 2) * 1.4) * s)
    c.circle(sun_x, sun_y, r_sun, fill=cream)


def draw_hatch_band(
    c: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    step: float = 8.0,
    angle: float = 0.7,
    color: Color = "#1E1A16",
    alpha: float = 0.75,
    cross: bool = False,
) -> None:
    """Copperplate burin parallel/cross-hatching lines inside a rectangular region."""
    s = c.scale
    dx = max(4.5 * s, step * s)
    col = parse_color(color, alpha)
    span = abs(y1 - y0)
    skew = math.tan(angle) * span * 0.45
    x = x0 - abs(skew)
    while x <= x1 + abs(skew):
        ax = max(x0, min(x1, x))
        bx = max(x0, min(x1, x + skew))
        c.line(ax, y0, bx, y1, color=col, width=1.15 * s)
        if cross:
            c.line(bx, y0, ax, y1, color=parse_color(color, alpha * 0.72), width=1.0 * s)
        x += dx


def draw_engraving_plate(
    c: Canvas,
    mx: float = 70.0,
    my: float = 48.0,
    paper: Color = "#F6F0E3",
    ink: Color = "#1E1A16",
) -> None:
    """19th-century natural history copperplate recessed bevel mark and corner ticks."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=paper)
    px, py = mx * s, my * s
    pw, ph = c.w - 2 * px, c.h - 2 * py
    c.rect(px + 2 * s, py + 2 * s, pw, ph, stroke=parse_color("#C6BCA9", 0.9), width=3.5 * s)
    c.rect(px, py, pw, ph, stroke=parse_color(ink, 0.78), width=1.4 * s)
    c.rect(px + 10 * s, py + 10 * s, pw - 20 * s, ph - 20 * s, stroke=parse_color(ink, 0.35), width=1.0 * s)


def draw_swiss_grid(c: Canvas, cols: int = 6, rows: int = 4, color: Color = "#D6D2C7", alpha: float = 0.75) -> None:
    """Modular Zurich International Typographic Style grid lines."""
    s = c.scale
    col = parse_color(color, alpha)
    mx, my = 56 * s, 44 * s
    gw, gh = c.w - 2 * mx, c.h - 2 * my
    for i in range(cols + 1):
        gx = mx + (gw * i) / cols
        c.line(gx, my, gx, my + gh, color=col, width=1.2 * s)
    for j in range(rows + 1):
        gy = my + (gh * j) / rows
        c.line(mx, gy, mx + gw, gy, color=col, width=1.2 * s)


def draw_deco_sunburst(
    c: Canvas,
    cx: float,
    cy: float,
    rays: int = 16,
    gold: Color = "#D9AF3D",
    bg: Color = "#0A0908",
    prog: float = 1.0,
) -> None:
    """Symmetrical Art Deco stepped champagne-gold keyline sunburst."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=bg)
    max_r = max(c.w, c.h) * 0.72 * clamp(prog)
    for i in range(rays):
        ang = -math.pi + (i / max(1, rays - 1)) * math.pi
        ex = cx + math.cos(ang) * max_r
        ey = cy + math.sin(ang) * max_r
        c.line(cx, cy, ex, ey, color=parse_color(gold, 0.36), width=2.0 * s)
    for ring in (0.28, 0.52, 0.76):
        c.arc(cx, cy, max_r * ring, 180, 360, color=parse_color(gold, 0.45), width=2.0 * s)
    # Stepped Chrysler-style frame borders
    for pad, w in ((24 * s, 2.6 * s), (36 * s, 1.3 * s)):
        c.rect(pad, pad, c.w - 2 * pad, c.h - 2 * pad, stroke=parse_color(gold, 0.72), width=w)
    # Stepped top-corner chevrons
    for dx in (1, -1):
        bx = 24 * s if dx == 1 else c.w - 24 * s
        for k in range(3):
            step = (16 + k * 14) * s
            c.line(bx, 24 * s + step, bx + dx * step, 24 * s, color=parse_color(gold, 0.78), width=2.0 * s)


def draw_bauhaus_grid(c: Canvas, cols: int = 8, rows: int = 5, bg: Color = "#F4F1EA", rule: Color = "#CFC9BC") -> None:
    """Light matte studio paper with crisp Bauhaus preliminary-course construction grid."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=bg)
    mx, my = 64 * s, 48 * s
    gw, gh = c.w - 2 * mx, c.h - 2 * my
    col = parse_color(rule, 0.72)
    for i in range(cols + 1):
        gx = mx + (gw * i) / cols
        c.line(gx, my, gx, my + gh, color=col, width=1.1 * s)
    for j in range(rows + 1):
        gy = my + (gh * j) / rows
        c.line(mx, gy, mx + gw, gy, color=col, width=1.1 * s)


def draw_scale_rings(c: Canvas, cx: float, cy: float, r: float, c1: Color = "#162A5E", c2: Color = "#224088") -> None:
    """Hard-edged two-step flat concentric disc glow (no blur/gradient)."""
    c.circle(cx, cy, r * 1.48, fill=c1)
    c.circle(cx, cy, r * 1.22, fill=c2)


def draw_torn_sheet(c: Canvas, pts: list[tuple[float, float]], fill: Color, margin_col: Color = "#F6F1E5") -> None:
    """Collage paper cut-out polygon with crisp torn white paper margin and drop shadow."""
    s = c.scale
    sh = [(x + 5 * s, y + 6 * s) for x, y in pts]
    c.polygon(sh, fill=parse_color("#141210", 0.25))
    c.polygon(pts, fill=fill, stroke=margin_col, width=max(2.0, 5.0 * s))


def draw_sunset_gradient_bands(c: Canvas, phase: float) -> tuple[float, float]:
    """Stepped luminous sunset sky & reflected horizon water for Silhouette Rhythm."""
    p = clamp(phase)
    horiz_y = lerp(c.h * 0.68, c.h * 0.72, p)
    band_cols = [
        (0.0, (lerp(255, 43, p), lerp(179, 10, p), lerp(71, 72, p))),
        (0.32, (lerp(252, 130, p), lerp(95, 22, p), lerp(52, 86, p))),
        (0.68, (lerp(235, 200, p), lerp(60, 38, p), lerp(88, 92, p))),
        (1.0, (lerp(255, 238, p), lerp(218, 128, p), lerp(128, 72, p))),
    ]
    n_bands = 16
    for i in range(n_bands):
        u0 = i / n_bands
        u1 = (i + 1) / n_bands
        # interpolate color
        r, g, b = band_cols[-1][1]
        for k in range(len(band_cols) - 1):
            t0, col0 = band_cols[k]
            t1, col1 = band_cols[k + 1]
            if t0 <= u0 <= t1:
                w = (u0 - t0) / max(1e-5, t1 - t0)
                r = lerp(col0[0], col1[0], w)
                g = lerp(col0[1], col1[1], w)
                b = lerp(col0[2], col1[2], w)
                break
        y0 = horiz_y * u0
        y1 = horiz_y * u1 + 1.0
        c.rect(0, y0, c.w, y1 - y0, fill=(int(r), int(g), int(b)))
    # Water base below horizon
    n_water = 10
    for j in range(n_water):
        wu = j / n_water
        wr = int(lerp(lerp(214, 150, p), lerp(42, 16, p), wu))
        wg = int(lerp(lerp(82, 34, p), lerp(12, 8, p), wu))
        wb = int(lerp(lerp(72, 68, p), lerp(36, 32, p), wu))
        wy0 = horiz_y + (c.h - horiz_y) * (j / n_water)
        wy1 = horiz_y + (c.h - horiz_y) * ((j + 1) / n_water) + 1.0
        c.rect(0, wy0, c.w, wy1 - wy0, fill=(wr, wg, wb))
    return horiz_y, c.h - horiz_y
