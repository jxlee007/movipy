"""Batch 6 specialized engines: P3 CRT terminal grid, 4:3 silver silent-film gate, 1990s VHS camcorder corridor,
boiling scratch emulsion, double-exposure silhouette windows, FR-4 PCB light traces, firefly pointillism,
RK2 sea-chart streamlines, P31 oscilloscope beam, and rainy neon glass tubes.
"""
from __future__ import annotations

import math
from typing import Callable, Sequence

import numpy as np
from PIL import Image, ImageDraw

from movipy.canvas import Canvas, Color, parse_color
from movipy.math import clamp, hash1


def draw_crt_terminal_shell(c: Canvas, t: float, power: float = 1.0, phosphor: str = "#FFB000") -> tuple[float, float, float, float]:
    """Curved P3 amber monochrome glass tube bezel, scanline texture, and faint unlit glass reflection."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#040302")
    pad_x, pad_y = 44 * s, 32 * s
    gx, gy, gw, gh = pad_x, pad_y, c.w - 2 * pad_x, c.h - 2 * pad_y
    c.rect(gx, gy, gw, gh, fill="#0B0703", stroke="#24190C", width=5.0 * s, radius=28 * s)
    if power < 0.99:
        # Collapse or expand horizontally then vertically on CRT power cycle
        if power < 0.35:
            u = clamp(power / 0.35)
            c.circle(c.w * 0.5, c.h * 0.5, max(3.0, 22 * u) * s, fill="#FFEBB8")
        else:
            u = clamp((power - 0.35) / 0.65)
            hh = max(4.0, gh * u)
            c.rect(gx + 16 * s, c.h * 0.5 - hh * 0.5, gw - 32 * s, hh, fill="#191005", stroke=phosphor, width=2.0 * s, radius=14 * s)
    return (gx + 26 * s, gy + 24 * s, gw - 52 * s, gh - 48 * s)


def apply_crt_scanlines(c: Canvas, t: float, alpha: float = 0.24) -> None:
    """Subtle monochrome horizontal CRT scanlines + soft top-left glass reflection."""
    c.sync_to_buf()
    step = max(2, int(round(3 * c.scale)))
    dark = 1.0 - alpha
    c.buf[::step, :, :3] = (c.buf[::step, :, :3].astype(np.float32) * dark).astype(np.uint8)
    # 1% subtle HV flicker
    flk = 0.988 + 0.012 * math.sin(t * 47.0)
    c.buf[:, :, :3] = np.clip(c.buf[:, :, :3].astype(np.float32) * flk, 0, 255).astype(np.uint8)
    c.sync_from_buf()


def draw_silent_theatre_gate(
    c: Canvas,
    t: float,
    curtain_open: float = 1.0,
    iris_r: float | None = None,
    iris_xy: tuple[float, float] | None = None,
    sepia: float = 0.24,
) -> tuple[float, float, float, float]:
    """Draws 4:3 silver gate centered inside velvet theatre curtains; returns gate rect (gx, gy, gw, gh)."""
    s = c.scale
    gw = c.h * (4.0 / 3.0)
    gh = c.h
    gx = (c.w - gw) * 0.5
    gy = 0.0
    # Theatre velvet drape sides with footlight wash
    c.rect(0, 0, c.w, c.h, fill="#14080A")
    for k in range(6):
        fx = k * (gx / 6.0)
        c.rect(fx, 0, gx / 6.0 - 2 * s, c.h, fill="#2A0D12" if k % 2 == 0 else "#1B070B")
        rx = gx + gw + k * (gx / 6.0)
        c.rect(rx, 0, gx / 6.0 - 2 * s, c.h, fill="#2A0D12" if k % 2 == 0 else "#1B070B")
    # Silver stock gate with slight jitter weave
    wx = math.sin(t * 17.0) * 1.4 * s
    wy = math.cos(t * 13.0) * 1.1 * s
    c.rect(gx + wx, gy + wy, gw, gh, fill="#D8D2C2", stroke="#0B0A08", width=4.0 * s, radius=14 * s)
    if iris_r is not None:
        ix, iy = iris_xy or (gx + gw * 0.5, gh * 0.5)
        # Mask corners outside circle inside 4:3 gate cleanly via rings
        for ring in range(4):
            r_in = iris_r + ring * 22 * s
            c.circle(ix, iy, r_in + 16 * s, stroke=(12, 10, 8, 240 - ring * 30), width=28 * s)
    # Velvet curtains closing/opening
    if curtain_open < 0.99:
        cw = (c.w * 0.5) * (1.0 - curtain_open)
        c.rect(0, 0, cw, c.h, fill="#240A0E", stroke="#3B1218", width=3 * s)
        c.rect(c.w - cw, 0, cw, c.h, fill="#240A0E", stroke="#3B1218", width=3 * s)
    return (gx + wx, gy + wy, gw, gh)


def apply_silver_print_pass(c: Canvas, t: float, frame_idx: int, sepia: float = 0.24, damage: float = 0.35) -> None:
    """Applies subtle sepia print tone, projector flicker, and deterministic vertical emulsion scratches inside 4:3 gate."""
    s = c.scale
    gw = c.h * (4.0 / 3.0)
    gx = (c.w - gw) * 0.5
    # Vertical film scratches & dust inside 4:3 gate
    for k in range(3):
        if hash1(frame_idx * 17 + k) < damage:
            sx = gx + gw * (0.12 + 0.76 * hash1(frame_idx * 31 + k))
            sy0 = c.h * hash1(frame_idx * 11 + k) * 0.5
            sy1 = sy0 + c.h * (0.25 + 0.45 * hash1(frame_idx * 19 + k))
            col = (242, 236, 224, 150) if k % 2 == 0 else (28, 24, 20, 140)
            c.line(sx, sy0, sx, sy1, color=col, width=max(1.0, 1.4 * s))
    c.sync_to_buf()
    arr = c.buf.astype(np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    flk = 0.94 + 0.06 * math.sin(t * 36.0)
    # Only tint central 4:3 aperture (keep velvet curtains rich crimson)
    x0 = max(0, int(gx))
    x1 = min(c.w, int(gx + gw))
    l_gate = lum[:, x0:x1] * flk
    c.buf[:, x0:x1, 0] = np.clip(l_gate * (1.0 + 0.14 * sepia), 0, 255).astype(np.uint8)
    c.buf[:, x0:x1, 1] = np.clip(l_gate * (1.0 + 0.03 * sepia), 0, 255).astype(np.uint8)
    c.buf[:, x0:x1, 2] = np.clip(l_gate * (1.0 - 0.18 * sepia), 0, 255).astype(np.uint8)
    c.sync_from_buf()


def draw_vhs_corridor_pov(
    c: Canvas,
    t: float,
    walk_u: float,
    zoom: float = 1.0,
    tear_u: float = 0.0,
    flicker_dim: float = 1.0,
    exit_sign: bool = False,
    figure_u: float = 0.0,
    osd_time: str = "PM 11:42",
    osd_date: str = "OCT.14.1994",
) -> tuple[float, float, float, float]:
    """4:3 pillarboxed 1990s camcorder POV down fluorescent mustard-wallpaper corridor with VHS OSD."""
    s = c.scale
    gw = c.h * (4.0 / 3.0)
    gx = (c.w - gw) * 0.5
    c.rect(0, 0, c.w, c.h, fill="#050505")
    # Perspective hallway centered in 4:3 gate with handheld bob + tear shift
    bob_x = math.sin(t * 3.8) * 6.0 * s * (1.0 if zoom < 1.3 else 0.35)
    bob_y = abs(math.cos(t * 7.6)) * 8.0 * s * (1.0 if zoom < 1.3 else 0.25)
    vp_x = gx + gw * 0.5 + bob_x
    vp_y = c.h * 0.44 + bob_y
    # Deep darkness fog horizon in hallway end
    c.rect(gx, 0, gw, c.h, fill="#1E1A0E")
    wall_col = tuple(int(v * flicker_dim) for v in (213, 189, 102))  # #D5BD66 mustard
    trim_col = tuple(int(v * flicker_dim) for v in (77, 61, 38))     # #4D3D26 baseboard
    ceil_col = tuple(int(v * flicker_dim) for v in (217, 211, 184))  # #D9D3B8 ceiling
    carp_col = tuple(int(v * flicker_dim) for v in (140, 118, 60))   # #8C763C damp carpet
    # Left & right converging hallway walls
    far_half_w = gw * 0.08 * zoom
    far_half_h = c.h * 0.09 * zoom
    c.polygon([(gx, 0), (vp_x - far_half_w, vp_y - far_half_h), (vp_x - far_half_w, vp_y + far_half_h), (gx, c.h)], fill=wall_col, stroke=trim_col, width=2 * s)
    c.polygon([(gx + gw, 0), (vp_x + far_half_w, vp_y - far_half_h), (vp_x + far_half_w, vp_y + far_half_h), (gx + gw, c.h)], fill=wall_col, stroke=trim_col, width=2 * s)
    # Ceiling + recessed fluorescent troffers receding into depth
    c.polygon([(gx, 0), (gx + gw, 0), (vp_x + far_half_w, vp_y - far_half_h), (vp_x - far_half_w, vp_y - far_half_h)], fill=ceil_col)
    c.polygon([(gx, c.h), (gx + gw, c.h), (vp_x + far_half_w, vp_y + far_half_h), (vp_x - far_half_w, vp_y + far_half_h)], fill=carp_col)
    for d in range(1, 6):
        z = (d - (walk_u % 1.0) * 0.9) / 5.5
        z = max(0.06, min(0.95, z))
        pw = gw * 0.14 * (1.0 - z * 0.82) * zoom
        py = vp_y - c.h * 0.44 * (1.0 - z * 0.86)
        ph = 24 * s * (1.0 - z * 0.72)
        lum = int(245 * flicker_dim * (1.0 - 0.55 * z))
        c.rect(vp_x - pw * 0.5, py, pw, max(3.0, ph), fill=(lum, lum, max(0, lum - 10)))
    # Distant silhouette or red glowing EXIT sign
    if figure_u > 0.05:
        fh = 64 * s * zoom
        fw = 16 * s * zoom
        c.rect(vp_x - fw * 0.5, vp_y + far_half_h - fh, fw, fh, fill=(10, 10, 12, int(215 * figure_u)))
        c.circle(vp_x, vp_y + far_half_h - fh - 8 * s * zoom, fw * 0.38, fill=(10, 10, 12, int(215 * figure_u)))
    if exit_sign:
        for r_off, a in ((42, 22), (24, 34)):
            c.circle(vp_x, vp_y - far_half_h - 16 * s, r_off * s, fill=(255, 42, 26, a))
        c.rect(vp_x - 38 * s, vp_y - far_half_h - 28 * s, 76 * s, 24 * s, fill="#FF2A1A", stroke="#520B06", width=2 * s)
        c.text("EXIT", vp_x, vp_y - far_half_h - 16 * s, size=16, color="#FFF2F0", role="mono", bold=True, shadow=None, pass_check=True)
    # Apply VHS tear band + noise in gate
    if tear_u > 0.01:
        ty = c.h * ((t * 0.85) % 0.78 + 0.1)
        c.rect(gx, ty, gw, 26 * s * tear_u, fill=(215, 220, 225, 190))
        c.rect(gx, ty + 8 * s, gw, 6 * s, fill=(40, 25, 35, 220))
    # Pillar masks clean
    c.rect(0, 0, gx, c.h, fill="#050505")
    c.rect(gx + gw, 0, c.w - (gx + gw), c.h, fill="#050505")
    # Untouched VHS camcorder OSD
    if int(t * 2.0) % 2 == 0:
        c.circle(gx + 34 * s, 36 * s, 9 * s, fill="#FF2A1A")
    c.text("REC", gx + 78 * s, 36 * s, size=22, color="#FFFFFF", role="mono", bold=True, pass_check=True)
    c.rect(gx + gw - 74 * s, 26 * s, 44 * s, 22 * s, stroke="#FFFFFF", width=2.4 * s)
    c.rect(gx + gw - 70 * s, 30 * s, 26 * s, 14 * s, fill="#FFFFFF")
    c.text(osd_time, gx + gw - 98 * s, c.h * 0.72, size=20, color="#FFFFFF", role="mono", bold=True, pass_check=True)
    c.text(osd_date, gx + gw - 108 * s, c.h * 0.76, size=18, color="#DCDCDC", role="mono", bold=True, pass_check=True)
    return (gx, 0.0, gw, c.h)


def draw_scratch_emulsion_cut(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    t: float,
    color: Color = "#FFF4DC",
    width: float = 3.2,
    dye_color: Color | None = None,
    hot_point: bool = True,
) -> None:
    """Boiling direct-animation needle cut (15 draws/s) with optional dye wash and hot spark tip."""
    if len(pts) < 2:
        return
    s = c.scale
    t_step = math.floor(t * 15.0)
    if dye_color is not None:
        for pass_i in range(2):
            off = (pass_i - 0.5) * 4.5 * s
            dpts = [(x + off, y + off * 0.7) for x, y in pts]
            c.polyline(dpts, color=parse_color(dye_color, 0.55), width=max(3.0, width * 2.4 * s))
    for p in range(2):
        boil = []
        for idx, (x, y) in enumerate(pts):
            dx = (hash1(t_step * 97 + idx * 13 + p * 7) - 0.5) * 3.8 * s
            dy = (hash1(t_step * 53 + idx * 29 + p * 11) - 0.5) * 3.8 * s
            boil.append((x + dx, y + dy))
        c.polyline(boil, color=parse_color(color, 0.92 if p == 0 else 0.55), width=max(1.2, width * (1.0 - p * 0.35) * s))
    if hot_point:
        hx, hy = pts[-1]
        for rr, a in ((22, 22), (12, 48)):
            c.circle(hx, hy, rr * s, fill=(255, 244, 220, a))
        c.circle(hx, hy, 4.5 * s, fill="#FFFFFF")


def draw_double_exposure_window(
    c: Canvas,
    sky_fn: Callable[[Canvas], None],
    fill_fn: Callable[[Canvas], None],
    mask_fn: Callable[[ImageDraw.ImageDraw, int, int, float], None],
    rim_col: Color = (245, 230, 204),
    alpha_rim: float = 0.0,
) -> None:
    """Renders high-key sky outside + crisp animal silhouette window containing slow-parallax landscape photo."""
    # Draw outer first exposure directly onto main canvas
    sky_fn(c)
    c.sync_to_buf()
    outer = c.buf[:, :, :3].copy()
    # Draw second exposure landscape on temporary canvas
    fill_canvas = Canvas(c.w, c.h)
    fill_fn(fill_canvas)
    fill_canvas.sync_to_buf()
    inner = fill_canvas.buf[:, :, :3]
    # Rasterize silhouette mask at exact canvas resolution
    m_img = Image.new("L", (c.w, c.h), 0)
    md = ImageDraw.Draw(m_img)
    mask_fn(md, c.w, c.h, c.scale)
    mask = np.asarray(m_img, dtype=np.float32) / 255.0
    m3 = mask[:, :, None]
    comp = outer.astype(np.float32) * (1.0 - m3) + inner.astype(np.float32) * m3
    c.buf[:, :, :3] = np.clip(comp, 0, 255).astype(np.uint8)
    c.buf[:, :, 3] = 255
    c.sync_from_buf()


def draw_pcb_board_bg(c: Canvas) -> None:
    """FR-4 dark green laminate + mid solder-mask pour + stitching via array."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#05190F")
    c.rect(36 * s, 32 * s, c.w - 72 * s, c.h - 64 * s, fill="#11462C", stroke="#4AA977", width=3.0 * s, radius=14 * s)
    # Copper pour patches + stitching vias
    for gx in range(1, 10):
        for gy in range(1, 6):
            vx, vy = c.w * (gx / 10.0), c.h * (gy / 6.0)
            c.circle(vx, vy, 5.0 * s, fill="#05190F", stroke="#D9B25B", width=1.6 * s)


def draw_pcb_trace(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    mode: str = "dc",
    u: float = 0.0,
    light_col: Color = "#FFBE54",
    width: float = 6.0,
) -> None:
    """Draws bare clearance channel + copper rim trace + animated current light (ac/dc/water)."""
    s = c.scale
    c.polyline(pts, color="#05190F", width=(width + 8.0) * s)
    c.polyline(pts, color="#4AA977", width=width * s)
    if len(pts) < 2:
        return
    if mode == "ac":
        # Alternating rocking dashes along path
        sway = math.sin(u * math.tau * 2.2) * 0.14
        for a, b in zip(pts[:-1], pts[1:]):
            for k in range(5):
                f0 = clamp((k / 5.0) + sway)
                f1 = clamp(f0 + 0.09)
                if f1 > f0:
                    c.line(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0, a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1, color=light_col, width=max(2.0, width * 0.72 * s))
    elif mode == "water":
        # Silver-cyan stepped streamlines
        for a, b in zip(pts[:-1], pts[1:]):
            for k in range(4):
                f0 = ((k / 4.0) + u * 0.8) % 1.0
                f1 = min(1.0, f0 + 0.14)
                c.line(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0, a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1, color="#AAD6E2", width=max(2.0, width * 0.65 * s))
    else:
        # Smooth DC bright stream + hot core head
        c.polyline(pts, color=parse_color(light_col, 0.88), width=max(2.0, width * 0.78 * s))
        c.polyline(pts, color="#FFF7E0", width=max(1.2, width * 0.30 * s))


def draw_rk2_streamline_chart(
    c: Canvas,
    field_fn: Callable[[float, float, float], tuple[float, float]],
    t: float,
    coast_polys: Sequence[Sequence[tuple[float, float]]],
    steps: int = 20,
) -> None:
    """Engraved warm sea chart (#ECE0C4) with double-line coastlines and RK2-integrated magnitude-colored streamlines."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#ECE0C4")
    # Graticule lines
    for gx in range(1, 8):
        c.line(c.w * (gx / 8.0), 0, c.w * (gx / 8.0), c.h, color=(38, 44, 56, 38), width=1.0 * s)
    for gy in range(1, 5):
        c.line(0, c.h * (gy / 5.0), c.w, c.h * (gy / 5.0), color=(38, 44, 56, 38), width=1.0 * s)
    ramp = ("#262C38", "#3E525C", "#705C3A", "#9E6828", "#C46C26", "#C83A24")
    # RK2 streamlines on jittered world seed grid
    for ix in range(11):
        for iy in range(6):
            sx = (ix + 0.3 + 0.35 * hash1(ix * 17 + iy * 31)) / 11.5 * 2.0 - 1.0
            sy = (iy + 0.3 + 0.35 * hash1(ix * 29 + iy * 13)) / 6.5 * 1.15 - 0.58
            px, py = sx, sy
            pts = []
            max_mag = 0.0
            dt_step = 0.045
            for _ in range(steps):
                vx, vy = field_fn(px, py, t)
                mag = math.hypot(vx, vy)
                max_mag = max(max_mag, mag)
                if mag < 1e-4:
                    break
                mx = px + 0.5 * dt_step * vx / max(0.3, mag)
                my = py + 0.5 * dt_step * vy / max(0.3, mag)
                vx2, vy2 = field_fn(mx, my, t)
                m2 = max(0.3, math.hypot(vx2, vy2))
                px += dt_step * vx2 / m2
                py += dt_step * vy2 / m2
                pts.append(((px * 0.48 + 0.5) * c.w, (py * 0.72 + 0.46) * c.h))
            if len(pts) >= 3:
                band = min(len(ramp) - 1, int(max_mag * 2.6))
                c.polyline(pts, color=parse_color(ramp[band], 0.55), width=1.8 * s)
                # Animated comet stroke gliding along the streamline
                head_i = int((t * 14.0 + (ix * 3 + iy * 5)) % max(1, len(pts) - 3))
                c.polyline(pts[head_i:head_i + 4], color=ramp[band], width=3.2 * s)
    # Engraved land masses + double coastline strokes
    for poly in coast_polys:
        c.polygon(poly, fill="#D5C19B", stroke="#262C38", width=2.4 * s)
        c.polyline(poly, color="#5C4E37", width=1.2 * s, closed=True)


def draw_scope_graticule(c: Canvas, fine_alpha: float = 0.45) -> None:
    """Near-black P31 oscilloscope phosphor glass (#010402) + graticule divisions + center tick crosshairs."""
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#010402")
    for rad, a in ((460, 10), (340, 12), (220, 12)):
        c.circle(c.w * 0.5, c.h * 0.46, rad * s, fill=(11, 36, 18, a))
    step = 96.0 * s
    gx = step
    while gx < c.w:
        c.line(gx, 0, gx, c.h, color=(77, 255, 136, int(38 * fine_alpha)), width=1.0 * s)
        gx += step
    gy = step
    while gy < c.h:
        c.line(0, gy, c.w, gy, color=(77, 255, 136, int(38 * fine_alpha)), width=1.0 * s)
        gy += step
    cx, cy = c.w * 0.5, c.h * 0.46
    c.line(0, cy, c.w, cy, color=(141, 255, 176, 85), width=1.4 * s)
    c.line(cx, 0, cx, c.h, color=(141, 255, 176, 85), width=1.4 * s)


def draw_neon_tube(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    col: Color,
    lit: bool = True,
    width: float = 7.0,
    electrodes: bool = True,
    closed: bool = False,
) -> None:
    """Renders bent cylindrical glass neon tube with soft multi-ring bloom, gas bore, specular streak, and blacked electrodes."""
    if len(pts) < 2:
        return
    s = c.scale
    if not lit:
        c.polyline(pts, color="#3A4248", width=width * s, closed=closed)
        c.polyline(pts, color="#5C666E", width=max(1.2, width * 0.32 * s), closed=closed)
        return
    c.polyline(pts, color=parse_color(col, 0.14), width=width * 4.2 * s, closed=closed)
    c.polyline(pts, color=parse_color(col, 0.34), width=width * 2.2 * s, closed=closed)
    c.polyline(pts, color=col, width=width * s, closed=closed)
    c.polyline(pts, color="#F8FEFF", width=max(1.4, width * 0.34 * s), closed=closed)
    if electrodes and not closed:
        for ex, ey in (pts[0], pts[-1]):
            c.circle(ex, ey, width * 0.65 * s, fill="#111216", stroke="#444852", width=1.4 * s)
