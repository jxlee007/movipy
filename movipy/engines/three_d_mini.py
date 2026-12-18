"""Batch 7 specialized engines for 3D & Miniature styles:
1. brick-toy: Glossy ABS rounded bricks with studs + softbox rect highlights + real desk world
2. paper-popup: Hardcover book on oak desk + dark-brown-ink cut-paper cards with wide cream borders + curved page turns
3. tilt-shift: High-oblique sunny painted world + fast multi-band optical depth blur + speedometer pill
4. lowpoly-island: Orthographic pointy-top hex tiles (sunk dark sides, pastel caps) + faceted sea + lighthouse ribbon beam
5. glass-product: Dark-field radial studio, clear/frosted curved glass dispersion rims, exploded metallic dial parts, RGB caustics
6. memphis-diorama: Boiling 12fps organic grainy viewport over #FFFCF6 paper, indigo ink, purple halftone shadows, wave transitions
7. isometric-picture-book: Full-bleed warm concrete, floor-footprint painter's sort, 3-tone umber solids, hinged lid, scissor walkers
8. crayon-world: 12fps perspective 3D world redrawn in indigo outline + scribbled wax hatching on fixed #F4EFE3 paper tooth
"""
from __future__ import annotations

import math
from typing import Callable, Sequence

import numpy as np
from PIL import Image, ImageDraw

from movipy.canvas import Canvas, Color, parse_color
from movipy.gl3d import _shade_color
from movipy.math import clamp, hash1


# ---------------------------------------------------------------------------
# 1. BRICK TOY
# ---------------------------------------------------------------------------

def draw_brick_desk_world(c: Canvas, blur_props: bool = True) -> float:
    """Draws real walnut desk + blurred ceramic mug/book props + matte green baseplate. Returns baseplate floor y."""
    s = c.scale
    # Soft neutral daylight studio wall
    c.gradient_v("#D4DBE2", "#A9B5C2")
    if blur_props:
        # Out-of-focus real background props (ceramic teapot/mug + notebook stack)
        c.ellipse(c.w * 0.16, c.h * 0.44, 130 * s, 110 * s, fill=(196, 184, 168, 120))
        c.ellipse(c.w * 0.16, c.h * 0.44, 108 * s, 90 * s, fill=(228, 220, 206, 145))
        c.rect(c.w * 0.72, c.h * 0.38, 280 * s, 140 * s, fill=(122, 134, 148, 115), radius=12 * s)
        c.rect(c.w * 0.74, c.h * 0.43, 250 * s, 40 * s, fill=(224, 215, 198, 130), radius=6 * s)
    # Walnut timber desk surface
    fy = c.h * 0.64
    for band in range(8):
        y0 = fy + band * (c.h - fy) / 8.0
        f = band / 7.0
        c.rect(0, y0, c.w, (c.h - fy) / 8.0 + 2, fill=(int(122 - 32 * f), int(88 - 25 * f), int(62 - 19 * f)))
    for k in range(8):
        gy = fy + (k + 0.5) * (c.h - fy) / 8.0
        c.line(0, gy, c.w, gy + math.sin(k * 1.4) * 5 * s, color=(48, 32, 20, 55), width=2.2 * s)
    # Matte green baseplate (#237841) with top stud rows (matte per STYLE.md §2, NO bright clearcoat wash)
    bp_x, bp_w, bp_h = c.w * 0.12, c.w * 0.76, 42 * s
    c.polygon(
        [(bp_x + 48 * s, fy - bp_h), (bp_x + bp_w - 48 * s, fy - bp_h), (bp_x + bp_w, fy + 16 * s), (bp_x, fy + 16 * s)],
        fill="#237841",
        stroke="#164E29",
        width=2.0 * s,
    )
    for col in range(18):
        sx = bp_x + 68 * s + col * ((bp_w - 136 * s) / 17.0)
        c.ellipse(sx, fy - bp_h * 0.45, 11 * s, 4.5 * s, fill="#2A8B4C", stroke="#17522B", width=1.2 * s)
    return fy + 8 * s


def draw_brick_piece(
    c: Canvas,
    x: float,
    y: float,
    w_studs: int,
    h_plates: int,
    col: Color,
    stud_pitch: float = 28.0,
    tilt: float = 0.0,
    translucent: bool = False,
) -> None:
    """Draws a glossy ABS plastic brick with round top studs, contact AO seam, and rectangular softbox highlight."""
    s = c.scale
    bw = w_studs * stud_pitch * s
    bh = h_plates * 11.2 * s
    half_w, half_h = bw * 0.5, bh * 0.5
    alpha = 0.72 if translucent else 1.0
    # Contact AO shadow beneath brick
    c.rect(x - half_w + 2 * s, y + half_h - 1 * s, bw, 5 * s, fill=(18, 22, 26, 75), radius=2 * s)
    if abs(tilt) < 0.02:
        # Crisp rounded ABS body
        c.rect(x - half_w, y - half_h, bw, bh, fill=parse_color(col, alpha), stroke=(20, 26, 32, int(210 * alpha)), width=1.8 * s, radius=3.5 * s)
        # Bevel highlight edge + rectangular softbox reflection
        c.rect(x - half_w + 4 * s, y - half_h + 3 * s, bw * 0.24, bh - 7 * s, fill=(255, 255, 255, int(72 if not translucent else 120)), radius=1.5 * s)
        c.line(x - half_w + 3 * s, y - half_h + 2 * s, x + half_w - 3 * s, y - half_h + 2 * s, color=(255, 255, 255, int(125 * alpha)), width=1.5 * s)
        # Top studs (NO lettering)
        for st in range(w_studs):
            sx = x - half_w + (st + 0.5) * stud_pitch * s
            sw = stud_pitch * 0.56 * s
            sh = 5.5 * s
            c.rect(sx - sw * 0.5, y - half_h - sh, sw, sh, fill=parse_color(_shade_color(col, 1.06), alpha), stroke=(20, 26, 32, int(195 * alpha)), width=1.4 * s, radius=1.5 * s)
            c.line(sx - sw * 0.35, y - half_h - sh + 1.5 * s, sx + sw * 0.2, y - half_h - sh + 1.5 * s, color=(255, 255, 255, int(130 * alpha)), width=1.2 * s)
    else:
        ct, st_ = math.cos(tilt), math.sin(tilt)
        corners = [(-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h)]
        pts = [(x + px * ct - py * st_, y + px * st_ + py * ct) for px, py in corners]
        c.polygon(pts, fill=parse_color(col, alpha), stroke=(20, 26, 32, int(210 * alpha)), width=1.8 * s)


def draw_brick_worker(c: Canvas, x: float, fy: float, pose: str = "stand", helmet_col: Color = "#F2CD37", torso_col: Color = "#C91A09") -> None:
    """Custom brick-built character (1x1 brick legs, 2x2 torso, round arms, round 2x2 cap — NO minifigure trademark silhouette)."""
    s = c.scale
    # Legs (two 1x1x2 columns)
    draw_brick_piece(c, x - 9 * s, fy - 18 * s, 1, 3, "#1B2A34", stud_pitch=16)
    draw_brick_piece(c, x + 9 * s, fy - 18 * s, 1, 3, "#1B2A34", stud_pitch=16)
    # Torso (2x2 brick)
    draw_brick_piece(c, x, fy - 52 * s, 2, 3, torso_col, stud_pitch=20)
    # Head (1.5x1.5 yellow round-edged cylinder block + printed eye dots + helmet cap)
    draw_brick_piece(c, x, fy - 86 * s, 1, 3, "#F2CD37", stud_pitch=24)
    c.circle(x - 4 * s, fy - 88 * s, 2.2 * s, fill="#1B2A34")
    c.circle(x + 4 * s, fy - 88 * s, 2.2 * s, fill="#1B2A34")
    draw_brick_piece(c, x, fy - 108 * s, 2, 1, helmet_col, stud_pitch=18)
    # Articulated arms
    ang = -1.1 if pose == "cheer" else (-0.45 if pose == "reach" else 0.15)
    c.line(x - 20 * s, fy - 58 * s, x - 20 * s - math.cos(ang) * 26 * s, fy - 58 * s + math.sin(ang) * 26 * s, color="#1B2A34", width=7 * s)
    c.line(x + 20 * s, fy - 58 * s, x + 20 * s + math.cos(ang) * 26 * s, fy - 58 * s + math.sin(ang) * 26 * s, color=torso_col, width=7 * s)


# ---------------------------------------------------------------------------
# 2. PAPER POP-UP BOOK
# ---------------------------------------------------------------------------

def draw_popup_stage(c: Canvas, open_u: float = 1.0, cloth_col: Color = "#1F5566", page_col: Color = "#F6F0DF") -> tuple[float, float, float, float]:
    """Sunlit oak desk + hardcover pop-up book opening into backdrop sky board and ground page."""
    s = c.scale
    # Real warm oak table & softly shadowed lamp background
    c.gradient_v("#5E4836", "#8B6A4A")
    # Warm desk-lamp highlight cone
    for r_i, a in ((460, 22), (320, 32), (180, 40)):
        c.circle(c.w * 0.78, c.h * 0.24, r_i * s, fill=(255, 228, 178, a))
    # Table plane line
    c.rect(0, c.h * 0.44, c.w, c.h * 0.56, fill="#967454")
    # Open book geometry centered on table
    bx, bw = c.w * 0.13, c.w * 0.74
    gutter_y = c.h * 0.52
    top_y = gutter_y - 310 * s * clamp(open_u, 0.05, 1.0)
    # Book shadow on oak table
    c.polygon([(bx - 14 * s, c.h * 0.86), (bx + bw + 18 * s, c.h * 0.86), (bx + bw - 22 * s, gutter_y + 18 * s), (bx + 22 * s, gutter_y + 18 * s)], fill=(38, 25, 16, 85))
    # Upright standing cover/sky backdrop board
    if open_u > 0.08:
        c.polygon(
            [(bx + 36 * s, gutter_y), (bx + bw - 36 * s, gutter_y), (bx + bw - 68 * s, top_y), (bx + 68 * s, top_y)],
            fill=cloth_col,
            stroke="#13333E",
            width=3 * s,
        )
        # Inner painted sky paper pasted onto upper board
        c.polygon(
            [(bx + 54 * s, gutter_y - 8 * s), (bx + bw - 54 * s, gutter_y - 8 * s), (bx + bw - 84 * s, top_y + 16 * s), (bx + 84 * s, top_y + 16 * s)],
            fill="#C7EAE4",
            stroke="#3A2A24",
            width=2 * s,
        )
    # Lower open spread page + stacked paper edge block
    c.polygon(
        [(bx + 36 * s, gutter_y), (bx + bw - 36 * s, gutter_y), (bx + bw, c.h * 0.84), (bx, c.h * 0.84)],
        fill=page_col,
        stroke="#3A2A24",
        width=2.5 * s,
    )
    c.rect(bx, c.h * 0.84, bw, 16 * s, fill="#DFD5BF", stroke="#3A2A24", width=1.8 * s)
    c.line(bx + 36 * s, gutter_y, bx + bw - 36 * s, gutter_y, color="#B9AD9C", width=3.0 * s)
    return (bx + 44 * s, top_y + 16 * s, bw - 88 * s, c.h * 0.84 - (top_y + 16 * s))


def draw_cut_paper_piece(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    base_y: float,
    pop_u: float,
    fill_col: Color,
    shade_col: Color | None = None,
) -> None:
    """Renders a cut-paper diorama polygon hinged at bottom edge `base_y` with grey edge + off-white #FFFDF7 cut border + #3A2A24 dark-brown ink."""
    if pop_u <= 0.02 or len(pts) < 3:
        return
    s = c.scale
    u = clamp(pop_u, 0.0, 1.35)
    # Foreshorten vertical height about base_y as card hinges upright
    p_pts = [(x, base_y - (base_y - y) * u) for x, y in pts]
    # Cardboard thickness offset down (#B9AD9C)
    thick_pts = [(x, y + 3.5 * s) for x, y in p_pts]
    c.polyline(thick_pts, color="#B9AD9C", width=10 * s, closed=True)
    # Off-white cut-paper silhouette border (#FFFDF7)
    c.polyline(p_pts, color="#FFFDF7", width=11 * s, closed=True)
    c.polygon(p_pts, fill="#FFFDF7")
    # Inner art fill + crescent dark-brown outline (#3A2A24)
    c.polygon(p_pts, fill=fill_col, stroke="#3A2A24", width=2.8 * s)
    if shade_col is not None:
        # Crisp flat shadow strip along right/bottom edge (no smooth 3D shading)
        sub = p_pts[: len(p_pts) // 2 + 1]
        if len(sub) >= 3:
            c.polygon(sub, fill=parse_color(shade_col, 0.38))


def draw_curling_page(c: Canvas, turn_u: float, old_col: Color, new_col: Color, gutter_y: float) -> None:
    """Multi-segment arched curling book leaf mid-page-turn."""
    s = c.scale
    u = clamp(turn_u, 0.0, 1.0)
    bx, bw = c.w * 0.13, c.w * 0.74
    arch_y = gutter_y - math.sin(u * math.pi) * 240 * s
    col = old_col if u < 0.5 else new_col
    c.polygon(
        [(bx + 36 * s, gutter_y), (bx + bw - 36 * s, gutter_y), (bx + bw - 14 * s, arch_y), (bx + 14 * s, arch_y)],
        fill=col,
        stroke="#3A2A24",
        width=2.6 * s,
    )


# ---------------------------------------------------------------------------
# 3. TILT-SHIFT MINIATURE
# ---------------------------------------------------------------------------

def apply_tiltshift_band(c: Canvas, focus_y_norm: float = 0.50, band_half: float = 0.15, max_down: int = 8) -> None:
    """Fast NumPy optical tilt-shift blur band + sunny painted-model saturation lift."""
    c.sync_to_buf()
    arr = c.buf[:, :, :3].astype(np.float32)
    h, w, _ = arr.shape
    # Downsample twice smoothly for outer soft bokeh blur (fast!)
    sm_w = max(16, w // max_down)
    sm_h = max(16, h // max_down)
    pil_rgb = Image.fromarray(c.buf[:, :, :3], mode="RGB")
    blur_img = pil_rgb.resize((sm_w, sm_h), Image.BILINEAR).resize((w, h), Image.BILINEAR)
    blur = np.asarray(blur_img, dtype=np.float32)
    # Row-wise blur mask: 0 inside sharp focal strip, tapering up/down to 1
    y_norm = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    dy = np.maximum(0.0, np.abs(y_norm - focus_y_norm) - band_half)
    coc = np.clip((dy / max(0.08, 0.45)) ** 1.15, 0.0, 0.94)
    out = arr * (1.0 - coc) + blur * coc
    # Sunny model-railway saturation boost (×1.32)
    lum = (0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] + 0.114 * out[:, :, 2])[:, :, None]
    out = np.clip(lum + (out - lum) * 1.32, 0, 255)
    c.buf[:, :, :3] = out.astype(np.uint8)
    c.buf[:, :, 3] = 255
    c.sync_from_buf()


def draw_speed_badge(c: Canvas, clock_str: str, rate_str: str, realtime: bool = False) -> None:
    """Top-left monospace time-lapse speedometer readout (`×24 TIME-LAPSE` amber vs `×1 REAL TIME` green)."""
    s = c.scale
    c.rect(28 * s, 24 * s, 286 * s, 44 * s, fill=(14, 18, 22, 220), stroke="#4B5563", width=1.6 * s, radius=8 * s)
    dot_col = "#34D399" if realtime else "#FBBF24"
    c.circle(50 * s, 46 * s, 6 * s, fill=dot_col)
    c.text(f"{clock_str}  {rate_str}", 180 * s, 46 * s, size=17, color=dot_col, role="mono", bold=True, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 4. LOW-POLY ISOMETRIC ISLAND
# ---------------------------------------------------------------------------

def draw_ortho_sea(c: Canvas, t: float, zenith: Color, horizon: Color, deep: Color, shallow: Color, stars: float = 0.0) -> None:
    """Flat screen-space sky gradient with stars at night + faceted flat-shaded sinusoidal isometric sea."""
    s = c.scale
    sky_h = int(c.h * 0.34)
    c.gradient_v(zenith, horizon)
    c.rect(0, sky_h, c.w, c.h - sky_h, fill=deep)
    c.rect(0, sky_h, c.w, (c.h - sky_h) * 0.35, fill=shallow)
    if stars > 0.05:
        for k in range(36):
            sx = hash1(k * 19 + 3) * c.w
            sy = hash1(k * 43 + 7) * sky_h * 0.86
            tw = 0.5 + 0.5 * math.sin(t * 3.0 + k)
            c.circle(sx, sy, (1.4 + 1.2 * tw) * s, fill=(244, 246, 255, int(230 * stars * tw)))
    # Faceted water triangle mesh shimmer across lower region
    cols, rows = 14, 8
    dx = c.w / cols
    dy = (c.h - sky_h) / rows
    for r in range(rows):
        for col in range(cols):
            x0 = col * dx
            y0 = sky_h + r * dy
            wob = math.sin(col * 0.9 + r * 0.7 + t * 2.2)
            fac = 1.0 + 0.08 * wob
            c.polygon([(x0, y0), (x0 + dx + 1, y0), (x0 + dx * 0.5, y0 + dy + 1)], fill=_shade_color(shallow if r < 2 else deep, fac))


def draw_hex_tile(
    c: Canvas,
    cx: float,
    cy: float,
    radius: float,
    height: float,
    top_col: Color,
    side_col: Color,
    rise_u: float = 1.0,
) -> tuple[float, float]:
    """Pointy-top hexagonal prism column in orthographic isometric projection with sunk dark side & separate top cap."""
    s = c.scale
    if rise_u <= 0.01:
        return (cx, cy)
    u = clamp(rise_u, 0.0, 1.25)
    h_px = height * u * s
    rx = radius * s
    ry = radius * 0.52 * s
    # Pointy-top hex vertices on top plane (cy - h_px)
    angles = (-90, -30, 30, 90, 150, 210)
    top_pts = [(cx + rx * math.cos(math.radians(a)), cy - h_px + ry * math.sin(math.radians(a))) for a in angles]
    # Draw lower front 3 side panels (indices 1..4) sunk slightly below top cap
    side_top = [(px, py + 4 * s) for px, py in top_pts]
    side_bot = [(px, py + h_px) for px, py in top_pts]
    c.polygon([side_top[1], side_top[2], side_bot[2], side_bot[1]], fill=_shade_color(side_col, 0.78))
    c.polygon([side_top[2], side_top[3], side_bot[3], side_bot[2]], fill=_shade_color(side_col, 0.92))
    c.polygon([side_top[3], side_top[4], side_bot[4], side_bot[3]], fill=_shade_color(side_col, 1.04))
    # Top pastel cap
    c.polygon(top_pts, fill=top_col)
    return (cx, cy - h_px)


# ---------------------------------------------------------------------------
# 5. GLASS PRODUCT RENDER
# ---------------------------------------------------------------------------

def draw_glass_studio_floor(c: Canvas, pulse_u: float = 0.0, accent: Color = "#62DCFF") -> None:
    """Dark-field radial studio (#000000 edge -> #23282F center sweep) + black mirror floor + RGB offset dispersion caustic rings."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#010203")
    for rad, a in ((480, 18), (340, 28), (210, 34)):
        c.circle(c.w * 0.5, c.h * 0.44, rad * s, fill=(38, 44, 52, a))
    # Glossy black studio floor ellipse fade
    c.ellipse(c.w * 0.5, c.h * 0.76, 560 * s, 96 * s, fill=(14, 17, 22, 165))
    # RGB-split caustic lens rings on floor
    r_base = (120 + 280 * clamp(pulse_u, 0.0, 1.0)) * s
    fade = max(0.18, 1.0 - pulse_u * 0.65)
    for dr, col in ((-5 * s, (98, 220, 255, int(90 * fade))), (0.0, (255, 255, 255, int(75 * fade))), (5 * s, (169, 139, 255, int(90 * fade)))):
        c.ellipse(c.w * 0.5, c.h * 0.74, r_base + dr, (r_base + dr) * 0.22, stroke=col, width=2.4 * s)
    if pulse_u > 0.02:
        c.ellipse(c.w * 0.5, c.h * 0.74, r_base * 0.58, r_base * 0.13, stroke=parse_color(accent, 0.42 * fade), width=3.0 * s)


def draw_glass_ring_lens(c: Canvas, cx: float, cy: float, r: float, sweep_ang: float, glow_u: float = 0.0, accent: Color = "#62DCFF") -> None:
    """Renders clear sapphire lens rim with moving emissive strip reflection + RGB dispersion arcs + satin metal inner core."""
    s = c.scale
    rs = r * s
    # Subtle frosted body interior
    c.circle(cx, cy, rs, fill=(26, 32, 38, 120))
    # Chromatic dispersion arcs at thick beveled outer rim
    c.circle(cx - 2.5 * s, cy, rs, stroke=(98, 220, 255, 115), width=4.0 * s)
    c.circle(cx + 2.5 * s, cy, rs, stroke=(169, 139, 255, 115), width=4.0 * s)
    c.circle(cx, cy, rs, stroke="#E6EEF5", width=2.6 * s)
    # Rotating emissive strip-light reflection along bezel curve
    arc_pts = [(cx + math.cos(sweep_ang + k * 0.08) * (rs - 4 * s), cy + math.sin(sweep_ang + k * 0.08) * (rs - 4 * s)) for k in range(-6, 7)]
    c.polyline(arc_pts, color="#FFFFFF", width=5.0 * s)
    # Internal glowing cyan->violet light guide ring
    if glow_u > 0.02:
        for mult, a in ((16, int(36 * glow_u)), (8, int(90 * glow_u))):
            c.circle(cx, cy, rs * 0.68, stroke=(98, 220, 255, a), width=mult * s)
        c.circle(cx, cy, rs * 0.68, stroke=parse_color(accent, glow_u), width=4.2 * s)
        c.circle(cx, cy, rs * 0.68, stroke=(245, 252, 255, int(220 * glow_u)), width=1.6 * s)


# ---------------------------------------------------------------------------
# 6. MEMPHIS DIORAMA
# ---------------------------------------------------------------------------

def draw_memphis_viewport(
    c: Canvas,
    t: float,
    open_u: float,
    inner_fn: Callable[[Canvas], None],
) -> tuple[float, float, float, float]:
    """Warm white #FFFCF6 surround with 12fps organic rounded frame growing open from center."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#FFFCF6")
    u = clamp(open_u, 0.0, 1.0)
    if u <= 0.02:
        return (c.w * 0.5, c.h * 0.42, 0.0, 0.0)
    # Target 1520x744 viewport ratio (~79% w, ~69% h, placed slightly above center)
    tw, th = c.w * 0.80 * u, c.h * 0.68 * u
    cx, cy = c.w * 0.5, c.h * 0.42
    vx, vy = cx - tw * 0.5, cy - th * 0.5
    inner_c = Canvas(c.w, c.h)
    inner_fn(inner_c)
    inner_c.sync_to_buf()
    c.sync_to_buf()
    # Build boiling 12fps grainy rounded mask
    t12 = math.floor(t * 12.0)
    m_img = Image.new("L", (c.w, c.h), 0)
    md = ImageDraw.Draw(m_img)
    rad = int(34 * s * u)
    md.rounded_rectangle([int(vx), int(vy), int(vx + tw), int(vy + th)], radius=rad, fill=255)
    mask = np.asarray(m_img, dtype=np.float32) / 255.0
    m3 = mask[:, :, None]
    out = c.buf[:, :, :3].astype(np.float32) * (1.0 - m3) + inner_c.buf[:, :, :3].astype(np.float32) * m3
    c.buf[:, :, :3] = np.clip(out, 0, 255).astype(np.uint8)
    c.buf[:, :, 3] = 255
    c.sync_from_buf()
    # Deep-indigo ink border with tiny 12fps stipple grain around perimeter
    ink = "#25214A"
    c.rect(vx, vy, tw, th, stroke=ink, width=3.0 * s, radius=34 * s)
    for k in range(36):
        ang = (k / 36.0) * math.tau
        gx = cx + (tw * 0.5 + (hash1(t12 * 13 + k) - 0.5) * 6 * s) * math.cos(ang)
        gy = cy + (th * 0.5 + (hash1(t12 * 29 + k) - 0.5) * 6 * s) * math.sin(ang)
        c.circle(gx, gy, 1.6 * s, fill=ink)
    return (vx, vy, tw, th)


def draw_memphis_house(c: Canvas, x: float, y: float, w: float, h: float, wall_col: Color, roof_col: Color, lamp_on: bool = False) -> None:
    """Flat Memphis 3-tone building with deep-indigo #25214A ink outline, purple halftone shadow, shuttered windows, flower box."""
    s = c.scale
    ink = "#25214A"
    # Purple shadow slab with halftone dots
    sh_col = "#A48AD4"
    c.polygon([(x + w * 0.5, y), (x + w * 0.95, y + 18 * s), (x + w * 0.95, y + 32 * s), (x - w * 0.25, y + 32 * s)], fill=sh_col)
    for dot_i in range(4):
        c.circle(x + (-0.1 + dot_i * 0.26) * w, y + 20 * s, 2.2 * s, fill="#D6C6F4")
    # Building box (flat front + shaded side)
    c.rect(x - w * 0.5, y - h, w * 0.65, h, fill=wall_col, stroke=ink, width=2.4 * s)
    c.rect(x + w * 0.15, y - h, w * 0.35, h, fill=_shade_color(wall_col, 0.78), stroke=ink, width=2.4 * s)
    # Pitched coral/cobalt roof
    c.polygon([(x - w * 0.58, y - h), (x + w * 0.15, y - h), (x - w * 0.18, y - h - 28 * s)], fill=roof_col, stroke=ink, width=2.4 * s)
    c.polygon([(x + w * 0.15, y - h), (x + w * 0.56, y - h), (x + w * 0.24, y - h - 28 * s), (x - w * 0.18, y - h - 28 * s)], fill=_shade_color(roof_col, 0.82), stroke=ink, width=2.4 * s)
    # Lit or glass windows
    wcol = "#FFD36E" if lamp_on else "#B8DDF2"
    c.rect(x - w * 0.35, y - h * 0.72, w * 0.28, h * 0.30, fill=wcol, stroke=ink, width=2.0 * s)
    if lamp_on:
        c.ellipse(x, y + 12 * s, w * 0.45, 10 * s, fill=(255, 211, 110, 145))


# ---------------------------------------------------------------------------
# 7. ISOMETRIC PEOPLE SCENE
# ---------------------------------------------------------------------------

def draw_iso_figure_back(c: Canvas, x: float, fy: float, top_col: Color, walk_phase: float = 0.0, scale_f: float = 1.0) -> None:
    """Slim faceless isometric figure seen from behind (sliver of ear skin, two-tone top, scissored legs, dark shoes)."""
    s = c.scale * scale_f
    leg_swing = math.sin(walk_phase) * 9.0 * s
    bob = abs(math.cos(walk_phase)) * 2.5 * s
    # Two dark legs
    c.line(x - 4 * s, fy - 24 * s, x - 4 * s - leg_swing, fy - bob, color="#2A2E29", width=4.8 * s)
    c.line(x + 4 * s, fy - 24 * s, x + 4 * s + leg_swing, fy - bob * 0.5, color="#3A4038", width=4.8 * s)
    # Dark shoes
    c.circle(x - 4 * s - leg_swing, fy - bob, 3.0 * s, fill="#1E201D")
    c.circle(x + 4 * s + leg_swing, fy - bob * 0.5, 3.0 * s, fill="#1E201D")
    # Slim two-tone torso
    c.rect(x - 10 * s, fy - 52 * s - bob, 20 * s, 28 * s, fill=top_col, stroke="#2A2E29", width=1.4 * s, radius=4 * s)
    c.rect(x + 1 * s, fy - 52 * s - bob, 9 * s, 28 * s, fill=_shade_color(top_col, 0.84), radius=2 * s)
    # Round dark-hair back-of-head with subtle warm skin ear sliver
    c.circle(x + 6 * s, fy - 61 * s - bob, 3.2 * s, fill="#D4AA84")
    c.circle(x, fy - 62 * s - bob, 7.6 * s, fill="#2A2E29")


# ---------------------------------------------------------------------------
# 8. CRAYON WORLD 3D
# ---------------------------------------------------------------------------

def draw_crayon_hatch_poly(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    col: Color,
    line_col: Color | None = "#2C2F6B",
    hatch_gap: float = 11.0,
    tilt_rad: float = -0.35,
    pressure: float = 0.72,
    t_step: int = 0,
    anchor: tuple[float, float] = (0.0, 0.0),
) -> None:
    """Childlike scribbled crayon hatching locked to `anchor` with indigo #2C2F6B wobbly outline (never black)."""
    if len(pts) < 3:
        return
    s = c.scale
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    # Soft pale wax underwash inside polygon
    c.polygon(pts, fill=parse_color(col, 0.42 * pressure))
    # Scribbled angled crayon strokes inside bounding box clipped cleanly via PIL path
    step = max(5.0, hatch_gap * s)
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    span_x = (max_x - min_x) * 0.44
    n_rows = max(2, int((max_y - min_y) / step))
    for r in range(n_rows):
        if hash1(r * 19 + int(anchor[0]) + t_step * 0) < 0.14:
            continue
        yy = min_y + (r + 0.5) * step
        # Wobbly leaning stroke tied to polygon center
        t_y = (yy - cy) / max(1.0, (max_y - min_y) * 0.5)
        width_scale = max(0.25, 1.0 - 0.55 * abs(t_y))
        x0 = cx - span_x * width_scale + (hash1(r * 13) - 0.5) * 8 * s
        x1 = cx + span_x * width_scale + (hash1(r * 29) - 0.5) * 8 * s
        dy = math.tan(tilt_rad) * (x1 - x0) * 0.12
        c.line(x0, yy - dy, x1, yy + dy, color=parse_color(col, min(0.95, 0.65 * pressure + 0.25)), width=max(2.2, 4.2 * s))
    # Wobbly indigo outline only when requested (never draw along outer frame edges!)
    if line_col is not None:
        wob_pts = []
        for idx, (px, py) in enumerate(pts):
            jx = (hash1(t_step * 7 + idx * 17) - 0.5) * 3.0 * s
            jy = (hash1(t_step * 11 + idx * 23) - 0.5) * 3.0 * s
            wob_pts.append((px + jx, py + jy))
        c.polyline(wob_pts, color=line_col, width=max(1.8, 3.0 * s), closed=True)


def apply_crayon_paper_tooth(c: Canvas, strength: float = 0.045) -> None:
    """Subtle stationary cotton paper grain (#F4EFE3 tone) that never moves across frames."""
    c.sync_to_buf()
    h, w, _ = c.buf.shape
    rng = np.random.default_rng(109)  # Fixed seed -> stationary paper sheet!
    tooth = (rng.normal(0.0, strength * 255.0, (h, w, 1))).astype(np.float32)
    c.buf[:, :, :3] = np.clip(c.buf[:, :, :3].astype(np.float32) + tooth, 0, 255).astype(np.uint8)
    c.buf[:, :, 3] = 255
    c.sync_from_buf()
