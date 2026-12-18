"""Batch 2: Painting & Sketch medium engines (12 bespoke substrates & props)."""
from __future__ import annotations

import math

import numpy as np

from ..canvas import Canvas, Color, parse_color
from ..math import TAU, clamp, eo, hash1, lerp

_SUBSTRATE_CACHE: dict[tuple[str, int, int], np.ndarray] = {}


def _cached_paper(key: str, w: int, h: int, base_rgb: tuple[int, int, int], amp: float = 0.045, dark_slate: bool = False) -> np.ndarray:
    ckey = (key, w, h)
    arr = _SUBSTRATE_CACHE.get(ckey)
    if arr is not None:
        return arr
    yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    mottle = np.sin(xx * 4.8 + 0.4) * np.cos(yy * 3.9 - 0.5) * 0.55 + np.sin((xx - yy) * 10.5) * 0.25
    rng = np.random.default_rng(abs(hash(key)) % 9973)
    tooth = rng.uniform(-1.0, 1.0, (h, w)).astype(np.float32) * 0.45
    vig = 1.0 - (0.16 if not dark_slate else 0.22) * np.clip((xx * xx + yy * yy) * 0.55, 0.0, 1.0)
    mod = (1.0 + (mottle * 0.6 + tooth * 0.4) * amp) * vig
    out = np.empty((h, w, 4), dtype=np.uint8)
    for ch in range(3):
        out[:, :, ch] = np.clip(base_rgb[ch] * mod, 0, 255).astype(np.uint8)
    out[:, :, 3] = 255
    _SUBSTRATE_CACHE[ckey] = out
    return out


def paper_ground(c: Canvas, key: str, base_rgb: tuple[int, int, int], amp: float = 0.05, dark_slate: bool = False) -> None:
    np.copyto(c.buf, _cached_paper(key, c.w, c.h, base_rgb, amp=amp, dark_slate=dark_slate))
    c.sync_from_buf()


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
    m = np.clip(1.0 - (xs * xs + ys * ys), 0.0, 1.0)
    a = (m * m * float(clamp(strength)))[:, :, None]
    patch = buf[y0:y1, x0:x1, :3].astype(np.float32)
    col = np.array(rgb, dtype=np.float32)[None, None, :]
    buf[y0:y1, x0:x1, :3] = np.clip(patch * (1.0 - a) + col * a, 0, 255).astype(np.uint8)


def wobbly_polyline(
    c: Canvas,
    pts: list[tuple[float, float]],
    color: Color,
    width: float = 3.5,
    wobble: float = 2.0,
    boil_t: float = 0.0,
    seed: int = 1,
    alpha: float = 1.0,
) -> None:
    if len(pts) < 2:
        return
    s = c.scale
    step_t = int(math.floor(boil_t * 12.0))
    out: list[tuple[float, float]] = []
    for i, (px, py) in enumerate(pts):
        dx = (hash1(i * 19 + seed * 7 + step_t * 3) - 0.5) * 2.0 * wobble * s
        dy = (hash1(i * 29 + seed * 11 + step_t * 5) - 0.5) * 2.0 * wobble * s
        out.append((px + dx, py + dy))
    c.polyline(out, color=parse_color(color, alpha), width=max(1.2, width * s))


# ---------------------------------------------------------------------------
# 1. CRAYON PICTURE BOOK (crayon-book)
# ---------------------------------------------------------------------------

def crayon_scribble_hatch(c: Canvas, x0: float, y0: float, w: float, h: float, color: Color, t: float, progress: float = 1.0, seed: int = 1) -> None:
    if progress <= 0.02:
        return
    s = c.scale
    cols = max(4, int(w / (18 * s)))
    lim = max(1, int(cols * clamp(progress)))
    pts = []
    for k in range(lim):
        u = k / max(1, cols - 1)
        px = x0 + u * w
        py = y0 + (0.0 if k % 2 == 0 else h) + (hash1(k + seed) - 0.5) * 8 * s
        pts.append((px, py))
    if len(pts) >= 2:
        wobbly_polyline(c, pts, color=color, width=10.5, wobble=2.2, boil_t=t, seed=seed, alpha=0.88)


def crayon_moon_face(c: Canvas, cx: float, cy: float, r: float, t: float, asleep: float = 0.0, scrunch: float = 0.0) -> None:
    s = c.scale
    rs = r * s
    # Round warm yellow wax moon with subtle directional crayon streaks + indigo boil contour
    c.circle(cx, cy, rs * 0.96, fill="#F5C63C")
    for k in range(-2, 3):
        c.line(cx - rs * 0.55, cy + k * rs * 0.24 - 6 * s, cx + rs * 0.55, cy + k * rs * 0.24 + 6 * s, color="#EAB52E", width=max(2.0, 5.0 * s))
    pts = [(cx + math.cos(a) * rs, cy + math.sin(a) * rs) for a in [k * TAU / 24.0 for k in range(25)]]
    wobbly_polyline(c, pts, "#2D3263", width=5.5, wobble=1.8, boil_t=t, seed=14)
    # Eyes & rosy blush
    c.circle(cx - rs * 0.42, cy + rs * 0.14, rs * 0.12, fill="#EE8EA4")
    c.circle(cx + rs * 0.42, cy + rs * 0.14, rs * 0.12, fill="#EE8EA4")
    if asleep > 0.35:
        for sx in (-1.0, 1.0):
            c.arc(cx + sx * rs * 0.34, cy - rs * 0.08, rs * 0.18, 15.0, 165.0, color="#2D3263", width=4.0 * s)
    elif scrunch > 0.2:
        c.line(cx - rs * 0.45, cy - rs * 0.18, cx - rs * 0.22, cy - rs * 0.06, color="#2D3263", width=4.0 * s)
        c.line(cx + rs * 0.45, cy - rs * 0.18, cx + rs * 0.22, cy - rs * 0.06, color="#2D3263", width=4.0 * s)
    else:
        c.circle(cx - rs * 0.34, cy - rs * 0.10, rs * 0.10, fill="#2D3263")
        c.circle(cx + rs * 0.34, cy - rs * 0.10, rs * 0.10, fill="#2D3263")
    c.arc(cx, cy + rs * 0.26, rs * 0.22, 20.0, 160.0, color="#2D3263", width=3.5 * s)


def crayon_wax_wash_sky(c: Canvas, wash_p: float, stars: list[tuple[float, float, float]], t: float) -> None:
    """Ultramarine watercolour wash sweeping left-to-right and revealing white-wax stars via wax resist!"""
    s = c.scale
    wp = eo(clamp(wash_p))
    if wp > 0.02:
        max_x = c.w * wp
        c.polygon([(0, 0), (max_x, 0), (max_x - 35 * s, c.h * 0.42), (max_x + 25 * s, c.h * 0.72), (0, c.h * 0.72)], fill=(38, 48, 112, 218))
        # Soft dark pooled brush edge
        c.polyline([(max_x, 0), (max_x - 35 * s, c.h * 0.42), (max_x + 25 * s, c.h * 0.72)], color=(22, 28, 72, 165), width=8.0 * s)
    for idx, (sx, sy, sr) in enumerate(stars):
        if sx <= c.w * wp + 16 * s:
            vis = clamp((c.w * wp - sx + 20 * s) / (60 * s))
            if vis > 0.05:
                r = sr * (0.85 + 0.25 * math.sin(t * 4.5 + idx)) * s * vis
                c.circle(sx, sy, r, fill="#FBFAF4")
                if idx % 4 == 0:
                    c.line(sx - r * 1.9, sy, sx + r * 1.9, sy, color="#FBFAF4", width=max(1.2, 2.0 * s))
                    c.line(sx, sy - r * 1.9, sx, sy + r * 1.9, color="#FBFAF4", width=max(1.2, 2.0 * s))


# ---------------------------------------------------------------------------
# 2. WATERCOLOR BRUSH (watercolor)
# ---------------------------------------------------------------------------

def wc_pooled_wash(c: Canvas, pts: list[tuple[float, float]], color: Color, alpha: float = 0.48, edge_alpha: float = 0.36) -> None:
    s = c.scale
    c.polygon(pts, fill=parse_color(color, alpha))
    pts2 = [(p[0] + (hash1(i * 7) - 0.5) * 6 * s, p[1] + (hash1(i * 11) - 0.5) * 6 * s) for i, p in enumerate(pts)]
    c.polygon(pts2, fill=parse_color(color, alpha * 0.55), stroke=parse_color(color, edge_alpha), width=max(1.5, 2.8 * s))


def wc_gum_tree(c: Canvas, x: float, y: float, height: float, sway_t: float, grow_p: float = 1.0, burnt: bool = False) -> None:
    if grow_p <= 0.04:
        return
    s = c.scale
    sway = math.sin(sway_t * 1.2 + x * 0.01) * 7.0 * s
    h = height * s * eo(clamp(grow_p))
    trunk_col = "#2A2320" if burnt else "#5C4738"
    leaf_col = "#2E2824" if burnt else "#5F7E4E"
    leaf_hi = "#3D352E" if burnt else "#89A36B"
    c.polyline([(x, y), (x + sway * 0.4, y - h * 0.55), (x + sway, y - h * 0.92)], color=trunk_col, width=max(3.0, 9.0 * s))
    c.polyline([(x + sway * 0.4, y - h * 0.55), (x - h * 0.28 + sway, y - h * 0.85)], color=trunk_col, width=max(2.0, 5.0 * s))
    if grow_p > 0.45:
        lp = clamp((grow_p - 0.45) / 0.55)
        for dx, dy, rad in ((-26, -h * 0.9, 32), (24, -h * 0.84, 28), (0, -h * 1.02, 36)):
            c.circle(x + sway + dx * s, y + dy, rad * s * lp, fill=parse_color(leaf_col, 0.58))
            c.circle(x + sway + dx * s - 5 * s, y + dy - 4 * s, rad * 0.65 * s * lp, fill=parse_color(leaf_hi, 0.45))


def wc_rainfall_gauge(c: Canvas, mm: int, zone_idx: int, zone_name: str) -> None:
    s = c.scale
    gx, gy = c.w - 230 * s, 28 * s
    c.rect(gx, gy, 198 * s, 94 * s, fill=(241, 233, 218, 215), stroke="#2B2520", width=1.8 * s, radius=6.0 * s)
    c.text("ANNUAL RAINFALL", gx + 99 * s, gy + 18 * s, size=13, color="#5C4E41", role="mono", bold=True, shadow=None)
    c.text(f"≈ {mm:,} mm", gx + 99 * s, gy + 44 * s, size=26, color="#2B2520", role="en_serif", bold=True, shadow=None)
    fill_u = clamp((math.log10(max(100, mm)) - 2.0) / 1.6)
    c.rect(gx + 18 * s, gy + 66 * s, 162 * s, 10 * s, fill="#D6CCB8", radius=4.0 * s)
    c.rect(gx + 18 * s, gy + 66 * s, 162 * s * fill_u, 10 * s, fill="#3F7FA8", radius=4.0 * s)
    # Zone pill top-left
    zx, zy = 32 * s, 28 * s
    c.rect(zx, zy, 240 * s, 72 * s, fill=(241, 233, 218, 215), stroke="#2B2520", width=1.6 * s, radius=6.0 * s)
    c.text(f"0{zone_idx} / 05", zx + 52 * s, zy + 20 * s, size=13, color="#CF4F2C", role="mono", bold=True, shadow=None)
    c.text(zone_name, zx + 120 * s, zy + 46 * s, size=22, color="#2B2520", role="en_serif", bold=True, shadow=None)


# ---------------------------------------------------------------------------
# 3. IMPASTO PALETTE KNIFE (impasto)
# ---------------------------------------------------------------------------

def impasto_knife_slab(c: Canvas, x: float, y: float, w: float, h: float, color: Color, angle_deg: float = -8.0) -> None:
    s = c.scale
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    hw, hh = w * 0.5 * s, h * 0.5 * s
    corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    pts = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in corners]
    # Dark impasto shadow ridge + bright upper-left bevel + oil slab
    sh = [(p[0] + 3.5 * s, p[1] + 4.0 * s) for p in pts]
    c.polygon(sh, fill=(14, 16, 22, 115))
    c.polygon(pts, fill=color)
    c.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], color=(255, 252, 242, 105), width=max(1.5, 2.8 * s))


def impasto_umbrella(c: Canvas, cx: float, cy: float, r: float, color: Color, open_p: float = 1.0, spin_ang: float = 0.0) -> None:
    s = c.scale
    rad = r * s * eo(clamp(open_p))
    if rad < 3.0:
        return
    # Overhead 8-rib scalloped canopy in vivid oil slabs
    pts = []
    for k in range(8):
        ang = spin_ang + k * (TAU / 8.0)
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    c.polygon(pts, fill=color, stroke="#1A1D24", width=2.4 * s)
    # Lit upper-left oil ridge + dark rib lines
    for k in range(8):
        ang = spin_ang + k * (TAU / 8.0)
        c.line(cx, cy, cx + math.cos(ang) * rad, cy + math.sin(ang) * rad, color=(20, 22, 28, 150), width=1.8 * s)
    c.circle(cx - rad * 0.2, cy - rad * 0.2, rad * 0.32, fill=(255, 250, 236, 75))
    c.circle(cx, cy, 4.5 * s, fill="#D8C28B", stroke="#1A1D24", width=1.5 * s)


# ---------------------------------------------------------------------------
# 4. URBAN SKETCH · PEN & WASH (urban-sketch)
# ---------------------------------------------------------------------------

def urban_hat(c: Canvas, x: float, y: float, tilt: float = 0.0, scale: float = 1.0) -> None:
    s = c.scale * scale
    c.circle(x + 2 * s, y + 2 * s, 26 * s, fill=(245, 238, 222, 200))
    brim = [(x - 30 * s, y + 4 * s + tilt * 6 * s), (x + 30 * s, y + 4 * s - tilt * 6 * s), (x + 22 * s, y + 11 * s - tilt * 4 * s), (x - 22 * s, y + 11 * s + tilt * 4 * s)]
    c.polygon(brim, fill="#E8B94B", stroke="#2B2520", width=2.2 * s)
    c.polygon([(x - 16 * s, y + 3 * s), (x - 12 * s, y - 16 * s), (x + 12 * s, y - 16 * s), (x + 16 * s, y + 3 * s)], fill="#F0CA67", stroke="#2B2520", width=2.2 * s)
    c.line(x - 14 * s, y - 2 * s, x + 14 * s, y - 2 * s, color="#B8412F", width=4.0 * s)


def urban_sketch_building(c: Canvas, x: float, y: float, w: float, h: float, color: Color, wash_p: float = 1.0, seed: int = 1) -> None:
    s = c.scale
    bw, bh = w * s, h * s
    if wash_p > 0.08:
        wp = clamp(wash_p)
        # Misregistered loose watercolor wash (3px off-register!)
        c.rect(x + 4 * s, y + 4 * s, bw * wp, bh, fill=parse_color(color, 0.56))
        c.rect(x + 4 * s + bw * 0.62 * wp, y + 4 * s, bw * 0.38 * wp, bh, fill=(90, 95, 130, 95))
    # Overshooting fineliner edges
    ov = 6.0 * s
    c.line(x - ov, y, x + bw + ov, y, color="#2B2520", width=2.0 * s)
    c.line(x, y - ov, x, y + bh + ov, color="#2B2520", width=2.0 * s)
    c.line(x + bw, y - ov, x + bw, y + bh + ov, color="#2B2520", width=2.0 * s)
    # Suggestive partial window marks
    for row in range(3):
        for col in range(2):
            if hash1(row * 5 + col + seed) > 0.25:
                wx = x + (16 + col * 36) * s
                wy = y + (22 + row * 42) * s
                if wx + 18 * s < x + bw:
                    c.rect(wx, wy, 16 * s, 22 * s, stroke="#2B2520", width=1.6 * s)


# ---------------------------------------------------------------------------
# 5. COLORED PENCIL SCIENCE ILLUSTRATION (colored-pencil)
# ---------------------------------------------------------------------------

def cp_tree_and_roots(c: Canvas, cx: float, gy: float, h_scale: float = 1.0, root_p: float = 1.0, hypha_p: float = 0.0) -> None:
    s = c.scale * h_scale
    # Pencil-hatched foliage canopy & trunk
    c.polygon([(cx - 10 * s, gy), (cx - 6 * s, gy - 88 * s), (cx + 6 * s, gy - 88 * s), (cx + 10 * s, gy)], fill="#66402A", stroke="#33241C", width=2.0 * s)
    for dx, dy, rad, col in ((-34, -108, 38, "#6E8E4B"), (32, -104, 34, "#7EA157"), (0, -134, 44, "#8AB062")):
        c.circle(cx + dx * s, gy + dy * s, rad * s, fill=col, stroke="#33241C", width=2.0 * s)
    if root_p > 0.04:
        rp = eo(clamp(root_p))
        for ang, ln in ((-2.4, 95), (-1.9, 125), (-1.3, 130), (-0.75, 100)):
            ang_d = -ang  # downward into soil
            rx = cx + math.cos(ang_d) * ln * s * rp
            ry = gy + math.sin(ang_d) * ln * s * rp
            c.line(cx, gy, rx, ry, color="#DCB990", width=4.5 * s)
            c.line(cx, gy, rx, ry, color="#33241C", width=1.2 * s)
            if hypha_p > 0.1:
                c.line(rx, ry, rx + math.cos(ang_d + 0.3) * 48 * s * hypha_p, ry + 18 * s * hypha_p, color="#FCFAF0", width=2.2 * s)


# ---------------------------------------------------------------------------
# 6. ONE-LINE DRAWING (one-line)
# ---------------------------------------------------------------------------

def oneline_continuous_path(c: Canvas, progress: float, t: float, cam_zoom: float = 1.0, cam_cx: float = 0.0, cam_cy: float = 0.0) -> tuple[float, float]:
    """Build ONE unbroken Euler face path (ear -> kite -> glasses -> kiss smile -> tear blot -> jaw -> eye) and stroke up to progress."""
    w, h = float(c.w), float(c.h)
    # Build world coordinates around (0, 0) where face fits within [-260, 260] x [-210, 210]
    pts: list[tuple[float, float, str]] = []  # (wx, wy, color_tag)
    # Chapter 1: Baby fist -> Left ear C-curve -> Kite string & diamond hair -> reel back down
    for k in range(18):
        a = lerp(1.2, 4.9, k / 17.0)
        pts.append((-200 + math.cos(a) * 34, -10 + math.sin(a) * 52, "ink"))
    pts.extend([(-200, -68, "ink"), (-145, -145, "ink"), (-20, -195, "ink"), (15, -245, "ink"), (45, -220, "ink"), (15, -190, "ink"), (-20, -195, "ink")])
    # Chapter 2: Spectacles / bicycle wheels & bridge
    for k in range(25):
        a = lerp(-2.6, 3.6, k / 24.0)
        pts.append((-85 + math.cos(a) * 52, -48 + math.sin(a) * 42, "ink"))
    pts.extend([(-32, -52, "ink"), (32, -52, "ink")])
    for k in range(25):
        a = lerp(-3.1, 3.1, k / 24.0)
        pts.append((85 + math.cos(a) * 52, -48 + math.sin(a) * 42, "ink"))
    # Chapter 3: House-nose -> TWO PROFILES KISSING + ONE CRIMSON SMILE (#B3332B)
    pts.extend([(20, -48, "ink"), (12, 32, "ink"), (-28, 36, "ink"), (-8, 10, "ink"), (22, 36, "ink"), (12, 68, "ink")])
    for k in range(16):
        u = k / 15.0
        pts.append((lerp(-58, 62, u), 98 + math.sin(u * math.pi) * 26, "red"))
    # Chapter 4: Right cheek/jawline -> Right eye & teardrop stop -> Left eye closing
    pts.extend([(138, 72, "ink"), (178, 12, "ink"), (188, -68, "ink"), (150, -140, "ink"), (92, -168, "ink")])
    # Jaw loop down & up to eye
    pts.extend([(188, -10, "ink"), (176, 86, "ink"), (85, 168, "ink"), (0, 185, "ink"), (-95, 165, "ink"), (-175, 82, "ink"), (-188, -15, "ink")])
    # Final closing eye stroke
    for k in range(14):
        u = k / 13.0
        pts.append((lerp(-125, -45, u), -48 + math.sin(u * math.pi) * 16, "ink"))

    n_lim = max(2, min(len(pts), int(progress * len(pts))))
    s = c.scale * cam_zoom
    scr = [(w * 0.5 + (px - cam_cx) * s, h * 0.48 + (py - cam_cy) * s, tag) for (px, py, tag) in pts[:n_lim]]
    lw = max(3.2, 4.4 * c.scale * max(1.0, cam_zoom * 0.65))
    for i in range(len(scr) - 1):
        x0, y0, t0 = scr[i]
        x1, y1, _ = scr[i + 1]
        col = "#B3332B" if t0 == "red" else "#1D1A17"
        c.line(x0, y0, x1, y1, color=col, width=lw)
    nx, ny, _ = scr[-1]
    # Soft cast shadow of the invisible fountain pen!
    c.polygon([(nx, ny), (nx + 180 * c.scale, ny + 260 * c.scale), (nx + 215 * c.scale, ny + 240 * c.scale)], fill=(29, 26, 23, 36))
    c.circle(nx, ny, 4.0 * c.scale, fill="#1D1A17")
    return nx, ny


# ---------------------------------------------------------------------------
# 7. WHITEBOARD EXPLAINER (whiteboard)
# ---------------------------------------------------------------------------

def wb_board_surface(c: Canvas, sheen_px: float = 0.0) -> None:
    s = c.scale
    c.gradient_v("#FBFBF9", "#EEEDE9")
    # Faint ghost marks of wiped lessons
    c.arc(c.w * 0.22, c.h * 0.34, 65 * s, 20, 290, color=(138, 160, 200, 34), width=3.0 * s)
    c.line(c.w * 0.62, c.h * 0.28, c.w * 0.84, c.h * 0.24, color=(154, 160, 168, 36), width=3.5 * s)
    # Soft diagonal glossy window sheen moving slower than camera
    sx = (c.w * 0.28 + sheen_px) % (c.w * 1.1)
    c.polygon([(sx, 0), (sx + 165 * s, 0), (sx + 20 * s, c.h), (sx - 145 * s, c.h)], fill=(255, 255, 255, 42))


def wb_floating_marker(c: Canvas, tip_x: float, tip_y: float, ink_col: Color = "#23262C", lift: float = 0.0) -> None:
    s = c.scale
    sh_dx, sh_dy = (14 + lift * 22) * s, (18 + lift * 24) * s
    # Cast shadow
    c.line(tip_x + sh_dx, tip_y + sh_dy, tip_x + 95 * s + sh_dx, tip_y - 78 * s + sh_dy, color=(35, 38, 44, 48), width=14.0 * s)
    # White marker barrel + colored ink collar + felt tip
    bx, by = tip_x + 16 * s, tip_y - 14 * s - lift * 12 * s
    tx, ty = bx + 86 * s, by - 72 * s
    c.line(tip_x, tip_y - lift * 12 * s, bx, by, color=ink_col, width=7.0 * s)
    c.line(bx, by, tx, ty, color="#FFFFFF", width=16.0 * s)
    c.line(bx, by, bx + 18 * s, by - 15 * s, color=ink_col, width=16.0 * s)
    c.line(tx - 16 * s, ty + 14 * s, tx, ty, color=ink_col, width=16.0 * s)


def wb_magnet_pin(c: Canvas, x: float, y: float, drop_p: float = 1.0) -> None:
    s = c.scale
    u = eo(clamp(drop_p))
    lift = (1.0 - u) * 32 * s
    c.circle(x + 6 * s + lift * 0.4, y + 8 * s + lift * 0.5, 20 * s, fill=(35, 38, 44, 58))
    c.circle(x, y - lift, 19 * s, fill="#D97757", stroke="#23262C", width=2.4 * s)
    c.circle(x - 5 * s, y - lift - 6 * s, 6 * s, fill=(255, 245, 238, 175))


# ---------------------------------------------------------------------------
# 8. CHALKBOARD (chalkboard)
# ---------------------------------------------------------------------------

def chalk_slate_board(c: Canvas, dry_p: float = 1.0, slide_p: float = 0.0) -> None:
    s = c.scale
    paper_ground(c, "chalk_slate", (15, 28, 21), amp=0.14, dark_slate=True)
    # Wet rag streak drying across top-left in shot 1
    if dry_p < 0.98:
        a = int(115 * (1.0 - clamp(dry_p)))
        c.polygon([(c.w * 0.08, c.h * 0.18), (c.w * 0.55, c.h * 0.14), (c.w * 0.52, c.h * 0.36), (c.w * 0.06, c.h * 0.38)], fill=(6, 12, 9, a))
    # Wooden chalk frame + tray at bottom
    c.rect(0, 0, c.w, 22 * s, fill="#4E3422", stroke="#2A1B10", width=2.0 * s)
    c.rect(0, c.h - 26 * s, c.w, 26 * s, fill="#5E3E28", stroke="#2A1B10", width=2.0 * s)
    # Sliding panel edge
    if 0.02 < slide_p < 0.98:
        px = c.w * slide_p
        c.rect(px, 0, c.w - px, c.h, fill="#13231A", stroke="#6C4930", width=6.0 * s)


def chalk_glyph_box(c: Canvas, cx: float, cy: float, size: float, char: str, color: Color = "#F4F5EF") -> None:
    s = c.scale * size
    c.rect(cx - 0.5 * s, cy - 0.5 * s, s, s, stroke=(230, 236, 228, 90), width=1.8 * c.scale)
    c.line(cx, cy - 0.5 * s, cx, cy + 0.5 * s, color=(230, 236, 228, 55), width=1.2 * c.scale)
    c.line(cx - 0.5 * s, cy, cx + 0.5 * s, cy, color=(230, 236, 228, 55), width=1.2 * c.scale)
    c.text(char, cx, cy, size=size * 0.62, color=color, role="hi_sans", bold=True, shadow=None)


# ---------------------------------------------------------------------------
# 9. SKETCHNOTE (sketchnote)
# ---------------------------------------------------------------------------

def sketchnote_box(c: Canvas, x: float, y: float, w: float, h: float, step_num: str, title: str, accent: Color = "#FFCD28") -> None:
    s = c.scale
    c.rect(x + 4 * s, y + 4 * s, w, h, fill=(30, 30, 34, 24), radius=6.0 * s)
    c.rect(x, y, w, h, fill="#FBFAF6", stroke="#1E1E22", width=2.6 * s, radius=6.0 * s)
    bw = min(w - 24 * s, 164 * s)
    c.rect(x + 12 * s, y - 16 * s, bw, 32 * s, fill=accent, stroke="#1E1E22", width=2.2 * s, radius=4.0 * s)
    c.text(f"{step_num} {title}", x + 12 * s + bw * 0.5, y, size=14, color="#1E1E22", role="mono", bold=True, shadow=None)


# ---------------------------------------------------------------------------
# 10. STICK-FIGURE EXPLAINER (stick-explainer)
# ---------------------------------------------------------------------------

def stick_person(c: Canvas, x: float, y: float, h_px: float = 92.0, accent: bool = False, lift_arms: float = 0.0, reach_l: bool = False, reach_r: bool = False, mute: bool = False) -> None:
    s = c.scale
    H = h_px * s
    ink = "#9C978C" if mute else "#24242C"
    head_col = "#EB4A2A" if accent else ("#9C978C" if mute else "#F3F0EA")
    lw = max(2.2, H * 0.065)
    # Legs
    c.line(x, y - H * 0.36, x - H * 0.14, y, color=ink, width=lw)
    c.line(x, y - H * 0.36, x + H * 0.14, y, color=ink, width=lw)
    # Spine
    c.line(x, y - H * 0.36, x, y - H * 0.72, color=ink, width=lw)
    # Arms
    sh_y = y - H * 0.64
    arm_y_l = sh_y - lift_arms * H * 0.28 + (0 if reach_l else H * 0.14)
    arm_y_r = sh_y - lift_arms * H * 0.28 + (0 if reach_r else H * 0.14)
    c.line(x, sh_y, x - H * (0.28 if reach_l else 0.18), arm_y_l, color=ink, width=lw)
    c.line(x, sh_y, x + H * (0.28 if reach_r else 0.18), arm_y_r, color=ink, width=lw)
    # Head ring / solid orange YOU head
    c.circle(x, y - H * 0.85, H * 0.13, fill=head_col, stroke="#EB4A2A" if accent else ink, width=lw)


# ---------------------------------------------------------------------------
# 11. TABLET SKETCH EXPLAINER (ipad-sketch)
# ---------------------------------------------------------------------------

def ipad_stylus(c: Canvas, tip_x: float, tip_y: float, angle: float = -0.65) -> None:
    s = c.scale
    ca, sa = math.cos(angle), math.sin(angle)
    bx, by = tip_x + ca * 26 * s, tip_y + sa * 26 * s
    tx, ty = tip_x + ca * 175 * s, tip_y + sa * 175 * s
    c.line(tip_x + 14 * s, tip_y + 18 * s, tx + 14 * s, ty + 18 * s, color=(67, 54, 46, 38), width=14.0 * s)
    c.polygon([(tip_x, tip_y), (bx - sa * 6 * s, by + ca * 6 * s), (bx + sa * 6 * s, by - ca * 6 * s)], fill="#43362E")
    c.line(bx, by, tx, ty, color="#FFFFFF", width=13.0 * s)
    c.line(bx, by, tx, ty, color="#C8C2B8", width=2.0 * s)


# ---------------------------------------------------------------------------
# 12. MARKER ON PAPER (marker-paper)
# ---------------------------------------------------------------------------

def marker_sheet_peel(c: Canvas, peel_p: float, prev_col: Color = "#FAF9F5", next_col: Color = "#FAF9F5") -> None:
    s = c.scale
    u = eo(clamp(peel_p))
    c.clear(next_col)
    if u < 0.99:
        diag = c.w * (1.0 - u)
        c.polygon([(0, 0), (diag, 0), (diag * 0.72, c.h), (0, c.h)], fill=prev_col, stroke="#D8D4CA", width=2.5 * s)
        # Curled underside curl triangle
        curl_w = 54 * s * math.sin(u * math.pi)
        c.polygon([(diag, 0), (diag + curl_w, 40 * s), (diag * 0.72 + curl_w, c.h), (diag * 0.72, c.h)], fill="#E2E0D9", stroke="#B6B2A8", width=1.8 * s)
