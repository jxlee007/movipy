"""Continuous painted transect world, botanical sprite generator, and Australia map builder for Watercolor Brush."""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw

from movipy.engines.watercolor_wash import (
    INK2_RGB,
    INK_RGB,
    WCStroke,
    blend_band_radial_nb,
    draw_wc_stroke,
    draw_wc_stroke_list,
    get_fibrous_paper,
    wash_blob,
)
from movipy.math import clamp, eo, hash1, lerp

# 5 Rainfall Zones matching DEMO.md exact palette progression (rich pigment saturation over #F1E9DA)
ZONES = (
    {
        "idx": 1,
        "name": "Red Desert",
        "sub": "Arid Spinifex Plains",
        "x": 1400.0,
        "mm": 220,
        "sky": (244, 210, 174),
        "hill": (214, 152, 114),
        "mid": (212, 138, 96),
        "gnd": (214, 130, 86),
        "swatch": "#CF7C4F",
    },
    {
        "idx": 2,
        "name": "Mulga Scrub",
        "sub": "Acacia & Ephemeral Creeks",
        "x": 3420.0,
        "mm": 320,
        "sky": (240, 218, 190),
        "hill": (188, 138, 122),
        "mid": (196, 158, 108),
        "gnd": (208, 166, 112),
        "swatch": "#B8996B",
    },
    {
        "idx": 3,
        "name": "Box Woodland",
        "sub": "Fire-Adapted Eucalypt Country",
        "x": 5800.0,
        "mm": 680,
        "sky": (235, 224, 198),
        "hill": (172, 170, 138),
        "mid": (186, 178, 122),
        "gnd": (202, 186, 124),
        "swatch": "#B3B07A",
    },
    {
        "idx": 4,
        "name": "Wet Sclerophyll",
        "sub": "Mountain Ash Valley",
        "x": 8020.0,
        "mm": 1480,
        "sky": (216, 224, 216),
        "hill": (138, 162, 172),
        "mid": (128, 152, 116),
        "gnd": (146, 166, 122),
        "swatch": "#7F9A6C",
    },
    {
        "idx": 5,
        "name": "Rainforest",
        "sub": "Gondwanan Canopy",
        "x": 9350.0,
        "mm": 2650,
        "sky": (208, 220, 208),
        "hill": (126, 158, 138),
        "mid": (86, 124, 90),
        "gnd": (84, 120, 84),
        "swatch": "#2F5A45",
    },
)

FAR_GROUND_Y = 640.0
MID_GROUND_Y = 690.0
MAIN_GROUND_Y = 745.0

WORLD_MIN_X = -600.0
WORLD_MAX_X = 11400.0


def _lerp_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], u: float) -> tuple[int, int, int]:
    return (
        int(round(lerp(c0[0], c1[0], u))),
        int(round(lerp(c0[1], c1[1], u))),
        int(round(lerp(c0[2], c1[2], u))),
    )


def sample_zone_at_x(wx: float) -> dict:
    """Smoothly blend zone metadata & palette colors along world x."""
    if wx <= ZONES[0]["x"]:
        z0 = ZONES[0]
        return {**z0, "mm_f": float(z0["mm"])}
    for i in range(len(ZONES) - 1):
        a, b = ZONES[i], ZONES[i + 1]
        if wx <= b["x"]:
            u = clamp((wx - a["x"]) / max(1.0, b["x"] - a["x"]))
            su = u * u * (3.0 - 2.0 * u)
            active = a if u < 0.5 else b
            return {
                "idx": active["idx"],
                "name": active["name"],
                "sub": active["sub"],
                "swatch": active["swatch"],
                "mm_f": lerp(a["mm"], b["mm"], su),
                "sky": _lerp_rgb(a["sky"], b["sky"], su),
                "hill": _lerp_rgb(a["hill"], b["hill"], su),
                "mid": _lerp_rgb(a["mid"], b["mid"], su),
                "gnd": _lerp_rgb(a["gnd"], b["gnd"], su),
            }
    z_last = ZONES[-1]
    return {**z_last, "mm_f": float(z_last["mm"])}


# ---------------------------------------------------------------------------
# DETERMINISTIC BOTANICAL FLORA: TRUNK STROKES + SCALLOPED WATERCOLOR CANOPIES
# ---------------------------------------------------------------------------

@dataclass(slots=True)
class WCBlob:
    cx: float
    cy: float
    rx: float
    ry: float
    color: tuple[int, int, int]
    alpha: float = 0.54
    lobes: int = 12
    seed: int = 1


def _jitter_pts(pts: list[tuple[float, float]], amp: float, seed: int) -> tuple[tuple[float, float], ...]:
    out = []
    for i, (x, y) in enumerate(pts):
        out.append((x + (hash1(seed * 29 + i * 7) - 0.5) * 2.0 * amp, y + (hash1(seed * 43 + i * 11) - 0.5) * 2.0 * amp))
    return tuple(out)


def build_flora_spec(
    kind: str, height: float, seed: int = 1, burnt: bool = False
) -> tuple[list[WCStroke], list[WCBlob], float, float, float]:
    """Return (trunk_strokes, foliage_blobs, local_w, local_h, anchor_x_frac) with root at (w*0.5, h-14)."""
    h = float(height)
    if kind == "spinifex":
        lw, lh = h * 2.8, h * 1.55
        rx, ry = lw * 0.5, lh - 12.0
        strokes: list[WCStroke] = []
        blobs = [
            WCBlob(rx, ry - h * 0.18, h * 0.56, h * 0.22, (186, 142, 74), alpha=0.45, lobes=12, seed=seed * 19),
            WCBlob(rx - h * 0.18, ry - h * 0.22, h * 0.36, h * 0.18, (152, 138, 76), alpha=0.38, lobes=10, seed=seed * 23),
        ]
        cols = ((172, 128, 62), (204, 162, 84), (136, 128, 68), (218, 184, 98))
        for i in range(20):
            u = i / 19.0
            ang = lerp(-math.pi * 0.94, -math.pi * 0.06, u) + (hash1(seed * 17 + i) - 0.5) * 0.12
            rlen = h * (0.62 + 0.42 * hash1(seed * 31 + i))
            col = cols[i % len(cols)]
            ex = rx + math.cos(ang) * rlen
            ey = ry + math.sin(ang) * rlen
            # Curved arching spinifex blade (3-pt Bezier subdivided smoothly!)
            mx = rx + math.cos(ang) * rlen * 0.46
            my = ry + math.sin(ang) * rlen * 0.68
            strokes.append(WCStroke(((rx, ry), (mx, my), (ex, ey)), 6.5 + (i % 3) * 2.2, col, alpha=0.72, profile="tip", bristles=2, seed=seed * 100 + i))
        return strokes, blobs, lw, lh, 0.5

    if kind == "mulga":
        lw, lh = h * 1.85, h * 1.32
        rx, ry = lw * 0.5, lh - 14.0
        strokes = []
        blobs = []
        # Gnarled sepia multi-stems rising into wide flat canopy
        for b in range(3):
            bend = (b - 1) * h * 0.35
            pts = _jitter_pts([(rx, ry), (rx + bend * 0.36, ry - h * 0.38), (rx + bend, ry - h * 0.72)], 6.5, seed + b)
            strokes.append(WCStroke(pts, 12.0, INK2_RGB, alpha=0.78, profile="trunk", bristles=4, seed=seed * 200 + b))
            strokes.append(WCStroke(pts, 3.0, INK_RGB, alpha=0.72, profile="even", bristles=1, seed=seed * 210 + b))
        f_cols = ((102, 126, 98), (132, 154, 124), (82, 108, 82), (156, 172, 138))
        for k in range(10):
            fx = rx + ((k / 9.0) - 0.5) * h * 1.15
            fy = ry - h * (0.68 + 0.17 * hash1(seed * 41 + k))
            rw = h * (0.24 + 0.08 * hash1(seed * 59 + k))
            rh = rw * 0.56
            blobs.append(WCBlob(fx, fy, rw, rh, f_cols[k % len(f_cols)], alpha=0.56, lobes=12, seed=seed * 300 + k))
        return strokes, blobs, lw, lh, 0.5

    if kind == "gum":
        lw, lh = h * 1.65, h * 1.25
        rx, ry = lw * 0.5, lh - 16.0
        strokes = []
        blobs = []
        bark_c = (38, 32, 30) if burnt else (138, 118, 96)
        edge_c = (24, 20, 18) if burnt else INK2_RGB
        lean = (hash1(seed * 13) - 0.5) * h * 0.18
        trunk = [(rx, ry), (rx + lean * 0.42, ry - h * 0.38), (rx + lean, ry - h * 0.72)]
        strokes.append(WCStroke(trunk, max(13.0, h * 0.085), bark_c, alpha=0.84, profile="trunk", bristles=5, seed=seed * 101))
        strokes.append(WCStroke([(p[0] - h * 0.030, p[1]) for p in trunk], 3.4, edge_c, alpha=0.76, profile="even", bristles=1, seed=seed * 102))
        for b in (-1.0, 0.30, 1.0):
            bx = rx + lean + b * h * 0.34
            by = ry - h * (0.80 + 0.10 * abs(b))
            br = [(rx + lean * 0.72, ry - h * 0.52), (rx + lean + b * h * 0.15, ry - h * 0.68), (bx, by)]
            strokes.append(WCStroke(br, max(6.5, h * 0.042), bark_c, alpha=0.80, profile="trunk", bristles=3, seed=seed * 120 + int(b * 10)))
            if not burnt:
                l_cols = ((94, 126, 78), (124, 152, 92), (72, 104, 66), (154, 168, 104))
                for k in range(4):
                    ox = bx + (hash1(seed * 73 + int(b * 10) + k) - 0.5) * h * 0.28
                    oy = by + (hash1(seed * 89 + int(b * 10) + k) - 0.5) * h * 0.18
                    rad = max(22.0, h * (0.16 + 0.05 * hash1(seed * 91 + k)))
                    blobs.append(WCBlob(ox, oy, rad * 1.25, rad * 0.85, l_cols[(k + int(b + 2)) % len(l_cols)], alpha=0.56, lobes=12, seed=seed * 400 + k + int(b * 20)))
            else:
                # Crooked charred twigs — no leaves!
                for k in range(2):
                    ox = bx + (k * 2 - 1) * h * 0.10
                    oy = by - h * 0.07
                    strokes.append(WCStroke([(bx, by), ((bx + ox) * 0.5, oy + 4.0), (ox, oy)], 4.5, (36, 30, 28), alpha=0.72, profile="tip", bristles=2, seed=seed * 450 + k))
        return strokes, blobs, lw, lh, 0.5

    if kind == "ash":
        # Monumental ~100 m Mountain Ash (Eucalyptus regnans) rising past 960 px tilt!
        lw, lh = h * 0.72, h * 1.08
        rx, ry = lw * 0.5, lh - 18.0
        strokes = []
        blobs = []
        bole = [(rx, ry), (rx - 10.0, ry - h * 0.34), (rx + 8.0, ry - h * 0.68), (rx - 5.0, ry - h * 0.94)]
        # Fibrous dark bark stocking on bottom 22%
        stock = [(rx, ry), (rx - 4.0, ry - h * 0.12), (rx - 8.0, ry - h * 0.24)]
        strokes.append(WCStroke(bole, max(32.0, h * 0.058), (156, 150, 140), alpha=0.86, profile="trunk", bristles=8, seed=seed * 111))
        strokes.append(WCStroke(stock, max(36.0, h * 0.064), (84, 72, 62), alpha=0.78, profile="trunk", bristles=7, seed=seed * 115))
        strokes.append(WCStroke([(p[0] - h * 0.022, p[1]) for p in bole], 4.5, INK_RGB, alpha=0.78, profile="even", bristles=2, seed=seed * 112))
        strokes.append(WCStroke([(p[0] + h * 0.015, p[1]) for p in bole[:3]], 6.0, (192, 184, 170), alpha=0.58, profile="brush", bristles=3, seed=seed * 113))
        # Mid-trunk fork for perched koala (around y = ry - h * 0.56)
        fork_pts = [(rx + 4.0, ry - h * 0.52), (rx - 32.0, ry - h * 0.56), (rx - 72.0, ry - h * 0.59)]
        strokes.append(WCStroke(fork_pts, 16.0, (124, 114, 102), alpha=0.82, profile="trunk", bristles=3, seed=seed * 117))
        # High canopy boughs near top 26% of tree
        c_cols = ((74, 112, 82), (98, 136, 98), (52, 88, 66), (126, 158, 112))
        for k in range(18):
            u = (k / 17.0) - 0.5
            cy_b = ry - h * (0.76 + 0.21 * hash1(seed * 31 + k))
            cx_b = rx + u * h * 0.44
            rad = h * (0.085 + 0.03 * hash1(seed * 47 + k))
            blobs.append(WCBlob(cx_b, cy_b, rad * 1.35, rad * 0.85, c_cols[k % len(c_cols)], alpha=0.58, lobes=14, seed=seed * 500 + k))
        return strokes, blobs, lw, lh, 0.5

    if kind == "palm":
        lw, lh = h * 1.55, h * 1.18
        rx, ry = lw * 0.5, lh - 12.0
        strokes = []
        blobs: list[WCBlob] = []
        sway_top = rx + (hash1(seed * 19) - 0.5) * h * 0.22
        stem = [(rx, ry), ((rx + sway_top) * 0.5, ry - h * 0.48), (sway_top, ry - h * 0.84)]
        strokes.append(WCStroke(stem, 13.5, (92, 86, 68), alpha=0.82, profile="trunk", bristles=4, seed=seed * 601))
        strokes.append(WCStroke(stem, 3.0, INK2_RGB, alpha=0.72, profile="even", bristles=1, seed=seed * 602))
        f_cols = ((47, 90, 69), (66, 110, 86), (112, 146, 96), (144, 170, 108))
        for k in range(9):
            ang = lerp(-math.pi * 0.96, math.pi * 0.14, k / 8.0)
            flen = h * (0.46 + 0.12 * (k % 2))
            ex = sway_top + math.cos(ang) * flen
            ey = ry - h * 0.84 + math.sin(ang) * flen * 0.62 + flen * 0.28
            mx = lerp(sway_top, ex, 0.52)
            my = ry - h * 0.84 + math.sin(ang) * flen * 0.36 - 12.0
            strokes.append(WCStroke(((sway_top, ry - h * 0.84), (mx, my), (ex, ey)), 19.0, f_cols[k % len(f_cols)], alpha=0.68, profile="leaf", bristles=5, seed=seed * 620 + k))
        return strokes, blobs, lw, lh, 0.5

    # Default: rainforest fern / mossy buttress clump
    lw, lh = h * 1.90, h * 1.28
    rx, ry = lw * 0.5, lh - 10.0
    strokes = []
    blobs = [WCBlob(rx, ry - h * 0.22, h * 0.45, h * 0.24, (56, 98, 72), alpha=0.38, lobes=10, seed=seed * 710)]
    cols = ((47, 90, 69), (70, 112, 90), (104, 142, 92), (138, 168, 108))
    for k in range(11):
        ang = lerp(-math.pi * 0.90, -math.pi * 0.10, k / 10.0)
        flen = h * (0.68 + 0.24 * hash1(seed * 27 + k))
        pts = [(rx, ry), (rx + math.cos(ang) * flen * 0.48, ry + math.sin(ang) * flen * 0.78), (rx + math.cos(ang) * flen, ry + math.sin(ang) * flen * 0.52)]
        strokes.append(WCStroke(pts, 14.5, cols[k % len(cols)], alpha=0.68, profile="leaf", bristles=4, seed=seed * 700 + k))
    return strokes, blobs, lw, lh, 0.5


def draw_flora_spec(
    draw: ImageDraw.ImageDraw,
    strokes: list[WCStroke],
    blobs: list[WCBlob],
    progress: float = 1.0,
    scale: float = 1.0,
    offset_x: float = 0.0,
    offset_y: float = 0.0,
) -> None:
    """Draw trunk/branch strokes then blooming watercolor canopy blobs sequentially."""
    p = clamp(progress)
    if p <= 0.01:
        return
    # Trunks/stems lead (0.0 -> 0.72), canopy wash blobs bloom softly over top (0.28 -> 1.0)
    st_p = clamp(p / 0.75) if blobs else p
    draw_wc_stroke_list(draw, strokes, progress=st_p, scale=scale, offset_x=offset_x, offset_y=offset_y)
    if blobs and p > 0.24:
        bp = clamp((p - 0.24) / 0.76)
        nb = len(blobs)
        for idx, bl in enumerate(blobs):
            loc = clamp((bp * 1.35) - (idx / max(1, nb)) * 0.45)
            if loc > 0.02:
                sc = eo(loc)
                wash_blob(
                    draw,
                    bl.cx * scale + offset_x,
                    bl.cy * scale + offset_y,
                    bl.rx * scale * sc,
                    bl.ry * scale * sc,
                    bl.color,
                    alpha=bl.alpha * min(1.0, loc * 1.5),
                    lobes=bl.lobes,
                    scale=scale,
                    seed=bl.seed,
                    edge_pool=True,
                )


_FLORA_CACHE: dict[tuple[str, int, int, bool, int], tuple[np.ndarray, int, int]] = {}


def get_flora_sprite(kind: str, height: float, seed: int, burnt: bool, scale: float) -> tuple[np.ndarray, int, int]:
    """Return pre-baked transparent RGBA sprite for finished swaying flora."""
    qh = int(round(height / 12.0) * 12)
    qs = int(round(scale * 100.0))
    key = (kind, qh, seed % 13, bool(burnt), qs)
    cached = _FLORA_CACHE.get(key)
    if cached is not None:
        return cached
    strokes, blobs, lw, lh, _ = build_flora_spec(kind, float(qh), seed=seed % 13 + 1, burnt=burnt)
    pw = max(16, int(math.ceil(lw * scale)))
    ph = max(16, int(math.ceil(lh * scale)))
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    draw_flora_spec(dr, strokes, blobs, progress=1.0, scale=scale)
    arr = np.asarray(im, dtype=np.uint8).copy()
    _FLORA_CACHE[key] = (arr, pw, ph)
    return arr, pw, ph


# ---------------------------------------------------------------------------
# DETAILED EQUIRECTANGULAR AUSTRALIA + 50 Ma -> TODAY RAINFALL FIELD
# ---------------------------------------------------------------------------

AUSTRALIA_LONLAT = (
    (142.5, -10.7), (141.6, -11.9), (141.4, -13.6), (140.8, -16.8), (139.2, -17.6),
    (137.3, -15.6), (135.8, -14.5), (136.6, -12.3), (134.8, -12.0), (132.4, -11.2),
    (130.9, -12.3), (129.6, -14.4), (127.8, -13.9), (126.1, -13.9), (124.2, -15.3),
    (122.2, -17.8), (119.8, -19.9), (117.1, -20.6), (114.2, -21.8), (113.5, -24.8),
    (114.1, -27.7), (115.6, -32.1), (115.1, -34.3), (117.8, -35.0), (121.9, -33.9),
    (125.6, -32.6), (129.0, -31.7), (132.2, -32.1), (134.8, -33.4), (135.9, -34.9),
    (137.7, -32.9), (138.4, -35.4), (140.5, -37.8), (142.6, -38.4), (144.8, -38.3),
    (146.9, -38.6), (149.7, -37.5), (150.7, -35.1), (151.3, -33.8), (152.9, -31.4),
    (153.6, -28.2), (153.1, -26.0), (152.4, -24.6), (150.6, -22.5), (149.0, -20.8),
    (146.9, -19.2), (145.8, -17.0), (145.3, -15.0), (143.7, -13.4), (143.0, -11.6),
    (142.5, -10.7),
)

TASMANIA_LONLAT = (
    (144.7, -40.7), (146.6, -41.1), (148.3, -40.8), (148.3, -42.1),
    (147.8, -43.1), (146.6, -43.6), (145.5, -43.1), (144.7, -41.8), (144.7, -40.7),
)

RAIN_STATIONS = (
    (133.8, -23.7, 220.0),   # Alice Springs (desert heart)
    (126.0, -25.0, 210.0),   # Gibson Desert
    (121.5, -30.7, 260.0),   # Kalgoorlie
    (131.0, -12.5, 1720.0),  # Darwin
    (145.8, -16.9, 2150.0),  # Cairns (wet tropics)
    (153.0, -27.5, 1180.0),  # Brisbane
    (151.2, -33.9, 1220.0),  # Sydney
    (145.0, -37.8, 660.0),   # Melbourne
    (138.6, -34.9, 540.0),   # Adelaide
    (115.9, -31.9, 780.0),   # Perth
    (147.0, -42.3, 1450.0),  # Tasmania
)

MSTOP = (
    (220.0, (207, 124, 79)),   # #CF7C4F red ochre
    (360.0, (205, 163, 95)),   # #CDA35F warm ochre-sand
    (680.0, (179, 176, 122)),  # #B3B07A straw woodland
    (1150.0, (127, 154, 108)), # #7F9A6C sage green
    (1850.0, (70, 112, 90)),   # #46705A deep moss
    (2800.0, (47, 90, 69)),    # #2F5A45 lush rainforest
)


def lonlat_to_screen(lon: float, lat: float, w: int, h: int, y_shift: float = 0.0) -> tuple[float, float]:
    """Equirectangular Australia centered with cos(26deg) longitude aspect correction."""
    s = min(w / 1920.0, h / 1080.0)
    px_deg = 23.0 * s
    cx = w * 0.50
    cy = h * 0.44 + y_shift * s
    x = cx + (lon - 134.5) * math.cos(math.radians(26.0)) * px_deg
    y = cy - (lat + 26.5) * px_deg
    return x, y


_MAP_GRID_CACHE: dict[tuple[int, int, int], np.ndarray] = {}


def render_australia_map(
    dst_rgb: np.ndarray,
    t: float,
    coast_p: float,
    fill_p: float,
    walk_p: float,
    map_tau: float,
    y_shift: float,
    alpha: float = 1.0,
) -> None:
    """Paint Australia coastline, 5 quantized rainfall pigment bands (50 Ma -> Today), and OUR WALK arrow."""
    h, w, _ = dst_rgb.shape
    s = min(w / 1920.0, h / 1080.0)

    # 1. Quantized 5-band watercolor rainfall field cached at low grid and masked inside continent
    if fill_p > 0.02:
        tau_q = int(round(clamp(map_tau) * 40.0))
        y_q = int(round(y_shift / 4.0))
        key = (w, h, tau_q * 100 + y_q)
        band_rgba = _MAP_GRID_CACHE.get(key)
        if band_rgba is None:
            gw, gh = max(140, w // 4), max(90, h // 4)
            cx = gw * 0.50
            cy = gh * 0.44 + (y_shift * s) * (gh / h)
            px_deg = (23.0 * s) * (gw / w)
            cos26 = math.cos(math.radians(26.0))

            xs = np.arange(gw, dtype=np.float32)[None, :]
            ys = np.arange(gh, dtype=np.float32)[:, None]
            lon_g = 134.5 + (xs - cx) / max(1e-4, cos26 * px_deg)
            lat_g = -26.5 - (ys - cy) / max(1e-4, px_deg)

            wet_boost = lerp(3.9, 1.0, clamp(map_tau))
            num = np.zeros((gh, gw), dtype=np.float32)
            den = np.zeros((gh, gw), dtype=np.float32) + 1e-4
            for slon, slat, smm in RAIN_STATIONS:
                d2 = (lon_g - slon) ** 2 + (lat_g - slat) ** 2 + 5.5
                wt = 1.0 / (d2 * d2)
                num += wt * (smm * wet_boost)
                den += wt
            rain_mm = num / den

            rgb_g = np.empty((gh, gw, 3), dtype=np.uint8)
            rgb_g[:, :] = MSTOP[0][1]
            for thresh, col in MSTOP[1:]:
                rgb_g[rain_mm >= thresh] = col

            mask_img = Image.new("L", (gw, gh), 0)
            md = ImageDraw.Draw(mask_img)
            main_g = [((ln - 134.5) * cos26 * px_deg + cx, cy - (lt + 26.5) * px_deg) for ln, lt in AUSTRALIA_LONLAT]
            tas_g = [((ln - 134.5) * cos26 * px_deg + cx, cy - (lt + 26.5) * px_deg) for ln, lt in TASMANIA_LONLAT]
            md.polygon(main_g, fill=215)
            md.polygon(tas_g, fill=215)
            mask_up = mask_img.resize((w, h), Image.Resampling.BILINEAR)
            col_up = Image.fromarray(rgb_g, mode="RGB").resize((w, h), Image.Resampling.BILINEAR)

            # Subtle organic paper grain inside continent pigment fill
            paper = get_fibrous_paper(w, h, seed=101)
            col_arr = (np.asarray(col_up, dtype=np.float32) * (0.78 + 0.24 * (paper.astype(np.float32) / 241.0))).clip(0, 255).astype(np.uint8)
            rgba_im = Image.fromarray(col_arr, mode="RGB").convert("RGBA")
            rgba_im.putalpha(mask_up)
            band_rgba = np.asarray(rgba_im, dtype=np.uint8).copy()
            _MAP_GRID_CACHE[key] = band_rgba

        cx_px, cy_px = lonlat_to_screen(134.0, -25.0, w, h, y_shift)
        rad = eo(fill_p) * w * 0.44 if fill_p < 0.99 else w * 2.0
        blend_band_radial_nb(dst_rgb[:, :, :3], band_rgba, float(cx_px), float(cy_px), float(rad), float(max(12.0, 48.0 * s)), float(clamp(alpha * 0.80)))

    # 2. Brush-stroked coastline outline + Tasmania + drying fire flickers + OUR WALK arrow
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    main_pts = [lonlat_to_screen(ln, lt, w, h, y_shift) for ln, lt in AUSTRALIA_LONLAT]
    tas_pts = [lonlat_to_screen(ln, lt, w, h, y_shift) for ln, lt in TASMANIA_LONLAT]
    draw_wc_stroke(dr, main_pts, 4.0, INK_RGB, alpha=0.82 * alpha, profile="even", bristles=2, progress=coast_p, scale=s, seed=911)
    if coast_p > 0.62:
        tp = clamp((coast_p - 0.62) / 0.35)
        draw_wc_stroke(dr, tas_pts, 3.6, INK_RGB, alpha=0.80 * alpha, profile="even", bristles=1, progress=tp, scale=s, seed=912)

    if 0.32 < map_tau < 0.94 and fill_p > 0.5:
        for fk, (flon, flat) in enumerate(((142.5, -24.5), (147.2, -31.0), (144.8, -36.5), (120.5, -31.5), (138.0, -32.2))):
            pulse = 0.5 + 0.5 * math.sin(t * 9.0 + fk * 1.9)
            fx, fy = lonlat_to_screen(flon, flat, w, h, y_shift)
            r = (6.0 + 5.0 * pulse) * s
            wash_blob(dr, fx, fy - r * 0.3, r * 0.85, r * 1.25, (214, 72, 34), alpha=0.62 * alpha, lobes=8, scale=s, seed=950 + fk, edge_pool=False)

    if walk_p > 0.02:
        w_pts = [
            lonlat_to_screen(133.5, -24.0, w, h, y_shift),
            lonlat_to_screen(139.0, -28.0, w, h, y_shift),
            lonlat_to_screen(145.5, -34.0, w, h, y_shift),
            lonlat_to_screen(149.2, -37.2, w, h, y_shift),
        ]
        draw_wc_stroke(dr, w_pts, 6.2, (207, 79, 44), alpha=0.88 * alpha, profile="brush", bristles=3, progress=walk_p, scale=s, seed=977)
        if walk_p > 0.88:
            tip = w_pts[-1]
            dr.polygon(
                [(tip[0] + 10 * s, tip[1] + 5 * s), (tip[0] - 8 * s, tip[1] - 9 * s), (tip[0] - 4 * s, tip[1] + 10 * s)],
                fill=(207, 79, 44, int(230 * alpha)),
            )

    from movipy.engines.watercolor_wash import _blend_rgba_nb

    ov_arr = np.asarray(ov, dtype=np.uint8)
    _blend_rgba_nb(dst_rgb[:, :, :3], ov_arr, 0, 0, 1.0)
