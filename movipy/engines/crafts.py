"""Batch 1: Traditional Crafts medium engines (ink-wash, shadow-puppet, ukiyoe, papercut-red, paper-lantern, stained-glass, gilded-illumination)."""
from __future__ import annotations

import math

import numpy as np

from ..canvas import Canvas, Color, parse_color
from ..math import TAU, clamp, eo, hash1, lerp

_SUBSTRATE_CACHE: dict[tuple[str, int, int], np.ndarray] = {}


def _cached_rice_paper(w: int, h: int, base_rgb: tuple[int, int, int] = (242, 236, 222), vig: float = 0.22) -> np.ndarray:
    key = (f"rice_{base_rgb[0]}_{base_rgb[1]}_{base_rgb[2]}_{int(vig * 100)}", w, h)
    arr = _SUBSTRATE_CACHE.get(key)
    if arr is not None:
        return arr
    yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    mottle = (
        np.sin(xx * 5.2 + 0.7) * np.cos(yy * 4.1 - 0.3) * 0.55
        + np.sin((xx + yy) * 11.3) * 0.28
        + np.cos((xx - yy * 1.4) * 19.7) * 0.17
    )
    rng = np.random.default_rng(42)
    fibres = rng.uniform(-1.0, 1.0, size=(h, w)).astype(np.float32) * 0.35
    r2 = xx * xx + yy * yy
    v_mask = 1.0 - vig * np.clip(r2 * 0.55, 0.0, 1.0)
    mod = (1.0 + mottle * 0.045 + fibres * 0.025) * v_mask
    out = np.empty((h, w, 4), dtype=np.uint8)
    for ch in range(3):
        out[:, :, ch] = np.clip(base_rgb[ch] * mod, 0, 255).astype(np.uint8)
    out[:, :, 3] = 255
    _SUBSTRATE_CACHE[key] = out
    return out


def _cached_woodgrain_washi(w: int, h: int) -> np.ndarray:
    key = ("washi_wood", w, h)
    arr = _SUBSTRATE_CACHE.get(key)
    if arr is not None:
        return arr
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    grain_u = yy * 34.0 + np.sin(xx * 6.0) * 1.4 + np.cos(xx * 13.0 + yy * 5.0) * 0.6
    band = np.sin(grain_u * math.pi) * 0.028 + np.sin(yy * 18.0) * 0.015
    rng = np.random.default_rng(77)
    fleck = (rng.uniform(0.0, 1.0, (h, w)) > 0.992).astype(np.float32) * -0.08
    mod = 1.0 + band + fleck
    out = np.empty((h, w, 4), dtype=np.uint8)
    base = (238, 226, 198)
    for ch in range(3):
        out[:, :, ch] = np.clip(base[ch] * mod, 0, 255).astype(np.uint8)
    out[:, :, 3] = 255
    _SUBSTRATE_CACHE[key] = out
    return out


def _soft_glow(buf: np.ndarray, cx: float, cy: float, rx: float, ry: float, rgb: tuple[int, int, int], strength: float) -> None:
    if strength <= 0.01 or rx < 1.0 or ry < 1.0:
        return
    h, w, _ = buf.shape
    x0, x1 = max(0, int(cx - rx)), min(w, int(cx + rx) + 1)
    y0, y1 = max(0, int(cy - ry)), min(h, int(cy + ry) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    xs = ((np.arange(x0, x1, dtype=np.float32) - cx) / rx)[None, :]
    ys = ((np.arange(y0, y1, dtype=np.float32) - cy) / ry)[:, None]
    mask = np.clip(1.0 - (xs * xs + ys * ys), 0.0, 1.0)
    a = (mask * mask * float(clamp(strength)))[:, :, None]
    patch = buf[y0:y1, x0:x1, :3].astype(np.float32)
    col = np.array(rgb, dtype=np.float32)[None, None, :]
    buf[y0:y1, x0:x1, :3] = np.clip(patch * (1.0 - a) + col * a, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# 1. CHINESE INK WASH (ink-wash)
# ---------------------------------------------------------------------------

def ink_rice_paper(c: Canvas) -> None:
    np.copyto(c.buf, _cached_rice_paper(c.w, c.h, (242, 236, 222), vig=0.22))
    c.sync_from_buf()


def ink_vermilion_seal(c: Canvas, x: float, y: float, size: float = 42.0, stamp_p: float = 1.0, label: str = "इ") -> None:
    if stamp_p <= 0.01:
        return
    s = c.scale * size
    u = eo(clamp(stamp_p))
    sz = s * lerp(1.25, 1.0, u)
    pts = [
        (x - sz * 0.5, y - sz * 0.5),
        (x + sz * 0.5, y - sz * 0.48),
        (x + sz * 0.48, y + sz * 0.5),
        (x - sz * 0.49, y + sz * 0.47),
    ]
    c.polygon(pts, fill=parse_color("#B02E22", 0.92 * u), stroke=parse_color("#8B1C14", 0.9 * u), width=max(1.2, 2.0 * c.scale))
    c.text(label, x, y, size=max(14, size * 0.56), color="#F2ECDE", role="hi_serif", bold=True, alpha=u, shadow=None)


def ink_sumi_mountains(c: Canvas, px: float = 0.0, cy_base: float | None = None, reveal: float = 1.0) -> None:
    s = c.scale
    base_y = c.h * 0.62 if cy_base is None else cy_base
    # Far misty range (qing ~0.18) + Mid range (dan ~0.34) + Near crag (zhong ~0.60)
    layers = [
        (0.18, 0.22, 220 * s, (165, 170, 174), 0.35),
        (0.45, 0.35, 180 * s, (96, 100, 104), 0.46),
        (0.85, 0.68, 145 * s, (42, 40, 38), 0.62),
    ]
    for idx, (par, alpha, amp, rgb, xoff) in enumerate(layers):
        pts = [(0.0, base_y)]
        n = 16
        for k in range(n + 1):
            u = k / n
            wx = u * c.w
            peak = math.exp(-((u - (0.30 + idx * 0.22) + (px * par) / max(1.0, c.w)) ** 2) * 18.0) * amp
            ridge = math.sin(u * 14.0 + idx * 2.1 + px * par * 0.002) * 26.0 * s
            jag = (hash1(k * 17 + idx * 31) - 0.5) * 18.0 * s
            pts.append((wx, base_y - (peak + max(0.0, ridge) + jag) * clamp(reveal)))
        pts.append((c.w, base_y + 16 * s))
        pts.append((0.0, base_y + 16 * s))
        c.polygon(pts, fill=(rgb[0], rgb[1], rgb[2], int(255 * alpha * clamp(reveal))))
        if idx == 2 and reveal > 0.3:
            # Axe-cut brush texture & moss dots on near ridge only
            for m in range(7):
                mx = c.w * (0.12 + m * 0.12) - (px * par * 0.25) % (c.w * 0.3)
                my = base_y - (35 + 48 * hash1(m + 9)) * s
                c.line(mx, my, mx + 24 * s, my + 32 * s, color=(30, 28, 26, int(190 * reveal)), width=max(1.5, 4.0 * s))
                c.circle(mx + 6 * s, my - 6 * s, 4.5 * s, fill=(22, 20, 18, int(225 * reveal)))


def ink_loaded_brush(
    c: Canvas,
    pts: list[tuple[float, float]],
    base_w: float = 16.0,
    dry: float = 0.0,
    alpha: float = 0.85,
    progress: float = 1.0,
) -> None:
    if len(pts) < 2 or progress <= 0.01:
        return
    n_lim = max(2, int(round(len(pts) * clamp(progress))))
    sub = pts[:n_lim]
    s = c.scale
    bristles = 6 if dry > 0.2 else 3
    for b in range(bristles):
        frac = (b / max(1, bristles - 1)) - 0.5
        b_pts = [(p[0] + frac * base_w * 0.45 * s, p[1] + frac * base_w * 0.45 * s) for p in sub]
        a_b = alpha * (1.0 if b == 0 else (0.55 if dry < 0.3 else 0.72 * (1.0 - 0.5 * abs(frac))))
        w_b = max(1.2, base_w * s * (0.28 if dry > 0.35 else 0.65))
        if dry > 0.35:
            # Flying-white bristle breaks
            for k in range(0, len(b_pts) - 1):
                if hash1(k * 13 + b * 7) > dry * 0.72:
                    c.line(b_pts[k][0], b_pts[k][1], b_pts[k + 1][0], b_pts[k + 1][1], color=(24, 22, 20, int(255 * a_b)), width=w_b)
        else:
            c.polyline(b_pts, color=(26, 24, 22, int(255 * a_b)), width=w_b)


def ink_water_ripples(c: Canvas, cx: float, cy: float, age: float) -> None:
    if age <= 0.0 or age > 2.4:
        return
    s = c.scale
    r = (14.0 + 78.0 * (age ** 0.6)) * s
    fade = clamp(1.0 - age / 2.4)
    c.arc(cx, cy, r, 15.0, 325.0, color=(40, 42, 44, int(175 * fade)), width=max(1.2, 2.4 * s))
    if age > 0.25:
        c.arc(cx, cy, r * 0.62, 45.0, 340.0, color=(55, 56, 58, int(115 * fade)), width=max(1.0, 1.6 * s))


def ink_xieyi_swordsman(c: Canvas, cx: float, cy: float, t: float, leap: float = 0.0, pose: str = "glide", scale: float = 1.0) -> None:
    s = c.scale * scale
    t2 = math.floor(t * 12.0) / 12.0
    bob = -math.sin(clamp(leap) * math.pi) * 32.0 * s
    by = cy + bob
    lean = 18.0 * s if pose == "glide" else (28.0 * s if pose == "strike" else 4.0 * s)
    # Pale robe mass + dark loaded back contour (on twos)
    robe = [
        (cx - 18 * s, by - 26 * s),
        (cx + 14 * s + lean * 0.4, by - 28 * s),
        (cx - 28 * s - abs(math.sin(t2 * 7.0)) * 18 * s, by + 34 * s),
        (cx - 52 * s, by + 22 * s),
    ]
    c.polygon(robe, fill=(62, 64, 66, 130))
    c.polyline([robe[0], robe[3], robe[2]], color=(22, 20, 19, 225), width=max(2.0, 4.2 * s))
    # Legs in burnt ink
    stride = math.sin(t2 * 10.0) * 16.0 * s
    c.line(cx - 8 * s, by + 20 * s, cx - 22 * s - stride, by + 48 * s, color="#191715", width=max(2.0, 4.0 * s))
    c.line(cx + 4 * s, by + 20 * s, cx + 24 * s + stride * 0.7, by + 42 * s, color="#191715", width=max(2.0, 4.0 * s))
    # Conical straw hat (kasa)
    hx, hy = cx + lean * 0.4, by - 38 * s
    c.polygon([(hx - 34 * s, hy + 4 * s), (hx + 2 * s, hy - 18 * s), (hx + 36 * s, hy + 6 * s)], fill=(48, 45, 42, 185), stroke="#181614", width=max(1.8, 3.4 * s))
    # Sword + ONLY vermilion accent: sword tassel!
    sx0, sy0 = cx + 10 * s, by - 12 * s
    sx1, sy1 = (cx + 76 * s, by - 32 * s) if pose != "strike" else (cx + 96 * s, by - 6 * s)
    c.line(sx0, sy0, sx1, sy1, color="#171513", width=max(1.8, 3.2 * s))
    tx, ty = sx0 - 10 * s, sy0 + 6 * s
    c.polyline([(tx, ty), (tx - 16 * s, ty + 14 * s + math.sin(t * 9.0) * 6 * s), (tx - 28 * s, ty + 22 * s)], color="#B02E22", width=max(2.2, 4.2 * s))


def ink_towering_wave(c: Canvas, cx: float, cy: float, split_p: float = 0.0, scale: float = 1.0) -> None:
    s = c.scale * scale
    sp = eo(clamp(split_p))
    up_dy = -sp * 110.0 * s
    up_dx = sp * 45.0 * s
    dn_dy = sp * 60.0 * s
    # Soft organic lower wash curve
    lower = [(cx - 240 * s, cy + 125 * s)]
    for k in range(13):
        u = k / 12.0
        wx = lerp(cx - 230 * s, cx + 235 * s, u)
        wy = cy + 85 * s - math.sin(u * math.pi) * (105 * s - dn_dy) + math.sin(u * 11.0) * 10 * s
        lower.append((wx, wy))
    lower.append((cx + 245 * s, cy + 125 * s))
    c.polygon(lower, fill=(84, 86, 90, int(105 * (1.0 - 0.35 * sp))))
    c.polyline(lower[1:-1], color=(24, 22, 20, 210), width=max(2.5, 6.0 * s))
    # Sweeping upper curled crest with inner wash
    crest = []
    for k in range(12):
        ang = lerp(2.5, -0.35, k / 11.0)
        rx = 135 * s * (1.0 - 0.25 * (k / 11.0))
        ry = 155 * s
        crest.append((cx + up_dx + math.cos(ang) * rx, cy - 35 * s + up_dy - math.sin(ang) * ry))
    fade = 1.0 - 0.6 * sp
    c.polygon(crest + [(cx + up_dx + 15 * s, cy - 55 * s + up_dy), (cx + up_dx - 95 * s, cy - 25 * s + up_dy)], fill=(48, 50, 52, int(135 * fade)))
    c.polyline(crest, color=(18, 16, 15, int(235 * fade)), width=max(3.5, 9.0 * s))
    if sp > 0.04:
        for k in range(14):
            ang = -0.9 + k * 0.22
            dist = (75 + sp * 195 * (0.45 + hash1(k + 5))) * s
            c.circle(cx + math.cos(ang) * dist, cy - 55 * s + math.sin(ang) * dist * 0.65 + sp * 48 * s, (3.2 + 3.2 * hash1(k)) * s, fill=(24, 22, 20, int(205 * fade)))


# ---------------------------------------------------------------------------
# 2. SHADOW PUPPETRY (shadow-puppet)
# ---------------------------------------------------------------------------

def shadow_cloth_screen(c: Canvas, lamps_lit: int = 10, t: float = 0.0, heat: float = 1.0) -> None:
    s = c.scale
    n = max(1, min(10, int(lamps_lit)))
    flicker = 1.0 + 0.045 * math.sin(t * 23.0) + 0.03 * math.cos(t * 11.7)
    # Warm hide base bleached brighter when 10 lamps burn
    exp = (0.48 + 0.52 * (n / 10.0)) * flicker
    r_base = int(clamp(226 * exp + 48 * (n / 10.0) * heat, 28, 255))
    g_base = int(clamp(172 * exp + 52 * (n / 10.0) * heat, 20, 250))
    b_base = int(clamp(96 * exp + 58 * (n / 10.0) * heat, 12, 232))
    c.clear((r_base, g_base, b_base))
    c.sync_to_buf()
    # Warm backlit radial oil-lamp hotspot on stretched translucent hide
    _soft_glow(c.buf, c.w * 0.5, c.h * 0.44, c.w * 0.60, c.h * 0.58, (255, 244, 206), strength=clamp(0.30 + 0.48 * (n / 10.0)))
    c.sync_from_buf()
    c.grid(112.0 * s, color=(90, 58, 24, 10), width=1.0)


def shadow_sun_crow(c: Canvas, cx: float, cy: float, r: float, t: float, drop_p: float = 0.0) -> None:
    s = c.scale
    dp = clamp(drop_p)
    py = cy + dp * c.h * 0.72
    rot = t * 0.45 + dp * 3.8
    fade = 1.0 - dp * 0.9
    if fade <= 0.04:
        return
    # Flame-tongue rim
    pts = []
    spikes = 14
    for k in range(spikes * 2):
        ang = rot + k * (TAU / (spikes * 2))
        rad = (r * 1.38 if k % 2 == 0 else r * 0.94) * s
        pts.append((cx + math.cos(ang) * rad, py + math.sin(ang) * rad))
    c.polygon(pts, fill=parse_color("#D9541C", 0.92 * fade), stroke=parse_color("#1A100A", fade), width=max(1.5, 2.5 * s))
    c.circle(cx, py, r * 0.78 * s, fill=parse_color("#DC9D1E", 0.95 * fade), stroke=parse_color("#1A100A", fade), width=max(1.5, 2.5 * s))
    # Dark 3-legged crow inside
    flap = math.sin(t * 14.0) * 8.0 * s
    crow = [
        (cx - r * 0.45 * s, py - flap),
        (cx - r * 0.10 * s, py - r * 0.28 * s),
        (cx + r * 0.36 * s, py - r * 0.12 * s),
        (cx + r * 0.18 * s, py + r * 0.25 * s),
        (cx - r * 0.25 * s, py + r * 0.28 * s),
    ]
    c.polygon(crow, fill=parse_color("#1A100A", fade))


def shadow_hou_yi(c: Canvas, cx: float, cy: float, t: float, aim_deg: float = -24.0, draw_p: float = 0.7, scale: float = 1.0) -> None:
    s = c.scale * scale
    ink = "#1A100A"
    ang = math.radians(aim_deg)
    plume = math.sin(t * 7.5) * 14.0 * s
    # Jade & vermilion translucent hide torso + open-cut filigree
    c.polygon([(cx - 32 * s, cy + 48 * s), (cx - 12 * s, cy + 125 * s), (cx - 38 * s, cy + 128 * s)], fill="#22647E", stroke=ink, width=2.5 * s)
    c.polygon([(cx + 18 * s, cy + 48 * s), (cx + 46 * s, cy + 124 * s), (cx + 18 * s, cy + 128 * s)], fill="#22647E", stroke=ink, width=2.5 * s)
    torso = [(cx - 34 * s, cy - 38 * s), (cx + 34 * s, cy - 38 * s), (cx + 40 * s, cy + 54 * s), (cx - 40 * s, cy + 54 * s)]
    c.polygon(torso, fill="#B8211A", stroke=ink, width=3.0 * s)
    c.polygon([(cx - 26 * s, cy - 36 * s), (cx + 26 * s, cy - 36 * s), (cx + 18 * s, cy - 10 * s), (cx - 18 * s, cy - 10 * s)], fill="#2F8A5C", stroke=ink, width=2.2 * s)
    # Quiver & head + helmet plumes
    c.rect(cx - 44 * s, cy - 42 * s, 16 * s, 46 * s, fill="#C98A26", stroke=ink, width=2.0 * s)
    hx, hy = cx + 4 * s, cy - 66 * s
    c.circle(hx, hy, 25 * s, fill="#E2BD80", stroke=ink, width=2.8 * s)
    c.polygon([(hx - 24 * s, hy - 8 * s), (hx + 2 * s, hy - 42 * s), (hx + 26 * s, hy - 8 * s)], fill="#DC9D1E", stroke=ink, width=2.5 * s)
    c.polyline([(hx - 6 * s, hy - 40 * s), (hx - 54 * s, hy - 74 * s + plume), (hx - 98 * s, hy - 56 * s - plume * 0.5)], color="#B8211A", width=max(2.0, 5.0 * s))
    # Procedural curved bow & nocked arrow
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    gx, gy = cx + ux * 74 * s, cy - 18 * s + uy * 74 * s
    top_b = (gx - ux * 16 * s + nx * 58 * s, gy - uy * 16 * s + ny * 58 * s)
    bot_b = (gx - ux * 16 * s - nx * 58 * s, gy - uy * 16 * s - ny * 58 * s)
    nock = (gx - ux * (22 + 44 * clamp(draw_p)) * s, gy - uy * (22 + 44 * clamp(draw_p)) * s)
    c.polyline([top_b, (gx + ux * 12 * s, gy + uy * 12 * s), bot_b], color="#C98A26", width=max(2.5, 5.5 * s))
    c.polyline([top_b, nock, bot_b], color="#1A100A", width=max(1.2, 2.0 * s))
    c.line(nock[0], nock[1], gx + ux * 36 * s, gy + uy * 36 * s, color="#4A2612", width=max(2.0, 3.2 * s))


def shadow_lacquer_stage(c: Canvas, pillar_x: float | None = None) -> None:
    s = c.scale
    # Lacquer frame border & carved lintel
    c.rect(0, 0, c.w, 34 * s, fill="#1A100A", stroke="#B8211A", width=3.0 * s)
    c.rect(0, 0, 28 * s, c.h, fill="#1A100A", stroke="#B8211A", width=2.5 * s)
    c.rect(c.w - 28 * s, 0, 28 * s, c.h, fill="#1A100A", stroke="#B8211A", width=2.5 * s)
    if pillar_x is not None:
        c.rect(pillar_x - 42 * s, 0, 84 * s, c.h, fill="#120B07", stroke="#5B1B14", width=3.0 * s)


def shadow_backstage_lamps(c: Canvas, lit_idx: int = 4, t: float = 0.0) -> None:
    s = c.scale
    c.clear("#120D09")
    c.rect(0, c.h * 0.14, c.w, c.h * 0.62, fill="#2A1E14", stroke="#5C3B1E", width=3.0 * s)
    # 10 hanging dish lamps: 9 snuffed with curling smoke, 1 burning bright!
    c.sync_to_buf()
    lx_lit = c.w * (0.12 + lit_idx * 0.084)
    _soft_glow(c.buf, lx_lit, c.h * 0.44, 210 * s, 180 * s, (255, 194, 92), strength=0.58)
    c.sync_from_buf()
    for k in range(10):
        lx = c.w * (0.12 + k * 0.084)
        ly = c.h * 0.48
        c.line(lx, c.h * 0.14, lx, ly, color="#6E553A", width=2.0 * s)
        c.polygon([(lx - 22 * s, ly), (lx + 22 * s, ly), (lx + 12 * s, ly + 12 * s), (lx - 12 * s, ly + 12 * s)], fill="#8C6239", stroke="#1A100A", width=1.8 * s)
        if k == lit_idx:
            flick = math.sin(t * 18.0) * 4.0 * s
            c.polygon([(lx, ly - 32 * s + flick), (lx + 10 * s, ly - 4 * s), (lx - 10 * s, ly - 4 * s)], fill="#FFD166")
            c.circle(lx, ly - 12 * s, 6 * s, fill="#FFF8EB")
        else:
            # Thin curling smoke wisp
            pts = [(lx + math.sin(t * 3.0 + j * 0.8 + k) * 7 * s, ly - j * 14 * s) for j in range(1, 6)]
            c.polyline(pts, color=(185, 180, 172, 95), width=max(1.2, 2.2 * s))


# ---------------------------------------------------------------------------
# 3. UKIYO-E (ukiyoe)
# ---------------------------------------------------------------------------

def ukiyoe_sheet(c: Canvas, mount: bool = True) -> None:
    np.copyto(c.buf, _cached_woodgrain_washi(c.w, c.h))
    c.sync_from_buf()
    if mount:
        s = c.scale
        c.rect(24 * s, 20 * s, c.w - 48 * s, c.h - 40 * s, stroke="#231F1C", width=3.4 * s)
        c.rect(18 * s, 14 * s, c.w - 36 * s, c.h - 28 * s, stroke="#231F1C", width=1.3 * s)


def ukiyoe_mountain(c: Canvas, cx: float, cy: float, w_scale: float = 1.0, dawn_beni: float = 0.0) -> None:
    s = c.scale * w_scale
    left = [(cx - 260 * s, cy), (cx - 140 * s, cy - 55 * s), (cx - 60 * s, cy - 135 * s), (cx - 22 * s, cy - 172 * s)]
    right = [(cx + 20 * s, cy - 174 * s), (cx + 68 * s, cy - 132 * s), (cx + 150 * s, cy - 52 * s), (cx + 275 * s, cy)]
    body = left + right
    fill_col = "#B8412F" if dawn_beni > 0.5 else "#1D3A66"
    c.polygon(body, fill=fill_col, stroke="#231F1C", width=max(1.8, 3.0 * c.scale))
    # Right-side Prussian dark shade
    c.polygon([(cx + 6 * s, cy - 173 * s), (cx + 20 * s, cy - 174 * s), (cx + 275 * s, cy), (cx + 55 * s, cy)], fill="#13284A")
    # 7 pointed snowcap gullies
    snow = [(cx - 22 * s, cy - 172 * s), (cx + 20 * s, cy - 174 * s), (cx + 62 * s, cy - 134 * s)]
    for k in range(7):
        u = 1.0 - (k / 6.0)
        sx = lerp(cx - 56 * s, cx + 56 * s, u)
        drop = (22 + 34 * hash1(k * 9 + 3)) * s
        snow.append((sx, cy - 134 * s + drop))
    snow.append((cx - 58 * s, cy - 134 * s))
    c.polygon(snow, fill="#EEE2C6", stroke="#231F1C", width=max(1.2, 2.0 * c.scale))


def ukiyoe_traveller(c: Canvas, x: float, y: float, step_t: float, hat_off: bool = False, scale: float = 1.0) -> None:
    s = c.scale * scale
    bob = abs(math.sin(step_t * 6.0)) * 5.0 * s
    by = y - bob
    # Indigo kimono + ochre obi + staff + conical kasa hat
    c.polygon([(x - 16 * s, by - 26 * s), (x + 16 * s, by - 26 * s), (x + 22 * s, by + 26 * s), (x - 22 * s, by + 26 * s)], fill="#2C4A70", stroke="#231F1C", width=2.2 * s)
    c.rect(x - 15 * s, by - 2 * s, 30 * s, 10 * s, fill="#CF9F4A", stroke="#231F1C", width=1.6 * s)
    c.line(x - 8 * s, by + 26 * s, x - 12 * s, by + 48 * s, color="#1D2C44", width=4.5 * s)
    c.line(x + 8 * s, by + 26 * s, x + 14 * s, by + 48 * s, color="#1D2C44", width=4.5 * s)
    c.line(x + 26 * s, by - 30 * s, x + 30 * s, by + 48 * s, color="#4A321C", width=3.0 * s)
    if hat_off:
        c.circle(x, by - 38 * s, 11 * s, fill="#8DB0C6", stroke="#231F1C", width=2.0 * s)
        c.polygon([(x - 26 * s, by + 4 * s), (x - 6 * s, by - 6 * s), (x - 10 * s, by + 18 * s)], fill="#CF9F4A", stroke="#231F1C", width=2.0 * s)
    else:
        c.polygon([(x - 32 * s, by - 26 * s), (x, by - 50 * s), (x + 32 * s, by - 26 * s)], fill="#CF9F4A", stroke="#231F1C", width=2.4 * s)


def ukiyoe_wave(c: Canvas, rise_p: float = 0.5, crash_p: float = 0.0) -> None:
    s = c.scale
    rp = eo(clamp(rise_p))
    cp = clamp(crash_p)
    crest_x = lerp(c.w * 0.25, c.w * 0.50, rp) + cp * 180 * s
    crest_y = lerp(c.h * 0.58, c.h * 0.06, rp) + cp * 130 * s
    # Smooth curved Prussian-blue wave bands
    for idx, (col, dy) in enumerate((("#4D6F98", 0.0), ("#1D3A66", 44 * s), ("#0F2344", 94 * s))):
        poly = [(0.0, c.h)]
        for k in range(11):
            u = k / 10.0
            wx = lerp(0.0, crest_x + 40 * s, u)
            wy = lerp(c.h * 0.66, crest_y + 18 * s, eo(u)) + dy * (1.0 - 0.55 * u)
            poly.append((wx, wy))
        poly.extend([
            (crest_x + 115 * s, crest_y + 42 * s + dy * 0.6),
            (crest_x + 45 * s, crest_y + 150 * s + dy * 0.8),
            (crest_x + 125 * s, c.h * 0.68 + dy * 0.6),
            (c.w, c.h * 0.66 + dy * 0.6),
            (c.w, c.h),
        ])
        c.polygon(poly, fill=col, stroke="#231F1C" if idx == 0 else None, width=2.8 * s)
    # 9 curled white foam talons
    for k in range(9):
        ang = -1.15 + k * 0.24 + cp * 0.35
        rx = crest_x + math.cos(ang) * (66 + k * 10) * s
        ry = crest_y + math.sin(ang) * (54 + k * 9) * s
        c.polygon(
            [(crest_x + 16 * s, crest_y + 16 * s), (rx, ry), (rx + 18 * s, ry + 24 * s)],
            fill="#FBF6E9",
            stroke="#231F1C",
            width=1.6 * s,
        )
    if cp > 0.05:
        for j in range(18):
            fx = lerp(c.w * 0.1, c.w * 0.9, hash1(j * 11))
            fy = lerp(c.h * 0.05, c.h * 0.85, hash1(j * 19 + 3))
            c.circle(fx, fy, (16 + 58 * cp * hash1(j + 2)) * s, fill="#EEE2C6")


def ukiyoe_cartouche_label(c: Canvas, x: float, y: float, title_hi: str, title_en: str) -> None:
    s = c.scale
    w, h = 220 * s, 94 * s
    c.rect(x - w * 0.5, y - h * 0.5, w, h, fill="#F3E7C6", stroke="#231F1C", width=2.6 * s)
    c.rect(x - w * 0.5, y - h * 0.5, w, 24 * s, fill="#B8412F", stroke="#231F1C", width=2.0 * s)
    c.text(title_hi, x, y + 6 * s, size=24, color="#231F1C", role="hi_serif", bold=True, shadow=None)
    c.text(title_en, x, y + 32 * s, size=15, color="#4A4238", role="en_serif", shadow=None)


# ---------------------------------------------------------------------------
# 4. RED PAPER-CUT (papercut-red)
# ---------------------------------------------------------------------------

def papercut_scissors(c: Canvas, cx: float, cy: float, snip_phase: float, open_ang: float = 0.45) -> None:
    s = c.scale
    ang = abs(math.sin(snip_phase)) * open_ang
    for sign in (-1.0, 1.0):
        a = sign * ang
        ca, sa = math.cos(a), math.sin(a)
        blade = [
            (cx, cy),
            (cx + 150 * s * ca, cy + 150 * s * sa - sign * 12 * s),
            (cx + 185 * s * ca, cy + 185 * s * sa),
            (cx + 10 * s, cy + sign * 10 * s),
        ]
        c.polygon(blade, fill="#DCE2EA", stroke="#1C2446", width=2.5 * s)
        hx, hy = cx - 75 * s * ca, cy - 75 * s * sa + sign * 28 * s
        c.circle(hx, hy, 28 * s, stroke="#1C2446", width=7.0 * s)
    c.circle(cx, cy, 8 * s, fill="#D9A93F", stroke="#1C2446", width=2.0 * s)


def papercut_rosette(c: Canvas, cx: float, cy: float, radius: float, petals: int = 8, color: Color = "#D2201F", glow: float = 0.0) -> None:
    s = c.scale
    r = radius * s
    if glow > 0.02:
        c.sync_to_buf()
        _soft_glow(c.buf, cx, cy, r * 2.2, r * 2.2, (255, 196, 110), strength=0.52 * clamp(glow))
        _soft_glow(c.buf, cx, cy, r * 1.15, r * 1.15, (255, 246, 214), strength=0.68 * clamp(glow))
        c.sync_from_buf()
    # Sawtooth scalloped outer ring + 8 lantern petals
    pts = []
    for k in range(petals * 4):
        ang = k * (TAU / (petals * 4))
        rad = r * (1.02 if k % 2 == 0 else 0.84)
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    c.polygon(pts, fill=color, stroke="#8A0C20", width=2.4 * s)
    c.circle(cx, cy, r * 0.24, fill="#FFF6D6" if glow > 0.2 else "#F2E8D0", stroke="#8A0C20", width=2.0 * s)
    for k in range(petals):
        ang = k * (TAU / petals)
        lx = cx + math.cos(ang) * r * 0.56
        ly = cy + math.sin(ang) * r * 0.56
        c.circle(lx, ly, r * 0.14, fill="#FFC46E" if glow > 0.2 else "#F2E8D0", stroke="#8A0C20", width=1.6 * s)


def papercut_nian_beast(c: Canvas, cx: float, cy: float, rise_p: float = 1.0, dazzle_p: float = 0.0) -> None:
    s = c.scale
    rp = eo(clamp(rise_p))
    y_off = (1.0 - rp) * 140 * s
    col = "#B00F26"
    # Sawtooth ridge back standing up into beast silhouette
    body = [
        (cx - 210 * s, cy + 110 * s + y_off),
        (cx - 160 * s, cy - 35 * s + y_off),
        (cx - 110 * s, cy - 75 * s + y_off),
        (cx - 65 * s, cy - 30 * s + y_off),
        (cx - 15 * s, cy - 95 * s + y_off),
        (cx + 45 * s, cy - 45 * s + y_off),
        (cx + 125 * s, cy - 115 * s + y_off),
        (cx + 195 * s, cy - 55 * s + y_off),
        (cx + 175 * s, cy + 110 * s + y_off),
    ]
    c.polygon(body, fill=col, stroke="#1C2446", width=3.0 * s)
    # Glowing eye or squint X when dazzled by rosette
    ex, ey = cx + 135 * s, cy - 68 * s + y_off
    if dazzle_p > 0.35:
        c.line(ex - 16 * s, ey - 10 * s, ex + 14 * s, ey + 8 * s, color="#FFF6D6", width=4.0 * s)
        c.line(ex - 16 * s, ey + 8 * s, ex + 14 * s, ey - 10 * s, color="#FFF6D6", width=4.0 * s)
    else:
        c.polygon([(ex - 16 * s, ey), (ex + 2 * s, ey - 14 * s), (ex + 20 * s, ey), (ex + 2 * s, ey + 12 * s)], fill="#FFD166")


# ---------------------------------------------------------------------------
# 5. PAPER-CUT LIGHTBOX (paper-lantern)
# ---------------------------------------------------------------------------

def lightbox_strata(c: Canvas, palette: tuple[Color, Color, Color, Color], px: float = 0.0) -> None:
    s = c.scale
    c.gradient_v(palette[0], palette[1])
    for idx, (col, par, y_rat) in enumerate(((palette[1], 0.25, 0.48), (palette[2], 0.55, 0.62), (palette[3], 0.90, 0.74))):
        pts = [(0.0, c.h)]
        for k in range(13):
            u = k / 12.0
            wy = c.h * y_rat - (48 + 42 * hash1(idx * 17 + k)) * s * (0.6 + 0.4 * math.sin(u * 9.0 + px * par * 0.002 + idx))
            pts.append((u * c.w, wy))
        pts.append((c.w, c.h))
        c.polygon(pts, fill=col, stroke="#060916", width=max(1.5, 2.2 * s))


def lightbox_night_train(c: Canvas, x_head: float, y_rail: float, lit_cars: int = 7, beam_on: bool = True, scale: float = 1.0) -> None:
    s = c.scale * scale
    if beam_on:
        cone = [(x_head, y_rail - 18 * s), (x_head + 280 * s, y_rail - 95 * s), (x_head + 280 * s, y_rail + 30 * s)]
        c.polygon(cone, fill=(255, 213, 144, 72))
    # Locomotive + 7 carriages with individual lit warm windows
    c.rect(x_head - 86 * s, y_rail - 42 * s, 88 * s, 38 * s, fill="#11162B", stroke="#2C3B66", width=2.0 * s)
    c.rect(x_head - 28 * s, y_rail - 58 * s, 14 * s, 18 * s, fill="#11162B")
    c.circle(x_head - 4 * s, y_rail - 22 * s, 7 * s, fill="#FFD590" if beam_on else "#2C3B66")
    for k in range(7):
        cx0 = x_head - 178 * s - k * 92 * s
        c.rect(cx0, y_rail - 38 * s, 84 * s, 34 * s, fill="#131934", stroke="#2C3B66", width=1.8 * s)
        lit = k < lit_cars
        w_col = "#FFC46A" if lit else "#1E2646"
        for w_i in range(3):
            c.rect(cx0 + (10 + w_i * 24) * s, y_rail - 28 * s, 16 * s, 14 * s, fill=w_col)
    c.line(0, y_rail, c.w, y_rail, color="#243058", width=3.5 * s)


def lightbox_station_halt(c: Canvas, x: float, y: float, name: str, lamp_on: bool = True) -> None:
    s = c.scale
    if x < -140 * s or x > c.w + 140 * s:
        return
    if lamp_on:
        c.sync_to_buf()
        _soft_glow(c.buf, x + 56 * s, y - 58 * s, 96 * s, 96 * s, (255, 196, 106), strength=0.45)
        c.sync_from_buf()
    c.polygon([(x - 54 * s, y), (x - 54 * s, y - 48 * s), (x, y - 74 * s), (x + 54 * s, y - 48 * s), (x + 54 * s, y)], fill="#10162E", stroke="#2C3B66", width=1.8 * s)
    c.rect(x - 24 * s, y - 34 * s, 18 * s, 18 * s, fill="#FFC46A" if lamp_on else "#1D2444")
    c.rect(x + 8 * s, y - 34 * s, 18 * s, 18 * s, fill="#FFC46A" if lamp_on else "#1D2444")
    # Platform lamp post + elevated station signboard (clear of rail)
    c.line(x + 56 * s, y, x + 56 * s, y - 62 * s, color="#243058", width=3.0 * s)
    c.circle(x + 56 * s, y - 62 * s, 7 * s, fill="#FFD590" if lamp_on else "#2C3B66")
    c.rect(x - 46 * s, y + 12 * s, 92 * s, 22 * s, fill="#F3E7C6", stroke="#1B2650", width=1.6 * s, radius=3.0 * s)
    c.text(name, x, y + 23 * s, size=13, color="#151A40", role="mono", bold=True, shadow=None)


def lightbox_hanging_ticket(c: Canvas, cx: float, cy: float, swing_t: float, origin_hi: str, origin_en: str) -> None:
    s = c.scale
    ang = math.sin(swing_t * 4.5) * math.exp(-swing_t * 0.9) * 0.14
    dx = math.sin(ang) * 90 * s
    c.line(cx, 0, cx + dx, cy - 82 * s, color="#B7A98B", width=2.0 * s)
    pw, ph = 360 * s, 164 * s
    tx, ty = cx + dx - pw * 0.5, cy - ph * 0.5
    c.rect(tx, ty, pw, ph, fill="#F3E7C6", stroke="#1F1A14", width=2.5 * s, radius=6.0 * s)
    c.rect(tx + 10 * s, ty + 10 * s, pw - 20 * s, ph - 20 * s, stroke="#8E7952", width=1.3 * s)
    c.text("PINE HALT  →  SEA END", cx + dx, cy - 42 * s, size=18, color="#8A232B", role="mono", bold=True, shadow=None)
    c.text(origin_hi, cx + dx, cy - 4 * s, size=34, color="#1D1A16", role="hi_sans", bold=True, shadow=None)
    c.text(origin_en, cx + dx, cy + 36 * s, size=22, color="#4A4236", role="en_serif", shadow=None)


# ---------------------------------------------------------------------------
# 6. STAINED GLASS (stained-glass)
# ---------------------------------------------------------------------------

def stained_glass_lancets(
    c: Canvas,
    sun_u: float = 0.25,
    crack_p: float = 0.0,
    mend_p: float = 0.0,
    night_p: float = 0.0,
) -> None:
    s = c.scale
    c.clear("#17161A")
    # Stone ashlar mortar lines
    c.grid(86.0 * s, color=(65, 62, 58, 40), width=1.4)
    lead = "#1D1F23"
    # Rose Sun Wheel overhead
    rx, ry, rr = c.w * 0.5, c.h * 0.14, 92 * s
    rose_lit = clamp(1.0 - night_p * 0.85)
    c.circle(rx, ry, rr, fill=parse_color("#1D3A9C", 0.35 + 0.65 * rose_lit), stroke=lead, width=6.0 * s)
    for k in range(8):
        ang = k * (TAU / 8.0)
        p_col = "#A8101C" if k % 2 == 0 else "#DC9A22"
        c.polygon(
            [(rx, ry), (rx + math.cos(ang - 0.25) * rr * 0.9, ry + math.sin(ang - 0.25) * rr * 0.9), (rx + math.cos(ang + 0.25) * rr * 0.9, ry + math.sin(ang + 0.25) * rr * 0.9)],
            fill=parse_color(p_col, 0.25 + 0.75 * rose_lit),
            stroke=lead,
            width=4.0 * s,
        )
    c.circle(rx, ry, rr * 0.26, fill=parse_color("#FF9A2A", 0.2 + 0.8 * rose_lit), stroke=lead, width=5.0 * s)

    # 4 Gothic Lancets
    lancet_cols = (
        ("#1D3A9C", "#7FA2CF", "#DC9A22"),
        ("#2F7F36", "#6B7A22", "#7FA2CF"),
        ("#DC9A22", "#A8101C", "#7A4E24"),
        ("#A8101C", "#632A63", "#FF9A2A"),
    )
    lw = c.w * 0.155
    gap = c.w * 0.032
    x_start = c.w * 0.5 - (2 * lw + 1.5 * gap)
    y_top, y_bot = c.h * 0.25, c.h * 0.76
    for i in range(4):
        lx = x_start + i * (lw + gap)
        u_pos = (i + 0.5) / 4.0
        dist = abs(u_pos - sun_u)
        lit = clamp(1.0 - dist * 2.5) * (1.0 - night_p)
        if i == 3 and (crack_p > 0.05 or night_p > 0.1):
            lit = max(lit, 0.95)  # Pane IV holds the amber ember at night!
        c1, c2, c3 = lancet_cols[i]
        dim = 0.22 + 0.78 * lit
        # Pointed lancet outline + quarry diamonds
        arch = [(lx, y_bot), (lx, y_top + 48 * s), (lx + lw * 0.5, y_top), (lx + lw, y_top + 48 * s), (lx + lw, y_bot)]
        c.polygon(arch, fill=parse_color(c1, dim), stroke=lead, width=6.0 * s)
        c.polygon([(lx + 14 * s, y_top + 72 * s), (lx + lw - 14 * s, y_top + 72 * s), (lx + lw * 0.5, y_bot - 22 * s)], fill=parse_color(c2, dim), stroke=lead, width=4.5 * s)
        c.circle(lx + lw * 0.5, (y_top + y_bot) * 0.52, lw * 0.26, fill=parse_color(c3, dim), stroke=lead, width=4.5 * s)
        if i == 3 and crack_p > 0.02:
            # Ember glowing inside Pane IV + 9 jagged white crack lines
            ex, ey = lx + lw * 0.5, (y_top + y_bot) * 0.52
            c.circle(ex, ey, lw * 0.20, fill="#FF9A2A", stroke="#FFF6D6", width=2.5 * s)
            if crack_p > 0.05 and mend_p < 0.85:
                for ck in range(9):
                    ca = ck * (TAU / 9.0) + 0.3
                    cl = lw * (0.28 + 0.32 * hash1(ck + 7)) * clamp(crack_p)
                    c.line(ex, ey, ex + math.cos(ca) * cl, ey + math.sin(ca) * cl, color="#FFFFFF" if mend_p < 0.3 else "#DC9A22", width=max(1.5, 3.0 * s))


def stained_glass_floor_duel(c: Canvas, t: float, clash_p: float) -> None:
    s = c.scale
    c.clear("#252328")
    c.grid(96.0 * s, color=(95, 90, 82, 55), width=2.0)
    # Stretched colored floor projections of knight & dragon with lead seams
    cx, cy = c.w * 0.5, c.h * 0.48
    sh = math.sin(clash_p * math.pi) * 45 * s
    c.polygon([(cx - 280 * s + sh, cy - 110 * s), (cx - 40 * s + sh, cy - 160 * s), (cx - 75 * s + sh, cy + 130 * s), (cx - 260 * s + sh, cy + 115 * s)], fill=(29, 58, 156, 175), stroke="#1D1F23", width=5.0 * s)
    c.polygon([(cx + 15 * s - sh, cy - 150 * s), (cx + 290 * s - sh, cy - 110 * s), (cx + 250 * s - sh, cy + 125 * s), (cx + 45 * s - sh, cy + 135 * s)], fill=(168, 16, 28, 180), stroke="#1D1F23", width=5.0 * s)
    c.circle(cx, cy - 10 * s, (42 + 26 * math.sin(t * 9.0)) * s, fill=(255, 154, 42, 165), stroke="#1D1F23", width=4.0 * s)


# ---------------------------------------------------------------------------
# 7. GILDED ILLUMINATION (gilded-illumination)
# ---------------------------------------------------------------------------

def illumination_ground(c: Canvas, px: float = 0.0) -> None:
    s = c.scale
    c.clear("#171E30")
    # Scalloped azure medieval nebula clouds with crisp gold trim
    for k in range(5):
        cx = ((k * 360 + 180) * s + px * 0.35) % (c.w + 260 * s) - 130 * s
        cy = c.h * (0.14 + 0.07 * (k % 2))
        c.circle(cx - 26 * s, cy + 4 * s, 24 * s, fill="#243B6B", stroke="#4C6FA8", width=1.4 * s)
        c.circle(cx + 26 * s, cy + 4 * s, 22 * s, fill="#243B6B", stroke="#4C6FA8", width=1.4 * s)
        c.circle(cx, cy - 8 * s, 30 * s, fill="#2B4880", stroke="#688DC4", width=1.4 * s)
    c.polygon([(0, c.h * 0.72), (c.w * 0.32, c.h * 0.56), (c.w * 0.64, c.h * 0.66), (c.w, c.h * 0.44), (c.w, c.h), (0, c.h)], fill="#3E3654", stroke="#110E1B", width=2.5 * s)


def illumination_gold_sun(c: Canvas, cx: float, cy: float, r: float, lit_p: float = 0.0, rake_t: float = 0.0) -> None:
    s = c.scale
    lp = clamp(lit_p)
    if lp > 0.05:
        c.sync_to_buf()
        _soft_glow(c.buf, cx, cy, r * 2.6 * s, r * 2.6 * s, (242, 198, 86), strength=0.52 * lp)
        c.sync_from_buf()
    base_col = "#E5B84B" if lp > 0.4 else ("#7A632A" if rake_t > 0.1 else "#3D331B")
    # Alternating straight & wavy rays
    for k in range(16):
        ang = k * (TAU / 16.0)
        ray_lit = lp > (k / 16.0) * 0.85
        col = "#E5B84B" if ray_lit else "#3D331B"
        r1 = r * (1.75 if k % 2 == 0 else 1.48) * s
        c.polygon([(cx + math.cos(ang - 0.06) * r * s, cy + math.sin(ang - 0.06) * r * s), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1), (cx + math.cos(ang + 0.06) * r * s, cy + math.sin(ang + 0.06) * r * s)], fill=col, stroke="#1A1510", width=1.6 * s)
    c.circle(cx, cy, r * s, fill=base_col, stroke="#B91C1C", width=3.5 * s)
    # Delicate gold-leaf stippled inner rings instead of heavy black grid lines
    c.circle(cx, cy, r * 0.72 * s, stroke=(255, 236, 172, int(110 + 90 * lp)), width=1.6 * s)
    c.circle(cx, cy, r * 0.42 * s, stroke=(156, 114, 34, 95), width=1.2 * s)


def illumination_pilgrim(c: Canvas, x: float, y: float, halo_p: float = 0.0, scale: float = 1.0) -> None:
    s = c.scale * scale
    if halo_p > 0.02:
        c.circle(x, y - 42 * s, 32 * s * clamp(halo_p), fill="#E5B84B", stroke="#B91C1C", width=2.2 * s)
    # Ultramarine cloak + vermilion robe + lifted gold lamp
    c.polygon([(x - 20 * s, y + 36 * s), (x - 14 * s, y - 22 * s), (x + 14 * s, y - 22 * s), (x + 22 * s, y + 36 * s)], fill="#B91C1C", stroke="#171210", width=2.2 * s)
    c.polygon([(x - 22 * s, y + 30 * s), (x - 14 * s, y - 22 * s), (x, y - 12 * s), (x - 6 * s, y + 32 * s)], fill="#1D3A9C", stroke="#171210", width=2.0 * s)
    c.circle(x + 2 * s, y - 34 * s, 12 * s, fill="#F3D9B5", stroke="#171210", width=2.0 * s)
    c.circle(x + 26 * s, y - 18 * s, 9 * s, fill="#FFBA3A", stroke="#E5B84B", width=2.2 * s)


def illumination_border(c: Canvas, grow_p: float = 1.0) -> None:
    gp = eo(clamp(grow_p))
    if gp <= 0.02:
        return
    s = c.scale
    bw = 26 * s * gp
    c.rect(0, 0, c.w, bw, fill="#B91C1C", stroke="#E5B84B", width=2.2 * s)
    c.rect(0, c.h - bw, c.w, bw, fill="#B91C1C", stroke="#E5B84B", width=2.2 * s)
    c.rect(0, 0, bw, c.h, fill="#1D3A9C", stroke="#E5B84B", width=2.2 * s)
    c.rect(c.w - bw, 0, bw, c.h, fill="#1D3A9C", stroke="#E5B84B", width=2.2 * s)
    for cx, cy in ((bw, bw), (c.w - bw, bw), (bw, c.h - bw), (c.w - bw, c.h - bw)):
        c.circle(cx, cy, 16 * s * gp, fill="#E5B84B", stroke="#B91C1C", width=2.0 * s)
