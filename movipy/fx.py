"""High-level style-family visual effects (particles, flow lines, oscilloscope, radar, ink, isometric, transitions)."""
from __future__ import annotations

import math
from typing import Sequence

import numpy as np

from . import gl3d, shaders
from .canvas import Canvas, Color, parse_color
from .math import TAU, clamp, eo, hash1, lerp, seg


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


def angular_ninja_pose(
    c: Canvas,
    cx: float,
    cy: float,
    t: float,
    pose: str = "crouch",
    scale: float = 1.0,
    facing: int = 1,
    ink: Color = "#0B0C10",
    shadow: Color = "#2B3040",
    scarf: Color = "#E62038",
    eye: Color = "#E62038",
    outline: float = 6.0,
) -> None:
    """Chiseled polygon ninja hero: poses quantize to 12 fps (twos) while scarf trails smoothly on 24 fps (ones)."""
    s = c.scale * scale
    w_ink = max(2.0, outline * s)
    d = 1.0 if facing >= 0 else -1.0
    # Body steps on twos (12 fps)
    t2 = math.floor(t * 12.0) / 12.0
    bob = math.sin(t2 * 9.0) * 6.0 * s

    if pose == "dash":
        lean = 44.0 * d * s
        by = cy - 10.0 * s + bob * 0.5
        torso = [(cx - 34 * d * s, by + 34 * s), (cx + 28 * d * s + lean, by - 58 * s), (cx + 70 * d * s + lean, by - 26 * s), (cx + 10 * d * s, by + 46 * s)]
        leg_b = [(cx - 26 * d * s, by + 30 * s), (cx - 115 * d * s, by + 94 * s), (cx - 88 * d * s, by + 112 * s), (cx + 2 * d * s, by + 46 * s)]
        leg_f = [(cx + 4 * d * s, by + 36 * s), (cx + 88 * d * s, by + 54 * s), (cx + 68 * d * s, by + 84 * s), (cx - 8 * d * s, by + 54 * s)]
        hx, hy = cx + 48 * d * s + lean * 0.7, by - 78 * s
        arm_b = [(cx + 18 * d * s, by - 36 * s), (cx - 96 * d * s, by - 8 * s), (cx - 82 * d * s, by + 14 * s), (cx + 24 * d * s, by - 14 * s)]
    elif pose == "land":
        by = cy + 16.0 * s + bob * 0.4
        torso = [(cx - 46 * s, by - 54 * s), (cx + 46 * s, by - 54 * s), (cx + 30 * s, by + 40 * s), (cx - 30 * s, by + 40 * s)]
        leg_b = [(cx - 30 * s, by + 34 * s), (cx - 102 * s, by + 108 * s), (cx - 64 * s, by + 114 * s), (cx - 6 * s, by + 46 * s)]
        leg_f = [(cx + 30 * s, by + 34 * s), (cx + 106 * s, by + 108 * s), (cx + 68 * s, by + 114 * s), (cx + 8 * s, by + 46 * s)]
        hx, hy = cx + 4.0 * d * s, by - 84.0 * s
        arm_b = [(cx - 44 * s, by - 46 * s), (cx - 118 * s, by + 14 * s), (cx - 96 * s, by + 28 * s), (cx - 28 * s, by - 18 * s)]
    else:  # crouch
        by = cy + 14.0 * s + bob
        torso = [(cx - 42 * d * s, by - 42 * s), (cx + 38 * d * s, by - 60 * s), (cx + 28 * d * s, by + 38 * s), (cx - 28 * d * s, by + 38 * s)]
        leg_b = [(cx - 28 * d * s, by + 28 * s), (cx - 94 * d * s, by + 98 * s), (cx - 48 * d * s, by + 102 * s), (cx - 2 * d * s, by + 42 * s)]
        leg_f = [(cx + 16 * d * s, by + 32 * s), (cx + 84 * d * s, by + 98 * s), (cx + 38 * d * s, by + 102 * s), (cx - 2 * d * s, by + 46 * s)]
        hx, hy = cx + 14 * d * s, by - 82 * s
        arm_b = [(cx + 26 * d * s, by - 44 * s), (cx + 96 * d * s, by - 14 * s), (cx + 78 * d * s, by + 8 * s), (cx + 18 * d * s, by - 18 * s)]

    # Smooth 24 fps snapping crimson scarf ribbon (sharp triangular wedges)
    wave1 = math.sin(t * 14.0) * 28.0 * s
    wave2 = math.cos(t * 18.0 - 0.8) * 42.0 * s
    nx, ny = hx - 8 * d * s, hy + 26 * s
    scarf_a = [
        (nx, ny - 12 * s),
        (nx - 140 * d * s, ny - 36 * s + wave1),
        (nx - 265 * d * s, ny - 6 * s + wave2),
        (nx - 165 * d * s, ny + 26 * s + wave1 * 0.7),
        (nx, ny + 14 * s),
    ]
    scarf_b = [
        (nx - 4 * d * s, ny - 4 * s),
        (nx - 115 * d * s, ny + 18 * s - wave1 * 0.6),
        (nx - 210 * d * s, ny + 48 * s - wave2 * 0.8),
        (nx - 118 * d * s, ny + 52 * s),
        (nx, ny + 16 * s),
    ]
    for poly in (scarf_b, scarf_a):
        c.polygon(poly, fill=scarf, stroke=ink, width=w_ink)
        # Hard-edged cel shadow triangle along scarf underside
        c.polygon([poly[0], poly[2], poly[3], poly[4]], fill=parse_color("#9E1022"), stroke=ink, width=max(1.5, w_ink * 0.6))

    # Limbs + Torso + Hard steel cel highlight/shadow facets
    for poly in (leg_b, leg_f, arm_b, torso):
        c.polygon(poly, fill=ink, stroke=ink, width=w_ink)
    c.polygon([torso[0], torso[1], ((torso[1][0] + torso[2][0]) * 0.5, (torso[1][1] + torso[2][1]) * 0.5), torso[3]], fill=shadow, stroke=ink, width=max(1.5, w_ink * 0.5))

    # Angular head + hair/cowl spikes
    head = [
        (hx - 28 * d * s, hy - 34 * s),
        (hx + 24 * d * s, hy - 42 * s),
        (hx + 34 * d * s, hy + 8 * s),
        (hx + 4 * d * s, hy + 30 * s),
        (hx - 30 * d * s, hy + 18 * s),
    ]
    spike1 = [(hx - 22 * d * s, hy - 32 * s), (hx - 62 * d * s, hy - 58 * s), (hx - 6 * d * s, hy - 42 * s)]
    spike2 = [(hx - 28 * d * s, hy - 14 * s), (hx - 74 * d * s, hy - 22 * s), (hx - 24 * d * s, hy + 6 * s)]
    c.polygon(spike1, fill=ink, stroke=ink, width=w_ink)
    c.polygon(spike2, fill=ink, stroke=ink, width=w_ink)
    c.polygon(head, fill=ink, stroke=ink, width=w_ink)
    # Crimson scarf collar wrap + sharp glowing crimson eye-slit
    c.polygon([(hx - 30 * d * s, hy + 14 * s), (hx + 24 * d * s, hy + 8 * s), (hx + 16 * d * s, hy + 34 * s), (hx - 26 * d * s, hy + 30 * s)], fill=scarf, stroke=ink, width=w_ink)
    c.polygon([(hx + 2 * d * s, hy - 14 * s), (hx + 28 * d * s, hy - 22 * s), (hx + 22 * d * s, hy - 6 * s)], fill=eye, stroke=ink, width=max(1.5, w_ink * 0.4))


def smear_wedges(
    c: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    p: float,
    crimson: Color = "#E62038",
    white: Color = "#F7F9FC",
    ink: Color = "#0B0C10",
) -> None:
    """Razor-sharp angular smear slash wedges pulsing along a fast action trajectory."""
    u = clamp(p)
    if u <= 0.01 or u >= 0.99:
        return
    s = c.scale
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    fade = math.sin(u * math.pi)
    for k, (off, wid, col) in enumerate(((-44, 34, crimson), (0, 44, white), (48, 26, crimson))):
        hx = lerp(x0, x1, clamp(u * 1.15 - k * 0.07))
        hy = lerp(y0, y1, clamp(u * 1.15 - k * 0.07))
        tx = hx - ux * (290 + k * 55) * s * fade
        ty = hy - uy * (290 + k * 55) * s * fade
        ox, oy = nx * off * s, ny * off * s
        w = wid * s * fade
        poly = [
            (hx + ox, hy + oy),
            (tx + ox + nx * w, ty + oy + ny * w),
            (tx + ox - ux * 65 * s, ty + oy - uy * 65 * s),
            (tx + ox - nx * w * 0.6, ty + oy - ny * w * 0.6),
        ]
        c.polygon(poly, fill=col, stroke=ink, width=max(2.0, 5.0 * s))


def smoke_bomb_wipe(
    c: Canvas,
    p: float,
    green: Color = "#7CFF3A",
    white: Color = "#F7F9FC",
    ink: Color = "#0B0C10",
) -> None:
    """Flat layered geometric acid-green + white smoke polygons bursting to transition shots."""
    u = clamp(p)
    if u <= 0.005 or u >= 0.995:
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.5
    amp = math.sin(u * math.pi) ** 0.65
    if amp <= 0.02:
        return
    w_ink = max(2.5, 6.0 * s)
    puffs = [
        (0.0, 0.0, 1.05, green),
        (-0.34, -0.18, 0.68, white),
        (0.36, -0.16, 0.66, white),
        (-0.30, 0.22, 0.64, green),
        (0.32, 0.20, 0.70, white),
        (-0.08, -0.32, 0.58, green),
        (0.10, 0.30, 0.60, white),
    ]
    for ox, oy, mult, col in puffs:
        px = cx + ox * c.w * (0.25 + 0.75 * u)
        py = cy + oy * c.h * (0.25 + 0.75 * u)
        rad = min(c.w, c.h) * 0.62 * mult * amp
        pts = []
        sides = 7
        for k in range(sides):
            ang = k * (TAU / sides) + (ox + oy) * 2.1
            jitter = 0.78 + 0.38 * hash1(int(abs(ox * 100)) + k * 5)
            pts.append((px + math.cos(ang) * rad * jitter, py + math.sin(ang) * rad * jitter))
        c.polygon(pts, fill=col, stroke=ink, width=w_ink)


def impact_flash(
    c: Canvas,
    t: float,
    t_hit: float,
    fps: float = 24.0,
    bg_a: Color = "#0B0C10",
    bg_b: Color = "#E62038",
) -> bool:
    """2-frame inverted black/crimson impact flash; returns True if an impact frame was drawn."""
    dt = t - t_hit
    frame_span = 2.0 / max(12.0, fps)
    if dt < 0.0 or dt >= frame_span:
        return False
    first = dt < (frame_span * 0.5)
    bg = bg_b if first else bg_a
    fg = bg_a if first else "#F7F9FC"
    c.clear(bg)
    cx, cy = c.w * 0.5, c.h * 0.48
    s = c.scale
    for k in range(12):
        ang = k * (TAU / 12.0) + (0.14 if first else 0.0)
        r0 = 90 * s
        r1 = 980 * s
        a1, a2 = ang - 0.07, ang + 0.07
        poly = [
            (cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
            (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1),
            (cx + math.cos(a2) * r1, cy + math.sin(a2) * r1),
        ]
        c.polygon(poly, fill=fg)
    return True


def _rot_pts(pts: Sequence[tuple[float, float]], cx: float, cy: float, ang: float) -> list[tuple[float, float]]:
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def _soft_glow(
    buf: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    rgb: tuple[int, int, int],
    strength: float = 0.35,
) -> None:
    """Fast vectorized elliptical soft glow composited directly into RGBA buffer."""
    if strength <= 0.01 or rx < 1.0 or ry < 1.0:
        return
    h, w, _ = buf.shape
    x0 = max(0, int(cx - rx))
    x1 = min(w, int(cx + rx) + 1)
    y0 = max(0, int(cy - ry))
    y1 = min(h, int(cy + ry) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    xs = ((np.arange(x0, x1, dtype=np.float32) - cx) / rx)[None, :]
    ys = ((np.arange(y0, y1, dtype=np.float32) - cy) / ry)[:, None]
    d2 = xs * xs + ys * ys
    mask = np.clip(1.0 - d2, 0.0, 1.0)
    a = (mask * mask * float(clamp(strength)))[:, :, None]
    patch = buf[y0:y1, x0:x1, :3].astype(np.float32)
    col = np.array(rgb, dtype=np.float32)[None, None, :]
    buf[y0:y1, x0:x1, :3] = np.clip(patch * (1.0 - a) + col * a, 0, 255).astype(np.uint8)


def twilight_bazaar_sky(c: Canvas, t: float, px: float = 0.0, sky_only: bool = False) -> None:
    """3-stop twilight sky gradient, crescent moon, multi-plane bazaar domes/arches, and glowing lanterns."""
    s = c.scale
    ys = np.linspace(0.0, 1.0, c.h, dtype=np.float32)
    stops = np.array([0.0, 0.50, 0.82, 1.0], dtype=np.float32)
    r_ch = np.interp(ys, stops, [25.0, 62.0, 244.0, 217.0])[:, None]
    g_ch = np.interp(ys, stops, [21.0, 36.0, 162.0, 138.0])[:, None]
    b_ch = np.interp(ys, stops, [56.0, 107.0, 97.0, 78.0])[:, None]
    c.buf[:, :, 0] = r_ch.astype(np.uint8)
    c.buf[:, :, 1] = g_ch.astype(np.uint8)
    c.buf[:, :, 2] = b_ch.astype(np.uint8)
    c.buf[:, :, 3] = 255

    # Soft painterly twilight cloud bands + moon halo directly on c.buf
    for k in range(5):
        cy_c = c.h * (0.22 + k * 0.10)
        cx_c = c.w * (0.16 + k * 0.19) + px * 0.08 + math.sin(t * 0.35 + k) * 20 * s
        col_c = (244, 162, 97) if k >= 3 else (96, 56, 148)
        _soft_glow(c.buf, cx_c, cy_c, (290 + k * 35) * s, (34 + k * 6) * s, col_c, strength=0.22)

    mx, my = c.w * 0.81 + px * 0.10, c.h * 0.21
    _soft_glow(c.buf, mx, my, 150 * s, 150 * s, (140, 232, 255), strength=0.22)
    _soft_glow(c.buf, mx, my, 76 * s, 76 * s, (255, 209, 102), strength=0.28)
    c.sync_from_buf()

    # Twinkling stars + true crescent moon polygon
    for k in range(20):
        sx = ((hash1(k * 7 + 3) * 1.15) * c.w + px * 0.05) % c.w
        sy = (0.04 + hash1(k * 13 + 5) * 0.34) * c.h
        tw = 0.45 + 0.55 * math.sin(t * 2.4 + k * 1.3)
        c.circle(sx, sy, (1.5 + 1.4 * tw) * s, fill="#FFE6A3")

    crescent: list[tuple[float, float]] = []
    r_m = 36.0 * s
    for k in range(15):
        ang = lerp(-0.85, 2.35, k / 14.0)
        crescent.append((mx + math.cos(ang) * r_m, my + math.sin(ang) * r_m))
    for k in range(15):
        ang = lerp(2.35, -0.85, k / 14.0)
        crescent.append((mx + 12 * s + math.cos(ang) * (r_m * 0.84), my - 6 * s + math.sin(ang) * (r_m * 0.84)))
    c.polygon(crescent, fill="#FFF2B8", stroke="#FFD166", width=1.5 * s)

    if sky_only:
        return

    # Far bazaar dome & minaret skyline (parallax 0.26)
    base_far = c.h * 0.72
    far_x = px * 0.26
    for i in range(-1, 8):
        bx = i * 290 * s + far_x
        bh = (115 + 75 * hash1(i + 20)) * s
        bw = 260 * s
        c.rect(bx, base_far - bh, bw, bh + c.h * 0.3, fill="#24173D")
        if i % 2 == 0:
            dcx, dcy = bx + bw * 0.5, base_far - bh
            c.polygon(
                [(dcx - 54 * s, dcy), (dcx - 56 * s, dcy - 28 * s), (dcx - 28 * s, dcy - 54 * s), (dcx, dcy - 86 * s), (dcx + 28 * s, dcy - 54 * s), (dcx + 56 * s, dcy - 28 * s), (dcx + 54 * s, dcy)],
                fill="#24173D",
            )
        else:
            c.rect(bx + bw * 0.72, base_far - bh - 68 * s, 26 * s, 72 * s, fill="#24173D")
            c.polygon([(bx + bw * 0.72 + 13 * s, base_far - bh - 96 * s), (bx + bw * 0.72 - 2 * s, base_far - bh - 68 * s), (bx + bw * 0.72 + 28 * s, base_far - bh - 68 * s)], fill="#24173D")

    # Mid-plane terracotta & ochre bazaar arches + Mughal domes (parallax 0.50)
    base_mid = c.h * 0.79
    mid_x = px * 0.50
    for i in range(-1, 7):
        bx = i * 340 * s + mid_x
        bh = (100 + 60 * hash1(i + 45)) * s
        bw = 315 * s
        wall_col = "#B5533C" if i % 2 == 0 else "#D98A4E"
        trim_col = "#D98A4E" if i % 2 == 0 else "#B5533C"
        c.rect(bx, base_mid - bh, bw, bh + c.h * 0.25, fill=wall_col, stroke="#1F1830", width=2.5 * s)
        c.rect(bx - 6 * s, base_mid - bh - 12 * s, bw + 12 * s, 14 * s, fill=trim_col, stroke="#1F1830", width=2.0 * s)
        if i % 2 == 0:
            dcx, dcy = bx + bw * 0.34, base_mid - bh - 12 * s
            dome = [(dcx - 42 * s, dcy), (dcx - 46 * s, dcy - 22 * s), (dcx - 24 * s, dcy - 44 * s), (dcx, dcy - 68 * s), (dcx + 24 * s, dcy - 44 * s), (dcx + 46 * s, dcy - 22 * s), (dcx + 42 * s, dcy)]
            c.polygon(dome, fill=wall_col, stroke="#1F1830", width=2.4 * s)
            c.line(dcx, dcy - 68 * s, dcx, dcy - 84 * s, color="#FFB703", width=2.5 * s)
        ax = bx + bw * 0.58
        ay = base_mid - bh * 0.58
        c.polygon([(ax - 30 * s, base_mid), (ax - 30 * s, ay + 6 * s), (ax - 18 * s, ay - 14 * s), (ax, ay - 28 * s), (ax + 18 * s, ay - 14 * s), (ax + 30 * s, ay + 6 * s), (ax + 30 * s, base_mid)], fill="#1F1830")
        c.circle(ax, ay + 6 * s, 9 * s, fill="#FFB703")

    # Foreground terraced rooftop + soft glowing hanging bazaar lanterns (parallax 0.88)
    fg_x = px * 0.88
    ry = c.h * 0.795
    c.polygon([(0, ry), (c.w, ry), (c.w, c.h), (0, c.h)], fill="#1F1830")
    c.rect(0, ry, c.w, 16 * s, fill="#B5533C", stroke="#0D0E14", width=2.5 * s)

    lantern_coords: list[tuple[float, float, float]] = []
    c.sync_to_buf()
    for k in range(6):
        lx = ((k * 340 + 110) * s + fg_x) % (c.w + 260 * s) - 130 * s
        ly = c.h * (0.11 + 0.04 * math.sin(k * 1.6)) + 6 * s * math.sin(t * 2.2 + k)
        sway = math.sin(t * 2.4 + k * 0.9) * 9 * s
        lx2 = lx + sway
        pulse = 0.88 + 0.12 * math.sin(t * 5.0 + k * 1.7)
        _soft_glow(c.buf, lx2, ly + 18 * s, 68 * s * pulse, 68 * s * pulse, (244, 162, 97), strength=0.30)
        _soft_glow(c.buf, lx2, ly + 18 * s, 34 * s * pulse, 34 * s * pulse, (255, 209, 102), strength=0.45)
        lantern_coords.append((lx, ly, lx2))
    c.sync_from_buf()

    for lx, ly, lx2 in lantern_coords:
        c.line(lx, 0, lx2, ly, color="#1F1830", width=2.5 * s)
        lantern = [(lx2 - 11 * s, ly), (lx2 + 11 * s, ly), (lx2 + 17 * s, ly + 18 * s), (lx2 + 8 * s, ly + 36 * s), (lx2 - 8 * s, ly + 36 * s), (lx2 - 17 * s, ly + 18 * s)]
        c.polygon(lantern, fill="#FFB703", stroke="#1F1830", width=2.4 * s)
        c.polygon([(lx2, ly + 8 * s), (lx2 + 6 * s, ly + 18 * s), (lx2, ly + 28 * s), (lx2 - 6 * s, ly + 18 * s)], fill="#FFF8EB")


def twilight_cape_hero(
    c: Canvas,
    cx: float,
    cy: float,
    t: float,
    pose: str = "glide",
    scale: float = 1.0,
    facing: int = 1,
    rim_flash: float = 0.0,
) -> None:
    """Jet-black hooded silhouette with 24 fps sine-wave cape physics and cyan/gold moonlight rim."""
    s = c.scale * scale
    d = 1.0 if facing >= 0 else -1.0
    bob = math.sin(t * 4.2) * (9.0 if pose == "glide" else 2.5) * s

    if rim_flash > 0.02:
        rf = clamp(rim_flash)
        c.sync_to_buf()
        _soft_glow(c.buf, cx, cy - 10 * s, 250 * s, 210 * s, (140, 232, 255), strength=0.34 * rf)
        _soft_glow(c.buf, cx + 25 * d * s, cy - 30 * s, 140 * s, 120 * s, (255, 209, 102), strength=0.22 * rf)
        c.sync_from_buf()

    if pose == "glide":
        by = cy + bob
        torso = [(cx - 32 * d * s, by + 16 * s), (cx + 34 * d * s, by - 36 * s), (cx + 56 * d * s, by - 10 * s), (cx - 6 * d * s, by + 34 * s)]
        leg_b = [(cx - 24 * d * s, by + 22 * s), (cx - 108 * d * s, by + 64 * s), (cx - 90 * d * s, by + 84 * s), (cx - 6 * d * s, by + 34 * s)]
        leg_f = [(cx - 4 * d * s, by + 24 * s), (cx - 66 * d * s, by + 94 * s), (cx - 42 * d * s, by + 98 * s), (cx + 8 * d * s, by + 32 * s)]
        arm_f = [(cx + 28 * d * s, by - 26 * s), (cx + 102 * d * s, by - 40 * s), (cx + 96 * d * s, by - 20 * s), (cx + 24 * d * s, by - 6 * s)]
        hx, hy = cx + 44 * d * s, by - 56 * s
        cape_len, cape_drop = 325.0 * s, 52.0 * s
    elif pose == "watch":
        by = cy + bob
        torso = [(cx - 24 * d * s, by - 42 * s), (cx + 24 * d * s, by - 42 * s), (cx + 20 * d * s, by + 48 * s), (cx - 20 * d * s, by + 48 * s)]
        leg_b = [(cx - 18 * d * s, by + 42 * s), (cx - 32 * d * s, by + 108 * s), (cx - 8 * d * s, by + 108 * s), (cx, by + 48 * s)]
        leg_f = [(cx + 4 * d * s, by + 42 * s), (cx + 12 * d * s, by + 108 * s), (cx + 34 * d * s, by + 108 * s), (cx + 20 * d * s, by + 46 * s)]
        arm_f = torso
        hx, hy = cx + 4 * d * s, by - 68 * s
        cape_len, cape_drop = 230.0 * s, 114.0 * s
    else:  # land
        by = cy + bob
        torso = [(cx - 34 * d * s, by - 46 * s), (cx + 34 * d * s, by - 42 * s), (cx + 24 * d * s, by + 34 * s), (cx - 26 * d * s, by + 34 * s)]
        leg_b = [(cx - 24 * d * s, by + 26 * s), (cx - 88 * d * s, by + 98 * s), (cx - 56 * d * s, by + 104 * s), (cx - 4 * d * s, by + 38 * s)]
        leg_f = [(cx + 18 * d * s, by + 26 * s), (cx + 82 * d * s, by + 98 * s), (cx + 48 * d * s, by + 104 * s), (cx + 2 * d * s, by + 40 * s)]
        arm_f = [(cx + 26 * d * s, by - 32 * s), (cx + 88 * d * s, by + 22 * s), (cx + 68 * d * s, by + 34 * s), (cx + 14 * d * s, by - 10 * s)]
        hx, hy = cx + 8 * d * s, by - 72 * s
        cape_len, cape_drop = 305.0 * s, 92.0 * s

    # Smooth 24 fps traveling sine-wave cape polygon
    nx, ny = hx - 12 * d * s, hy + 20 * s
    top_pts: list[tuple[float, float]] = []
    bot_pts: list[tuple[float, float]] = []
    n_seg = 11
    for k in range(n_seg):
        u = k / (n_seg - 1)
        x_p = nx - d * cape_len * u
        wave = (math.sin(t * 9.5 - u * 5.2) * 26.0 + math.cos(t * 5.8 - u * 3.1) * 12.0) * s * (0.15 + 0.85 * u)
        spread = (14.0 + 82.0 * (u ** 0.85)) * s
        y_top = ny + cape_drop * (u ** 1.15) - 18.0 * s * u + wave
        y_bot = y_top + spread + math.cos(t * 8.2 - u * 4.5) * 10.0 * s * u
        top_pts.append((x_p, y_top))
        bot_pts.append((x_p, y_bot))

    cape_poly = top_pts + list(reversed(bot_pts))
    c.polygon(cape_poly, fill="#0D0E14")
    c.polyline(bot_pts[1:], color="#FFD166", width=max(1.8, (2.6 + 2.2 * rim_flash) * s))
    c.polyline(top_pts, color="#8CE8FF", width=max(2.4, (4.0 + 3.2 * rim_flash) * s))

    for poly in (leg_b, leg_f, arm_f, torso):
        c.polygon(poly, fill="#0D0E14")

    # Traveler pointed hood silhouette + crisp cyan/gold rim highlights
    hood = [
        (hx - 36 * d * s, hy + 16 * s),
        (hx - 24 * d * s, hy - 22 * s),
        (hx + 4 * d * s, hy - 42 * s),
        (hx + 28 * d * s, hy - 18 * s),
        (hx + 24 * d * s, hy + 12 * s),
        (hx + 4 * d * s, hy + 24 * s),
    ]
    c.polygon(hood, fill="#0D0E14")
    c.polyline(hood[:4], color="#8CE8FF", width=max(2.2, (3.8 + 2.8 * rim_flash) * s))
    c.polyline(torso[1:3], color="#8CE8FF", width=max(2.0, (3.2 + 2.2 * rim_flash) * s))
    c.polygon([(hx + 8 * d * s, hy - 8 * s), (hx + 22 * d * s, hy - 12 * s), (hx + 16 * d * s, hy - 2 * s)], fill="#8CE8FF")


def pen_book_projectiles(
    c: Canvas,
    x0: float,
    y0: float,
    tx: float,
    ty: float,
    progress: float,
) -> None:
    """Launch three spinning books and fountain pens along glowing cyan-and-gold curved arcs."""
    s = c.scale
    specs = (
        (0.00, 0.62, -165.0 * s, "pen"),
        (0.14, 0.78, -95.0 * s, "book"),
        (0.28, 0.94, -135.0 * s, "pen"),
    )
    heads: list[tuple[float, float, float, str]] = []
    for idx, (t_a, t_b, arc_h, kind) in enumerate(specs):
        u = seg(progress, t_a, t_b)
        if u <= 0.01 or u >= 0.995:
            continue
        cx_b = (x0 + tx) * 0.52
        cy_b = min(y0, ty) + arc_h
        trail: list[tuple[float, float]] = []
        for k in range(13):
            uk = clamp(u - (12 - k) * 0.022)
            px = (1 - uk) ** 2 * x0 + 2 * (1 - uk) * uk * cx_b + uk ** 2 * tx
            py = (1 - uk) ** 2 * y0 + 2 * (1 - uk) * uk * cy_b + uk ** 2 * ty
            trail.append((px, py))
        c.polyline(trail, color="#48E5FF", width=7.5 * s)
        c.polyline(trail[3:], color="#FFB703", width=3.5 * s)
        hx, hy = trail[-1]
        heads.append((hx, hy, u * 16.0 + idx * 1.9, kind))

    if heads:
        c.sync_to_buf()
        for hx, hy, _, _ in heads:
            _soft_glow(c.buf, hx, hy, 36 * s, 36 * s, (72, 229, 255), strength=0.42)
        c.sync_from_buf()

    for hx, hy, ang, kind in heads:
        if kind == "pen":
            body = _rot_pts([(-32 * s, -6.5 * s), (15 * s, -6.5 * s), (15 * s, 6.5 * s), (-32 * s, 6.5 * s)], hx, hy, ang)
            nib = _rot_pts([(15 * s, -8 * s), (42 * s, 0), (15 * s, 8 * s)], hx, hy, ang)
            c.polygon(body, fill="#191538", stroke="#48E5FF", width=2.8 * s)
            c.polygon(nib, fill="#FFB703", stroke="#FFF8EB", width=2.0 * s)
        else:
            lw = _rot_pts([(-30 * s, -16 * s), (0, -5 * s), (0, 18 * s), (-30 * s, 8 * s)], hx, hy, ang)
            rw = _rot_pts([(0, -5 * s), (30 * s, -16 * s), (30 * s, 8 * s), (0, 18 * s)], hx, hy, ang)
            c.polygon(lw, fill="#FFF8EB", stroke="#E63976", width=2.8 * s)
            c.polygon(rw, fill="#FFD166", stroke="#48E5FF", width=2.8 * s)


def truck_art_drone(
    c: Canvas,
    cx: float,
    cy: float,
    t: float,
    hit_p: float = 0.0,
    scale: float = 1.0,
) -> None:
    """Quirky brass truck-art mechanical eye drone that wobbles off balance when hit."""
    s = c.scale * scale
    hp = clamp(hit_p)
    tilt = math.sin(hp * 24.0) * 0.48 * math.exp(-hp * 1.3) + 0.34 * math.sin(hp * math.pi) if hp > 0.0 else math.sin(t * 2.2) * 0.06
    ox = cx + hp * 58.0 * s
    oy = cy + math.sin(t * 5.2) * 10.0 * s - hp * 24.0 * s

    if hp > 0.02:
        for k in range(8):
            ang = k * (TAU / 8.0) + hp * 6.0
            r_sp = (38 + hp * 115) * s
            c.circle(ox + math.cos(ang) * r_sp, oy + math.sin(ang) * r_sp, (7 - 4 * hp) * s, fill="#E63976" if k % 2 else "#48E5FF")

    rot_w = (18 + 38 * abs(math.cos(t * 22.0))) * s
    rotor = _rot_pts([(-rot_w, -64 * s), (rot_w, -64 * s), (rot_w * 0.8, -55 * s), (-rot_w * 0.8, -55 * s)], ox, oy, tilt)
    c.polygon(rotor, fill="#48E5FF", stroke="#1F1830", width=2.2 * s)

    crown = _rot_pts([(-30 * s, -38 * s), (-15 * s, -58 * s), (0, -46 * s), (15 * s, -58 * s), (30 * s, -38 * s)], ox, oy, tilt)
    c.polygon(crown, fill="#E63976", stroke="#FFB703", width=2.6 * s)

    body = _rot_pts([(-58 * s, -16 * s), (-34 * s, -42 * s), (34 * s, -42 * s), (58 * s, -16 * s), (44 * s, 34 * s), (-44 * s, 34 * s)], ox, oy, tilt)
    c.polygon(body, fill="#D98A4E", stroke="#1F1830", width=3.5 * s)
    fin_l = _rot_pts([(-58 * s, -14 * s), (-88 * s, -4 * s), (-72 * s, 26 * s), (-44 * s, 22 * s)], ox, oy, tilt)
    fin_r = _rot_pts([(58 * s, -14 * s), (88 * s, -4 * s), (72 * s, 26 * s), (44 * s, 22 * s)], ox, oy, tilt)
    c.polygon(fin_l, fill="#E63976", stroke="#FFB703", width=2.4 * s)
    c.polygon(fin_r, fill="#E63976", stroke="#FFB703", width=2.4 * s)

    for bx in (-32, -16, 0, 16, 32):
        px_b, py_b = _rot_pts([(bx * s, 23 * s)], ox, oy, tilt)[0]
        c.circle(px_b, py_b, 4.4 * s, fill="#48E5FF" if bx % 32 == 0 else "#FFB703")

    ex, ey = _rot_pts([(0.0, -6.0 * s)], ox, oy, tilt)[0]
    c.circle(ex, ey, 23 * s, fill="#191538", stroke="#FFB703", width=3.2 * s)
    c.circle(ex, ey, 14.5 * s, fill="#48E5FF")
    c.circle(ex + (4 * s if hp > 0 else 0), ey, 6.5 * s, fill="#E63976")



