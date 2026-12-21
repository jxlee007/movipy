"""Watercolor Brush substrate, variable-width flying-white stroke engine, pooled wash helpers, and Numba compositors."""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFilter

from ..canvas import Canvas, Color, parse_color
from ..math import clamp, hash1, lerp

INK_RGB = (43, 37, 32)  # #2B2520 warm near-black
INK2_RGB = (61, 49, 41)  # #3D3129 brown bark/stem ink
PAPER_RGB = (241, 233, 218)  # #F1E9DA warm cotton paper

_PAPER_CACHE: dict[tuple[int, int, int], np.ndarray] = {}
_HALO_CACHE: dict[tuple[int, int, int], np.ndarray] = {}


@njit(parallel=True, cache=True)
def _blend_rgba_nb(
    dst_rgb: np.ndarray,
    src_rgba: np.ndarray,
    dx: int,
    dy: int,
    alpha_scale: float,
) -> None:
    dh, dw, _ = dst_rgb.shape
    sh, sw, _ = src_rgba.shape
    x0 = max(0, dx)
    y0 = max(0, dy)
    x1 = min(dw, dx + sw)
    y1 = min(dh, dy + sh)
    if x0 >= x1 or y0 >= y1:
        return
    a_fac = alpha_scale / 255.0
    for y in prange(y0, y1):
        sy = y - dy
        for x in range(x0, x1):
            sx = x - dx
            sa = src_rgba[sy, sx, 3]
            if sa == 0:
                continue
            a = sa * a_fac
            if a >= 0.998:
                dst_rgb[y, x, 0] = src_rgba[sy, sx, 0]
                dst_rgb[y, x, 1] = src_rgba[sy, sx, 1]
                dst_rgb[y, x, 2] = src_rgba[sy, sx, 2]
            else:
                ia = 1.0 - a
                dst_rgb[y, x, 0] = np.uint8(min(255.0, src_rgba[sy, sx, 0] * a + dst_rgb[y, x, 0] * ia + 0.5))
                dst_rgb[y, x, 1] = np.uint8(min(255.0, src_rgba[sy, sx, 1] * a + dst_rgb[y, x, 1] * ia + 0.5))
                dst_rgb[y, x, 2] = np.uint8(min(255.0, src_rgba[sy, sx, 2] * a + dst_rgb[y, x, 2] * ia + 0.5))


@njit(parallel=True, cache=True)
def _blend_rgba_sheared_nb(
    dst_rgb: np.ndarray,
    src_rgba: np.ndarray,
    dx: int,
    dy: int,
    alpha_scale: float,
    skew_x: float,
    anchor_y: float,
) -> None:
    dh, dw, _ = dst_rgb.shape
    sh, sw, _ = src_rgba.shape
    y0 = max(0, dy)
    y1 = min(dh, dy + sh)
    if y0 >= y1:
        return
    a_fac = alpha_scale / 255.0
    for y in prange(y0, y1):
        sy = y - dy
        shift = skew_x * (sy - anchor_y)
        shift_i = int(round(shift))
        # dst x = dx + sx - shift_i -> sx = x - dx + shift_i
        x0 = max(0, dx - shift_i)
        x1 = min(dw, dx - shift_i + sw)
        for x in range(x0, x1):
            sx = x - dx + shift_i
            if sx < 0 or sx >= sw:
                continue
            sa = src_rgba[sy, sx, 3]
            if sa == 0:
                continue
            a = sa * a_fac
            if a >= 0.998:
                dst_rgb[y, x, 0] = src_rgba[sy, sx, 0]
                dst_rgb[y, x, 1] = src_rgba[sy, sx, 1]
                dst_rgb[y, x, 2] = src_rgba[sy, sx, 2]
            else:
                ia = 1.0 - a
                dst_rgb[y, x, 0] = np.uint8(min(255.0, src_rgba[sy, sx, 0] * a + dst_rgb[y, x, 0] * ia + 0.5))
                dst_rgb[y, x, 1] = np.uint8(min(255.0, src_rgba[sy, sx, 1] * a + dst_rgb[y, x, 1] * ia + 0.5))
                dst_rgb[y, x, 2] = np.uint8(min(255.0, src_rgba[sy, sx, 2] * a + dst_rgb[y, x, 2] * ia + 0.5))


@njit(parallel=True, cache=True)
def _wavy_reveal_nb(dst_rgb: np.ndarray, paper_rgb: np.ndarray, front_x: np.ndarray, soft: float) -> None:
    h, w, _ = dst_rgb.shape
    inv_soft = 1.0 / soft
    for y in prange(h):
        fx = front_x[y]
        for x in range(w):
            m = (x - fx) * inv_soft
            if m <= 0.0:
                continue
            if m >= 1.0:
                dst_rgb[y, x, 0] = paper_rgb[y, x, 0]
                dst_rgb[y, x, 1] = paper_rgb[y, x, 1]
                dst_rgb[y, x, 2] = paper_rgb[y, x, 2]
            else:
                im = 1.0 - m
                dst_rgb[y, x, 0] = np.uint8(dst_rgb[y, x, 0] * im + paper_rgb[y, x, 0] * m + 0.5)
                dst_rgb[y, x, 1] = np.uint8(dst_rgb[y, x, 1] * im + paper_rgb[y, x, 1] * m + 0.5)
                dst_rgb[y, x, 2] = np.uint8(dst_rgb[y, x, 2] * im + paper_rgb[y, x, 2] * m + 0.5)


@njit(parallel=True, cache=True)
def _mist_erase_nb(
    dst_rgb: np.ndarray,
    paper_rgb: np.ndarray,
    y1_x: np.ndarray,
    y2_x: np.ndarray,
    soft1: float,
    soft2: float,
) -> None:
    h, w, _ = dst_rgb.shape
    inv1 = 1.0 / soft1
    inv2 = 1.0 / soft2
    for y in prange(h):
        for x in range(w):
            m1 = (y - y1_x[x]) * inv1
            if m1 < 0.0:
                m1 = 0.0
            elif m1 > 1.0:
                m1 = 1.0
            m1 *= 0.72

            m2 = (y - y2_x[x]) * inv2
            if m2 < 0.0:
                m2 = 0.0
            elif m2 > 1.0:
                m2 = 1.0

            cov = m1 if m1 > m2 else m2
            if cov <= 0.002:
                continue
            if cov >= 0.998:
                dst_rgb[y, x, 0] = paper_rgb[y, x, 0]
                dst_rgb[y, x, 1] = paper_rgb[y, x, 1]
                dst_rgb[y, x, 2] = paper_rgb[y, x, 2]
            else:
                ic = 1.0 - cov
                dst_rgb[y, x, 0] = np.uint8(dst_rgb[y, x, 0] * ic + paper_rgb[y, x, 0] * cov + 0.5)
                dst_rgb[y, x, 1] = np.uint8(dst_rgb[y, x, 1] * ic + paper_rgb[y, x, 1] * cov + 0.5)
                dst_rgb[y, x, 2] = np.uint8(dst_rgb[y, x, 2] * ic + paper_rgb[y, x, 2] * cov + 0.5)


@njit(parallel=True, cache=True)
def blend_band_radial_nb(
    dst_rgb: np.ndarray,
    band_rgba: np.ndarray,
    cx: float,
    cy: float,
    rad: float,
    soft: float,
    alpha_scale: float,
) -> None:
    """Fast Numba radial continent fill blend."""
    h, w, _ = dst_rgb.shape
    inv_soft = 1.0 / max(1.0, soft)
    a_fac = alpha_scale / 255.0
    use_rad = rad < (w * 0.90)
    for y in prange(h):
        dy = y - cy
        dy2 = dy * dy
        for x in range(w):
            ba = band_rgba[y, x, 3]
            if ba == 0:
                continue
            if use_rad:
                dx = x - cx
                dist = math.sqrt(dx * dx + dy2)
                r_m = (rad - dist) * inv_soft
                if r_m <= 0.0:
                    continue
                if r_m > 1.0:
                    r_m = 1.0
            else:
                r_m = 1.0
            a = ba * a_fac * r_m
            ia = 1.0 - a
            dst_rgb[y, x, 0] = np.uint8(min(255.0, band_rgba[y, x, 0] * a + dst_rgb[y, x, 0] * ia + 0.5))
            dst_rgb[y, x, 1] = np.uint8(min(255.0, band_rgba[y, x, 1] * a + dst_rgb[y, x, 1] * ia + 0.5))
            dst_rgb[y, x, 2] = np.uint8(min(255.0, band_rgba[y, x, 2] * a + dst_rgb[y, x, 2] * ia + 0.5))


def _value_noise_2d(h: int, w: int, grid_size: int, seed: int) -> np.ndarray:
    """Fast bilinear 2D deterministic value noise grid normalized to [-1, 1]."""
    rng = np.random.default_rng(seed)
    gh = max(2, grid_size)
    gw = max(2, int(round(grid_size * (w / max(1, h)))))
    coarse = rng.uniform(-1.0, 1.0, (gh, gw)).astype(np.float32)
    im = Image.fromarray(((coarse * 0.5 + 0.5) * 255.0).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BILINEAR)
    return (np.asarray(im, dtype=np.float32) / 127.5) - 1.0


def get_fibrous_paper(w: int, h: int, seed: int = 101) -> np.ndarray:
    """Warm cotton paper (#F1E9DA) with 3-octave mottle, 2,600 curved cellulose fibres, grain, and 5% vignette."""
    key = (int(w), int(h), int(seed))
    cached = _PAPER_CACHE.get(key)
    if cached is not None:
        return cached

    s = min(w / 1920.0, h / 1080.0)
    n1 = _value_noise_2d(h, w, 6, seed)
    n2 = _value_noise_2d(h, w, 16, seed + 17)
    n3 = _value_noise_2d(h, w, 42, seed + 53)
    mottle = n1 * 0.55 + n2 * 0.30 + n3 * 0.15

    rng = np.random.default_rng(seed + 99)
    grain = rng.uniform(-1.0, 1.0, (h, w)).astype(np.float32)
    yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    vig = 1.0 - 0.05 * np.clip((xx * xx + yy * yy) * 0.55, 0.0, 1.0)

    mod = (1.0 + mottle * 0.035 + grain * 0.012) * vig
    base = np.empty((h, w, 3), dtype=np.float32)
    for ch in range(3):
        base[:, :, ch] = np.clip(PAPER_RGB[ch] * mod, 0.0, 255.0)

    img = Image.fromarray(base.astype(np.uint8), mode="RGB").convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    n_fibres = max(650, int(round(2600 * (w * h) / (1920.0 * 1080.0))))
    for k in range(n_fibres):
        fx = float(rng.uniform(0, w))
        fy = float(rng.uniform(0, h))
        ang = float(rng.uniform(0, math.tau))
        flen = float(rng.uniform(5.0, 13.0)) * max(0.55, s)
        bend = float(rng.uniform(-2.6, 2.6)) * max(0.55, s)
        dx, dy = math.cos(ang), math.sin(ang)
        nx, ny = -dy, dx
        pts = [
            (fx - dx * flen * 0.5, fy - dy * flen * 0.5),
            (fx + nx * bend, fy + ny * bend),
            (fx + dx * flen * 0.5, fy + dy * flen * 0.5),
        ]
        col = (252, 247, 236, 18) if (k % 2 == 0) else (196, 184, 162, 16)
        dr.line(pts, fill=col, width=max(1, int(round(1.1 * s))))

    comp = Image.alpha_composite(img, ov).convert("RGB")
    arr = np.asarray(comp, dtype=np.uint8).copy()
    _PAPER_CACHE[key] = arr
    return arr


def paint_paper_ground_buf(dst_rgb: np.ndarray, seed: int = 101) -> None:
    """Copy cached fibrous cotton paper directly into raw RGB buffer (no PIL copy overhead)."""
    h, w, _ = dst_rgb.shape
    paper = get_fibrous_paper(w, h, seed=seed)
    np.copyto(dst_rgb[:, :, :3], paper)


def paint_paper_ground(c: Canvas, seed: int = 101) -> None:
    """Blit cached fibrous cotton paper across the full frame buffer and sync PIL canvas."""
    paint_paper_ground_buf(c.buf, seed=seed)
    c.buf[:, :, 3] = 255
    c.sync_from_buf()


def _subdivide_organic_curve(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Smooth quadratic/Chaikin spline interpolation so 3-5 control points never render as sharp diamonds."""
    if len(pts) == 3:
        p0, p1, p2 = pts
        out = []
        steps = 8
        for k in range(steps + 1):
            u = k / steps
            iu = 1.0 - u
            x = iu * iu * p0[0] + 2.0 * iu * u * p1[0] + u * u * p2[0]
            y = iu * iu * p0[1] + 2.0 * iu * u * p1[1] + u * u * p2[1]
            out.append((x, y))
        return out
    cur = list(pts)
    for _ in range(2):
        nxt: list[tuple[float, float]] = [cur[0]]
        for i in range(len(cur) - 1):
            a, b = cur[i], cur[i + 1]
            nxt.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            nxt.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        nxt.append(cur[-1])
        cur = nxt
    return cur


def _profile_mult(u: float, profile: str) -> float:
    u = clamp(u)
    if profile == "trunk":
        return lerp(1.0, 0.28, u**0.85)
    if profile == "tip":
        return math.sin(u * math.pi) ** 0.48 * lerp(1.0, 0.26, u)
    if profile == "leaf":
        return math.sin(u * math.pi) ** 0.78 * 1.12
    if profile == "even":
        taper = min(1.0, u * 7.0) * min(1.0, (1.0 - u) * 7.0)
        return 0.85 + 0.15 * taper
    return (0.45 + 0.65 * (math.sin(u * math.pi) ** 0.55)) * lerp(1.05, 0.40, u**1.4)


@dataclass(slots=True)
class WCStroke:
    pts: tuple[tuple[float, float], ...]
    width: float
    color: tuple[int, int, int]
    alpha: float = 0.58
    profile: str = "brush"
    bristles: int = 5
    seed: int = 1


def draw_wc_stroke(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]] | tuple[tuple[float, float], ...],
    width: float,
    color: Color | tuple[int, int, int],
    *,
    alpha: float = 0.58,
    profile: str = "brush",
    bristles: int = 5,
    progress: float = 1.0,
    scale: float = 1.0,
    seed: int = 1,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
) -> None:
    """Paint one translucent variable-width smooth ribbon stroke with rough edges and flying-white bristle tracks."""
    p = clamp(progress)
    if p <= 0.015 or len(pts) < 2:
        return

    rgb = parse_color(color)[:3] if not isinstance(color, tuple) else color[:3]

    # Smooth organic curve subdivision for natural botanical/brush strokes
    work_pts = list(pts)
    if profile in ("leaf", "brush", "tip", "trunk") and 3 <= len(work_pts) <= 6:
        work_pts = _subdivide_organic_curve(work_pts)

    segs_len = [0.0]
    total_len = 0.0
    for i in range(1, len(work_pts)):
        dx = work_pts[i][0] - work_pts[i - 1][0]
        dy = work_pts[i][1] - work_pts[i - 1][1]
        total_len += math.hypot(dx, dy)
        segs_len.append(total_len)
    if total_len < 0.5:
        return

    target_len = total_len * p
    sub: list[tuple[float, float]] = [(work_pts[0][0] * scale + offset_x, work_pts[0][1] * scale + offset_y)]
    for i in range(1, len(work_pts)):
        if segs_len[i] <= target_len:
            sub.append((work_pts[i][0] * scale + offset_x, work_pts[i][1] * scale + offset_y))
        else:
            l0, l1 = segs_len[i - 1], segs_len[i]
            f = (target_len - l0) / max(1e-5, l1 - l0)
            px = lerp(work_pts[i - 1][0], work_pts[i][0], f)
            py = lerp(work_pts[i - 1][1], work_pts[i][1], f)
            sub.append((px * scale + offset_x, py * scale + offset_y))
            break
    if len(sub) < 2:
        return

    w_base = max(1.4, width * scale)
    body_alpha = int(clamp(alpha * (0.62 if bristles > 0 else 0.85)) * 255.0)

    left_pts: list[tuple[float, float]] = []
    right_pts: list[tuple[float, float]] = []
    normals: list[tuple[float, float]] = []
    n_pts = len(sub)
    for i, (px, py) in enumerate(sub):
        if i == 0:
            tx, ty = sub[1][0] - px, sub[1][1] - py
        elif i == n_pts - 1:
            tx, ty = px - sub[i - 1][0], py - sub[i - 1][1]
        else:
            tx, ty = sub[i + 1][0] - sub[i - 1][0], sub[i + 1][1] - sub[i - 1][1]
        tlen = max(1e-5, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen
        normals.append((nx, ny))

        u = (i / max(1, n_pts - 1)) * p
        hw = w_base * 0.5 * _profile_mult(u, profile)
        r1 = 1.0 + (hash1(seed * 31 + i * 17) - 0.5) * 0.34
        r2 = 1.0 + (hash1(seed * 47 + i * 23) - 0.5) * 0.34
        left_pts.append((px + nx * hw * r1, py + ny * hw * r1))
        right_pts.append((px - nx * hw * r2, py - ny * hw * r2))

    poly = left_pts + list(reversed(right_pts))
    if body_alpha > 3 and len(poly) >= 3:
        draw.polygon(poly, fill=(rgb[0], rgb[1], rgb[2], body_alpha))

    if bristles > 0 and w_base >= 2.2:
        bristle_col_dark = (max(0, rgb[0] - 18), max(0, rgb[1] - 16), max(0, rgb[2] - 14))
        for b in range(bristles):
            b_u = (b + 0.5) / bristles - 0.5
            lat = b_u * 0.82 + (hash1(seed * 59 + b * 13) - 0.5) * 0.14
            early_end = 0.54 + 0.46 * hash1(seed * 71 + b * 19)
            b_alpha = int(clamp(alpha * (0.34 + 0.46 * hash1(seed * 83 + b * 29))) * 255.0)
            b_w = max(1, int(round(max(1.0, w_base * 0.10))))
            dash_run = 2 + int(hash1(seed * 97 + b * 31) * 4)
            gap_run = 1 + int(hash1(seed * 107 + b * 37) * 2)
            seg_pts: list[tuple[float, float]] = []
            for i, (px, py) in enumerate(sub):
                u_norm = (i / max(1, n_pts - 1)) * p
                if u_norm > early_end:
                    break
                nx, ny = normals[i]
                hw = w_base * 0.5 * _profile_mult(u_norm, profile)
                ox = px + nx * hw * lat
                oy = py + ny * hw * lat
                phase = (i + b * 3) % (dash_run + gap_run)
                if phase < dash_run:
                    seg_pts.append((ox, oy))
                else:
                    if len(seg_pts) >= 2:
                        draw.line(seg_pts, fill=(bristle_col_dark[0], bristle_col_dark[1], bristle_col_dark[2], b_alpha), width=b_w)
                    seg_pts = []
            if len(seg_pts) >= 2:
                draw.line(seg_pts, fill=(bristle_col_dark[0], bristle_col_dark[1], bristle_col_dark[2], b_alpha), width=b_w)


def draw_wc_stroke_list(
    draw: ImageDraw.ImageDraw,
    strokes: list[WCStroke],
    progress: float = 1.0,
    scale: float = 1.0,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
) -> None:
    """Paint an ordered stroke sequence so earlier strokes (trunks) complete before later canopy passes."""
    p = clamp(progress)
    if p <= 0.01 or not strokes:
        return
    n = len(strokes)
    span = clamp(4.0 / max(1.0, float(n)), 0.12, 0.50)
    for idx, st in enumerate(strokes):
        t0 = (idx / max(1, n)) * (1.0 - span * 0.65)
        loc = clamp((p - t0) / max(0.08, span))
        if loc > 0.01:
            draw_wc_stroke(
                draw,
                st.pts,
                st.width,
                st.color,
                alpha=st.alpha,
                profile=st.profile,
                bristles=st.bristles,
                progress=loc,
                scale=scale,
                seed=st.seed,
                offset_x=offset_x,
                offset_y=offset_y,
            )


def wash_poly(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    color: Color | tuple[int, int, int],
    *,
    alpha: float = 0.42,
    jitter: float = 6.0,
    scale: float = 1.0,
    seed: int = 1,
    edge_pool: bool = True,
) -> None:
    """3-pass jittered polygon wash producing authentic pooled pigment edges."""
    if len(pts) < 3:
        return
    rgb = parse_color(color)[:3] if not isinstance(color, tuple) else color[:3]
    pass_a = int(clamp((alpha / 3.0) * 1.55) * 255.0)
    edge_a = int(clamp(alpha * 0.52) * 255.0)
    edge_rgb = (max(0, rgb[0] - 24), max(0, rgb[1] - 20), max(0, rgb[2] - 16))
    j = jitter * scale
    for p_idx in range(3):
        jpts = [
            (
                px + (hash1(seed * 41 + p_idx * 19 + i * 7) - 0.5) * 2.0 * j,
                py + (hash1(seed * 53 + p_idx * 23 + i * 11) - 0.5) * 2.0 * j,
            )
            for i, (px, py) in enumerate(pts)
        ]
        draw.polygon(jpts, fill=(rgb[0], rgb[1], rgb[2], pass_a))
        if edge_pool and p_idx == 2 and len(jpts) >= 3:
            draw.line(jpts + [jpts[0]], fill=(edge_rgb[0], edge_rgb[1], edge_rgb[2], edge_a), width=max(1, int(round(1.8 * scale))))


def wash_blob(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: Color | tuple[int, int, int],
    *,
    alpha: float = 0.52,
    lobes: int = 12,
    scale: float = 1.0,
    seed: int = 1,
    edge_pool: bool = True,
) -> None:
    """Paint a multi-lobed organic scalloped botanical watercolor blotch (no diamond corners!)."""
    pts: list[tuple[float, float]] = []
    for k in range(lobes):
        ang = (k / lobes) * math.tau
        rad_mod = 0.78 + 0.34 * hash1(seed * 37 + k * 13) + 0.14 * math.sin(ang * 3.0 + seed)
        pts.append((cx + math.cos(ang) * rx * rad_mod, cy + math.sin(ang) * ry * rad_mod))
    wash_poly(draw, pts, color, alpha=alpha, jitter=max(2.0, min(rx, ry) * 0.14), scale=scale, seed=seed, edge_pool=edge_pool)


def stamp_rgba_sprite(
    dst_rgb: np.ndarray,
    sprite_rgba: np.ndarray,
    dx: int,
    dy: int,
    alpha: float = 1.0,
    skew_x: float = 0.0,
    anchor_y_frac: float = 1.0,
) -> None:
    """Fast Numba-accelerated alpha composite with optional zero-copy wind shear around root."""
    if alpha <= 0.01:
        return
    a = float(clamp(alpha))
    if abs(skew_x) > 0.001:
        _blend_rgba_sheared_nb(
            dst_rgb[:, :, :3],
            sprite_rgba,
            int(dx),
            int(dy),
            a,
            float(skew_x),
            float(sprite_rgba.shape[0] * anchor_y_frac),
        )
    else:
        _blend_rgba_nb(dst_rgb[:, :, :3], sprite_rgba, int(dx), int(dy), a)


def wavy_edge_x_reveal(dst_rgb: np.ndarray, paper_rgb: np.ndarray, rev_x: float, t: float, scale: float = 1.0) -> None:
    """Erase pixels strictly to the right of a wavy vertical brush-edge front back to raw paper."""
    h, w, _ = dst_rgb.shape
    if rev_x >= w + 80 * scale:
        return
    if rev_x <= -80 * scale:
        np.copyto(dst_rgb[:, :, :3], paper_rgb)
        return
    yy = np.arange(h, dtype=np.float32) / max(1.0, float(h))
    front = (rev_x + (np.sin(yy * 13.0 + t * 1.4) * 32.0 + np.sin(yy * 29.0 - t * 0.9) * 14.0) * scale).astype(np.float32)
    soft = max(8.0, 26.0 * scale)
    _wavy_reveal_nb(dst_rgb[:, :, :3], paper_rgb, front, float(soft))


def draw_rising_mist_erase(dst_rgb: np.ndarray, paper_rgb: np.ndarray, progress: float, t: float, scale: float = 1.0) -> None:
    """Two wavy paper-coloured mist layers rise from bottom to completely wash landscape back to blank paper."""
    p = clamp(progress)
    if p <= 0.005:
        return
    h, w, _ = dst_rgb.shape
    xx = np.arange(w, dtype=np.float32) / max(1.0, float(w))
    soft1 = max(16.0, 74.0 * scale)
    y1 = (h * (1.08 - 1.24 * p) + (np.sin(xx * 9.0 + t * 1.2) * 34.0 + np.cos(xx * 19.0) * 18.0) * scale).astype(np.float32)
    p2 = clamp((p - 0.14) / 0.86)
    y2 = (h * (1.10 - 1.28 * p2) + (np.sin(xx * 7.0 - t * 1.6 + 1.1) * 42.0 + np.sin(xx * 23.0) * 16.0) * scale).astype(np.float32)
    _mist_erase_nb(dst_rgb[:, :, :3], paper_rgb, y1, y2, float(soft1), float(soft1 * 0.75))


def soft_paper_halo_rect(c: Canvas, cx: float, cy: float, w: float, h: float, alpha: float = 0.80, radius: float = 18.0) -> None:
    """Paint a cached radially-feathered paper wash halo (pure paper RGB, zero grey fringe, <0.2ms)."""
    if alpha <= 0.02:
        return
    s = c.scale
    pad = max(14, int(round(36.0 * s)))
    bw = max(32, int(round(w)) + pad * 2)
    bh = max(24, int(round(h)) + pad * 2)
    rad_i = max(4, int(round(radius * s)))
    key = (bw // 4 * 4, bh // 4 * 4, rad_i)
    halo = _HALO_CACHE.get(key)
    if halo is None:
        kw, kh, _ = key
        # Blur ONLY the alpha mask over constant PAPER_RGB so edges never bleed dark grey!
        mask = Image.new("L", (kw, kh), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle([pad, pad, kw - pad, kh - pad], radius=rad_i, fill=230)
        mask = mask.filter(ImageFilter.GaussianBlur(radius=max(8.0, pad * 0.60)))
        im = Image.new("RGB", (kw, kh), PAPER_RGB).convert("RGBA")
        im.putalpha(mask)
        halo = np.asarray(im, dtype=np.uint8).copy()
        _HALO_CACHE[key] = halo
    c.sync_to_buf()
    dx = int(round(cx - halo.shape[1] * 0.5))
    dy = int(round(cy - halo.shape[0] * 0.5))
    _blend_rgba_nb(c.buf[:, :, :3], halo, dx, dy, float(clamp(alpha)))
    c._buf_dirty = True
