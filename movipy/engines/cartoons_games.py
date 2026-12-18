"""Batch 4 specialized engines: 1930s rubber hose, 80s cel/VHS, sci-fi boiling ink, UPA off-register,
pinned atlas comic paper, G-pen manga screentone, 320x180 Bayer pixel framebuffer, HD-2D tilt-shift,
and vector candy-stripe game show primitives.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw

from movipy.canvas import Canvas, Color, parse_color
from movipy.math import clamp, hash1, lerp

_BAYER4 = np.array(
    [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ],
    dtype=np.float32,
) / 16.0 - 0.5


def draw_43_gate(c: Canvas, t: float) -> tuple[float, float, float, float]:
    """Draws physical 4:3 rounded projector pillarbox matte + subtle film grain/scratches. Returns (gx, gy, gw, gh)."""
    s = c.scale
    gw = c.w * 0.75
    gh = c.h
    gx = (c.w - gw) * 0.5
    gy = 0.0
    # Vertical emulsion scratches + dust specks inside gate
    fi = int(t * 24)
    for k in range(4):
        if hash1(fi * 7 + k) > 0.65:
            sx = gx + (0.12 + 0.76 * hash1(fi * 13 + k * 5)) * gw
            c.line(sx, 0, sx + (hash1(k) - 0.5) * 4 * s, c.h, color=(35, 34, 30, 55), width=1.1 * s)
    for k in range(6):
        if hash1(fi * 19 + k) > 0.45:
            dx = gx + hash1(fi * 23 + k) * gw
            dy = hash1(fi * 31 + k) * gh
            c.circle(dx, dy, (1.5 + 2.0 * hash1(k + 9)) * s, fill=(32, 30, 26, 80))
    # Subtle gate flicker
    flick = 0.03 * math.sin(t * 47.0) + 0.02 * (hash1(fi) - 0.5)
    if flick > 0:
        c.rect(gx, gy, gw, gh, fill=(255, 250, 238, int(clamp(flick, 0, 0.09) * 255)))
    # Black pillarbox edges + rounded matte corners
    c.rect(0, 0, gx + 2, c.h, fill="#080807")
    c.rect(gx + gw - 2, 0, c.w - (gx + gw) + 2, c.h, fill="#080807")
    # Rounded corner mattes
    r = 28.0 * s
    for cx0, cy0, dx, dy in ((gx, 0, 1, 1), (gx + gw, 0, -1, 1), (gx, c.h, 1, -1), (gx + gw, c.h, -1, -1)):
        pts = [(cx0, cy0), (cx0 + dx * r, cy0)]
        steps = 6
        for i in range(steps + 1):
            ang = math.pi * 0.5 * (i / steps)
            if dx > 0 and dy > 0:
                px = cx0 + r - math.cos(ang) * r
                py = cy0 + r - math.sin(ang) * r
            elif dx < 0 and dy > 0:
                px = cx0 - r + math.cos(ang) * r
                py = cy0 + r - math.sin(ang) * r
            elif dx > 0 and dy < 0:
                px = cx0 + r - math.cos(ang) * r
                py = cy0 - r + math.sin(ang) * r
            else:
                px = cx0 - r + math.cos(ang) * r
                py = cy0 - r + math.sin(ang) * r
            pts.append((px, py))
        pts.append((cx0, cy0 + dy * r))
        c.polygon(pts, fill="#080807")
    c.rect(gx, 0, gw, gh, stroke="#1A1916", width=4.0 * s, radius=24.0 * s)
    return gx, gy, gw, gh


def draw_pie_eye(c: Canvas, cx: float, cy: float, rx: float, ry: float, wedge_deg: float = -35.0, ink: Color = "#12110E", bg: Color = "#ECE6D4") -> None:
    """Classic 1930s black oval eye with pie-wedge highlight cutout."""
    c.ellipse(cx, cy, rx, ry, fill=ink)
    a0 = math.radians(wedge_deg - 24)
    a1 = math.radians(wedge_deg + 24)
    pts = [(cx, cy), (cx + math.cos(a0) * rx * 1.15, cy + math.sin(a0) * ry * 1.15), (cx + math.cos(a1) * rx * 1.15, cy + math.sin(a1) * ry * 1.15)]
    c.polygon(pts, fill=bg)


def draw_rubber_hose_limb(
    c: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    sag: float,
    width: float,
    ink: Color = "#12110E",
    glove: bool = True,
) -> None:
    """Draws a smooth curve tube with rounded outline + optional white 4-finger cartoon glove."""
    mx = (x0 + x1) * 0.5
    my = (y0 + y1) * 0.5 + sag
    pts = []
    steps = 14
    for i in range(steps + 1):
        u = i / steps
        px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u ** 2 * x1
        py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u ** 2 * y1
        pts.append((px, py))
    c.polyline(pts, color=ink, width=width)
    if glove:
        ang = math.atan2(y1 - my, x1 - mx)
        r = width * 1.15
        gx = x1 + math.cos(ang) * r * 0.65
        gy = y1 + math.sin(ang) * r * 0.65
        c.circle(x1, y1, r * 0.72, fill="#F3EEDB", stroke=ink, width=max(2.0, width * 0.28))
        c.ellipse(gx, gy, r * 1.05, r * 0.88, fill="#F3EEDB", stroke=ink, width=max(2.0, width * 0.28))
        # Glove finger lines
        for d_off in (-0.32, 0.0, 0.32):
            fx0 = gx + math.cos(ang + d_off) * r * 0.35
            fy0 = gy + math.sin(ang + d_off) * r * 0.35
            fx1 = gx + math.cos(ang + d_off) * r * 0.92
            fy1 = gy + math.sin(ang + d_off) * r * 0.92
            c.line(fx0, fy0, fx1, fy1, color=ink, width=max(1.5, width * 0.20))


def draw_cel_shape_poly(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    fill: Color,
    shade: Color,
    outline: Color = "#221830",
    width: float = 3.2,
    light_dx: float = 6.0,
    light_dy: float = 5.0,
) -> None:
    """Flat two-tone cel polygon with clipped hard shadow rim and colored outline."""
    if len(pts) < 3:
        return
    c.polygon(pts, fill=shade)
    shifted = [(x - light_dx, y - light_dy) for x, y in pts]
    c.polygon(shifted, fill=fill)
    c.polygon(pts, stroke=outline, width=width)


def draw_crt_vhs(c: Canvas, t: float, scan_alpha: float = 0.22) -> None:
    """Fast vectorized 80s CRT scanlines + soft phosphor corner vignette."""
    c.sync_to_buf()
    h, w = c.h, c.w
    buf = c.buf
    # Subtle alternating scanline darkening every 3 rows
    step = max(2, int(round(3 * c.scale)))
    rows = np.arange(h) % step == 0
    factor = 1.0 - scan_alpha * 0.55
    buf[rows, :, :3] = (buf[rows, :, :3].astype(np.float32) * factor).astype(np.uint8)
    # Subtle VHS horizontal tracking line every ~5 seconds
    track_y = int(((t * 0.27) % 1.0) * h)
    y0 = max(0, track_y - 2)
    y1 = min(h, track_y + 2)
    if y1 > y0:
        buf[y0:y1, :, :3] = np.clip(buf[y0:y1, :, :3].astype(np.int16) + 26, 0, 255).astype(np.uint8)
    # Soft corner vignette via fast low-res radial multiply
    yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    vig = np.clip(1.06 - 0.34 * (xx * xx + yy * yy), 0.58, 1.0)[..., None]
    buf[:, :, :3] = (buf[:, :, :3].astype(np.float32) * vig).astype(np.uint8)
    c.sync_from_buf()


def draw_speedlines_radial(
    c: Canvas,
    cx: float,
    cy: float,
    r_inner: float,
    r_outer: float,
    count: int = 44,
    t: float = 0.0,
    color: Color = "#FFFFFF",
    alpha: float = 0.85,
) -> None:
    """Radial dynamic speed lines for anime/manga impact moments."""
    s = c.scale
    step_t = int(t * 16)
    col = parse_color(color, alpha)
    for k in range(count):
        ang = (k / count) * math.tau + 0.04 * (hash1(k * 7 + step_t) - 0.5)
        ri = r_inner * (0.78 + 0.44 * hash1(k * 13 + step_t))
        ro = r_outer * (0.88 + 0.22 * hash1(k * 17))
        w = (1.6 + 2.8 * hash1(k * 29)) * s
        c.line(cx + math.cos(ang) * ri, cy + math.sin(ang) * ri, cx + math.cos(ang) * ro, cy + math.sin(ang) * ro, color=col, width=w)


def draw_boiling_poly(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    fill: Color | None,
    stroke: Color = "#160F24",
    width: float = 6.5,
    t: float = 0.0,
    amp: float = 2.4,
    seed: int = 1,
) -> None:
    """Resamples polygon vertices on 8fps step noise to create thick boiling adult-swim outlines."""
    if len(pts) < 3:
        return
    step = int(t * 8.0)
    boil_pts: list[tuple[float, float]] = []
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        dist = math.hypot(x1 - x0, y1 - y0)
        subs = max(1, min(8, int(dist / (22.0 * c.scale))))
        nx = -(y1 - y0) / max(1.0, dist)
        ny = (x1 - x0) / max(1.0, dist)
        for j in range(subs):
            u = j / subs
            px = lerp(x0, x1, u)
            py = lerp(y0, y1, u)
            off = (hash1(seed * 97 + i * 31 + j * 11 + step * 17) - 0.5) * 2.0 * amp * c.scale
            boil_pts.append((px + nx * off, py + ny * off))
    c.polygon(boil_pts, fill=fill, stroke=stroke, width=width)


def draw_offreg_poly(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    fill: Color,
    ink: Color = "#221F1D",
    width: float = 3.5,
    dx: float = 5.0,
    dy: float = 4.0,
    t: float = 0.0,
    seed: int = 1,
) -> None:
    """1950s UPA off-register print: flat color shifted down-right, broken ink line on top."""
    s = c.scale
    step = int(t * 12)
    jdx = (dx + (hash1(step * 3 + seed) - 0.5) * 2.0) * s
    jdy = (dy + (hash1(step * 5 + seed) - 0.5) * 2.0) * s
    fill_pts = [(x + jdx, y + jdy) for x, y in pts]
    c.polygon(fill_pts, fill=fill)
    n = len(pts)
    for i in range(n):
        if hash1(i * 19 + seed) < 0.14:
            continue
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        w = width * (0.78 + 0.44 * hash1(i * 13 + seed))
        c.line(x0, y0, x1, y1, color=ink, width=w)


def draw_brass_pin(c: Canvas, cx: float, cy: float, r: float) -> None:
    """3D-looking brass split-pin paper fastener."""
    s = c.scale
    c.circle(cx + 2 * s, cy + 2 * s, r, fill=(24, 18, 12, 110))
    c.circle(cx, cy, r, fill="#D8A73A", stroke="#38250D", width=max(1.5, 2.0 * s))
    c.line(cx - r * 0.65, cy - r * 0.15, cx + r * 0.65, cy + r * 0.15, color="#5C3D12", width=max(1.2, 1.8 * s))
    c.circle(cx - r * 0.28, cy - r * 0.28, r * 0.24, fill="#FFF1B0")


def draw_engraved_map_bg(c: Canvas, x: float, y: float, w: float, h: float, t: float = 0.0) -> None:
    """19th-century printed atlas surface with graticule lines, stippled seas & scalloped coastlines."""
    s = c.scale
    c.rect(x, y, w, h, fill="#EFE3C6", stroke="#2C2115", width=3.0 * s)
    # Graticule lines
    for i in range(1, 7):
        gx = x + (w * i) / 7.0
        c.line(gx, y, gx, y + h, color=(135, 116, 86, 100), width=1.1 * s)
    for j in range(1, 5):
        gy = y + (h * j) / 5.0
        c.line(x, gy, x + w, gy, color=(135, 116, 86, 100), width=1.1 * s)
    # Engraved coastal landmass polygons
    west_land = [
        (x, y + h * 0.12), (x + w * 0.26, y + h * 0.18), (x + w * 0.34, y + h * 0.38),
        (x + w * 0.28, y + h * 0.62), (x + w * 0.38, y + h * 0.85), (x, y + h),
    ]
    east_land = [
        (x + w, y), (x + w * 0.68, y), (x + w * 0.60, y + h * 0.28),
        (x + w * 0.69, y + h * 0.56), (x + w * 0.62, y + h * 0.86), (x + w, y + h * 0.92),
    ]
    c.polygon(west_land, fill="#E0CEAA", stroke="#2E2318", width=2.4 * s)
    c.polygon(east_land, fill="#DDD0B4", stroke="#2E2318", width=2.4 * s)
    # Compass rose bottom left
    rcx, rcy, rr = x + w * 0.12, y + h * 0.82, 34 * s
    c.circle(rcx, rcy, rr, stroke="#3C2D1E", width=1.6 * s)
    c.polygon([(rcx, rcy - rr * 1.15), (rcx + rr * 0.22, rcy), (rcx, rcy + rr * 1.15), (rcx - rr * 0.22, rcy)], fill="#3C2D1E")
    c.polygon([(rcx - rr * 1.15, rcy), (rcx, rcy + rr * 0.22), (rcx + rr * 1.15, rcy), (rcx, rcy - rr * 0.22)], fill="#C28D38", stroke="#3C2D1E", width=1.2 * s)


def draw_manga_screentone(
    c: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    spacing: float = 12.0,
    radius: float = 2.6,
    ink: Color = "#121212",
    alpha: float = 0.55,
) -> None:
    """Fast tiled Ben-Day halftone screentone fill inside a panel rectangle."""
    ix0, iy0 = max(0, int(round(x0))), max(0, int(round(y0)))
    ix1, iy1 = min(c.w, int(round(x1))), min(c.h, int(round(y1)))
    if ix1 <= ix0 or iy1 <= iy0:
        return
    sp = max(4, int(round(spacing * c.scale)))
    rr = max(1.0, radius * c.scale)
    yy, xx = np.mgrid[iy0:iy1, ix0:ix1]
    row_idx = (yy // sp) % 2
    ox = ((xx + row_idx * (sp // 2)) % sp) - sp * 0.5
    oy = (yy % sp) - sp * 0.5
    mask = (ox * ox + oy * oy) <= (rr * rr)
    col = parse_color(ink, alpha)
    c.sync_to_buf()
    dst = c.buf[iy0:iy1, ix0:ix1, :3].astype(np.float32)
    a = col[3] / 255.0
    src = np.array(col[:3], dtype=np.float32)
    dst[mask] = dst[mask] * (1.0 - a) + src * a
    c.buf[iy0:iy1, ix0:ix1, :3] = np.clip(dst, 0, 255).astype(np.uint8)
    c.sync_from_buf()


class PixelFrameBuffer:
    """Authentic 320x180 pixel art framebuffer scaled 6x nearest-neighbor onto 1920x1080 Canvas."""

    def __init__(self, pw: int = 320, ph: int = 180) -> None:
        self.pw = pw
        self.ph = ph
        self.img = Image.new("RGB", (pw, ph), (16, 16, 36))
        self.draw = ImageDraw.Draw(self.img)

    def clear(self, rgb: tuple[int, int, int]) -> None:
        self.draw.rectangle([0, 0, self.pw - 1, self.ph - 1], fill=rgb)

    def bayer_sky(self, y0: int, y1: int, top_rgb: tuple[int, int, int], bot_rgb: tuple[int, int, int], bands: int = 4) -> None:
        """Ordered 4x4 Bayer dithered vertical gradient (never smooth blending)."""
        arr = np.array(self.img, dtype=np.uint8)
        y0c = max(0, y0)
        y1c = min(self.ph, y1)
        if y1c <= y0c:
            return
        yy = np.arange(y0c, y1c)[:, None]
        xx = np.arange(self.pw)[None, :]
        t_val = (yy - y0c) / max(1, (y1c - y0c))
        bayer = _BAYER4[yy % 4, xx % 4]
        idx = np.clip(np.floor(t_val * (bands - 1) + bayer + 0.5), 0, bands - 1) / max(1, bands - 1)
        c0 = np.array(top_rgb, dtype=np.float32)
        c1 = np.array(bot_rgb, dtype=np.float32)
        col = c0[None, None, :] * (1.0 - idx[..., None]) + c1[None, None, :] * idx[..., None]
        arr[y0c:y1c, :, :] = np.clip(col, 0, 255).astype(np.uint8)
        self.img = Image.fromarray(arr, mode="RGB")
        self.draw = ImageDraw.Draw(self.img)

    def rect(self, x: int, y: int, w: int, h: int, fill: tuple[int, int, int] | None = None, outline: tuple[int, int, int] | None = None) -> None:
        self.draw.rectangle([int(x), int(y), int(x + w - 1), int(y + h - 1)], fill=fill, outline=outline)

    def poly(self, pts: Sequence[tuple[int, int]], fill: tuple[int, int, int] | None = None, outline: tuple[int, int, int] | None = None) -> None:
        self.draw.polygon([(int(x), int(y)) for x, y in pts], fill=fill, outline=outline)

    def pix(self, x: int, y: int, col: tuple[int, int, int]) -> None:
        if 0 <= x < self.pw and 0 <= y < self.ph:
            self.draw.point((int(x), int(y)), fill=col)

    def draw_sprite(self, x: int, y: int, rows: Sequence[str], pal: dict[str, tuple[int, int, int]], scale: int = 1, flip_x: bool = False) -> None:
        for ry, row in enumerate(rows):
            rlen = len(row)
            for rx, ch in enumerate(row):
                if ch in pal:
                    px = (rlen - 1 - rx) if flip_x else rx
                    self.rect(x + px * scale, y + ry * scale, scale, scale, fill=pal[ch])

    def palette_fade_sepia(self, amount: float, protect_colors: Iterable[tuple[int, int, int]] = ()) -> None:
        """Remaps framebuffer toward 8-bit/sepia tone while exempting protected scarf/heart RGBs."""
        if amount <= 0.01:
            return
        arr = np.array(self.img, dtype=np.float32)
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        sepia = np.stack([np.clip(lum * 1.08 + 20, 0, 255), np.clip(lum * 0.92 + 10, 0, 255), np.clip(lum * 0.68, 0, 255)], axis=2)
        out = arr * (1.0 - amount) + sepia * amount
        for pr, pg, pb in protect_colors:
            mask = (np.abs(arr[:, :, 0] - pr) < 8) & (np.abs(arr[:, :, 1] - pg) < 8) & (np.abs(arr[:, :, 2] - pb) < 8)
            out[mask] = arr[mask]
        self.img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")
        self.draw = ImageDraw.Draw(self.img)

    def blit_to(self, c: Canvas) -> None:
        scaled = self.img.resize((c.w, c.h), resample=Image.NEAREST)
        c.buf[:, :, :3] = np.array(scaled, dtype=np.uint8)
        c.buf[:, :, 3] = 255
        c.sync_from_buf()


def apply_tilt_shift_blur(c: Canvas, focus_y0: float = 0.36, focus_y1: float = 0.68) -> None:
    """HD-2D tilt-shift shallow DOF blur above and below a crisp miniature focal strip."""
    c.sync_to_buf()
    h, w = c.h, c.w
    small = Image.fromarray(c.buf[:, :, :3], mode="RGB").resize((max(64, w // 12), max(36, h // 12)), resample=Image.BILINEAR)
    blurred = np.array(small.resize((w, h), resample=Image.BILINEAR), dtype=np.float32)
    sharp = c.buf[:, :, :3].astype(np.float32)
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    above = np.clip((focus_y0 - yy) / max(0.05, focus_y0), 0.0, 1.0)
    below = np.clip((yy - focus_y1) / max(0.05, 1.0 - focus_y1), 0.0, 1.0)
    mix = np.maximum(above, below) ** 1.1
    c.buf[:, :, :3] = np.clip(sharp * (1.0 - mix) + blurred * mix, 0, 255).astype(np.uint8)
    c.sync_from_buf()


def draw_candy_set(c: Canvas, base: Color, stripe: Color, pattern: str = "stripes", t: float = 0.0, floor_col: Color = "#2B213A") -> float:
    """Vector-only saturated candy set (diagonal stripes, polka dots, or sunburst) + crisp dark floor band."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=base)
    if pattern == "stripes":
        sw = 86.0 * s
        shift = (t * 72.0 * s) % (sw * 2)
        x = -c.h - sw * 2 + shift
        while x < c.w + c.h:
            pts = [(x, 0), (x + sw, 0), (x + sw - c.h * 0.42, c.h), (x - c.h * 0.42, c.h)]
            c.polygon(pts, fill=stripe)
            x += sw * 2
    elif pattern == "dots":
        sp = 110.0 * s
        shift = (t * 48.0 * s) % sp
        row = 0
        y = -sp * 0.5
        while y < c.h * 0.85:
            x = (row % 2) * sp * 0.5 - sp + shift
            while x < c.w + sp:
                c.circle(x, y, 24.0 * s, fill=stripe)
                x += sp
            y += sp * 0.85
            row += 1
    else:  # sunburst
        cx, cy = c.w * 0.5, c.h * 0.48
        rad = c.w * 0.95
        rays = 14
        rot = t * 0.25
        for k in range(rays):
            a0 = rot + (k / rays) * math.tau
            a1 = rot + ((k + 0.48) / rays) * math.tau
            c.polygon([(cx, cy), (cx + math.cos(a0) * rad, cy + math.sin(a0) * rad), (cx + math.cos(a1) * rad, cy + math.sin(a1) * rad)], fill=stripe)
    fy = c.h * 0.72
    c.rect(0, fy, c.w, c.h - fy, fill=floor_col)
    c.line(0, fy, c.w, fy, color="#16141A", width=max(3.5, 7.5 * s))
    return fy


def draw_toy_mascot(
    c: Canvas,
    cx: float,
    fy: float,
    r: float,
    body_col: Color,
    belly_col: Color,
    accessory: str = "hat",
    jump_y: float = 0.0,
    squash: float = 0.0,
    arms_up: bool = False,
    ink: Color = "#16141A",
) -> None:
    """Thick-ink toy mascot with hard 10px offset shadow, belly patch, arms, and accessory."""
    s = c.scale
    w = max(3.5, 7.5 * s)
    rx = r * (1.0 + 0.16 * squash)
    ry = r * (1.0 - 0.14 * squash)
    cy = fy - ry - jump_y
    # Floor shadow ellipse (hard)
    sh_sc = clamp(1.0 - jump_y / (r * 2.5), 0.45, 1.0)
    c.ellipse(cx + 4 * s, fy + 6 * s, rx * 0.85 * sh_sc, r * 0.18 * sh_sc, fill="#16141A")
    # Hard offset body shadow
    c.ellipse(cx + 9 * s, cy + 9 * s, rx, ry, fill=ink)
    # Main body
    c.ellipse(cx, cy, rx, ry, fill=body_col, stroke=ink, width=w)
    # Belly patch
    c.ellipse(cx, cy + ry * 0.25, rx * 0.62, ry * 0.54, fill=belly_col, stroke=ink, width=w * 0.7)
    # Eyes + mouth
    c.ellipse(cx - rx * 0.30, cy - ry * 0.20, r * 0.12, r * 0.18, fill=ink)
    c.ellipse(cx + rx * 0.30, cy - ry * 0.20, r * 0.12, r * 0.18, fill=ink)
    c.circle(cx - rx * 0.33, cy - ry * 0.25, r * 0.045, fill="#FFFFFF")
    c.circle(cx + rx * 0.27, cy - ry * 0.25, r * 0.045, fill="#FFFFFF")
    c.arc(cx, cy - ry * 0.04, r * 0.22, 15, 165, color=ink, width=w * 0.75)
    # Arms
    arm_y = cy - ry * 0.10
    dy = -ry * 0.65 if arms_up else ry * 0.28
    c.polyline([(cx - rx * 0.92, arm_y), (cx - rx * 1.28, arm_y + dy)], color=ink, width=w * 1.15)
    c.polyline([(cx + rx * 0.92, arm_y), (cx + rx * 1.28, arm_y + dy)], color=ink, width=w * 1.15)
    # Accessory
    if accessory == "chef":
        c.rect(cx - r * 0.38, cy - ry - r * 0.34, r * 0.76, r * 0.36, fill="#FFFFFF", stroke=ink, width=w * 0.85, radius=8 * s)
        c.circle(cx - r * 0.25, cy - ry - r * 0.38, r * 0.26, fill="#FFFFFF", stroke=ink, width=w * 0.8)
        c.circle(cx + r * 0.25, cy - ry - r * 0.38, r * 0.26, fill="#FFFFFF", stroke=ink, width=w * 0.8)
        c.circle(cx, cy - ry - r * 0.48, r * 0.30, fill="#FFFFFF", stroke=ink, width=w * 0.8)
    elif accessory == "crown":
        c.polygon(
            [(cx - r * 0.42, cy - ry + 4 * s), (cx - r * 0.48, cy - ry - r * 0.38), (cx - r * 0.16, cy - ry - r * 0.12), (cx, cy - ry - r * 0.44), (cx + r * 0.16, cy - ry - r * 0.12), (cx + r * 0.48, cy - ry - r * 0.38), (cx + r * 0.42, cy - ry + 4 * s)],
            fill="#FFD11A", stroke=ink, width=w * 0.85,
        )
    elif accessory == "antenna":
        c.line(cx, cy - ry, cx, cy - ry - r * 0.38, color=ink, width=w * 0.9)
        c.circle(cx, cy - ry - r * 0.42, r * 0.16, fill="#FF3B5C", stroke=ink, width=w * 0.8)
