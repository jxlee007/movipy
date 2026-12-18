"""Batch 9 specialized engines for Instruments & Data Maps styles (14 styles):
1.  satellite-briefing: Analyst desaturated monochrome plate -> true-colour window, amber #FFBE55 scale/measure reticle
2.  briefing-board: Filmed physical whiteboard wall, erased marker ghosts, window sheen, taped cut-out photos, red magnet
3.  lidar-survey: #05080A airborne LiDAR scan, #D4FFF0 scan sheet condensing cloud into #BDB5A6 terrain mesh + #FFB347 contour
4.  microscope: Graphite lab bench, circular backlit H&E/fluorescence slide, 10x->40x frosted lens HUD, focal-plane sharp sweep
5.  archive-lighttable: Backlit #F7F9FB glass light table, broken glass-negative corner, #FF5A1F 2.5x loupe develop front
6.  security-xray: Dual-energy baggage X-ray (#080F1A belt, organic #FF851A / mixed #73EB33 / metal #2E7AFF / opaque black) + CT
7.  dark-documentary: Near-black radar sweep documentary (#B3DBFF echo contours/range rings, scan-front bloom, #F2C48D target)
8.  thermal-camera: LWIR radiometric iron palette (#000008..#FFFADB), 64x36 coarse sensor blocks, #2BD14A isotherm, scale bar
9.  dataviz: Cream graph paper, RdBu pencil marks, red-blue wooden pencil tip + shadow, Caveat-style handwritten annotations
10. white-model: Matte white architectural massing blocks on dark plinth in gallery, directional projector throw colour layers
11. data-physical: Warm greige #C4BEB4 studio sweep, walnut base, stacked brushed aluminium + teal acrylic + brass ruler pieces
12. transit-map: Warm paper #F2EEE5 octilinear 0/45/90 metro sheet on dark table, glowing pen tips, capsules, enamel odometer
13. map-explainer: Extruded relief terrain + bathymetry sea (#0E2230->#1F5A5C), glowing amber #FFA63D flows, cut cross-section
14. pip-simulation: Warm paper lab board #ECE6DA, flocked mochi Pips in team ramp (#4A6FE3..#F6BE45), mint #4FBF8F food, chart bars
"""
from __future__ import annotations

import math
from typing import Sequence


from movipy.canvas import Canvas, Color, parse_color
from movipy.math import clamp, hash1, lerp


def _hash2(ix: int, iy: int) -> float:
    return hash1(ix * 73856093 ^ iy * 19349663)


# ---------------------------------------------------------------------------
# 1. SATELLITE BRIEFING
# ---------------------------------------------------------------------------

def draw_satellite_plate(
    c: Canvas,
    pan_x: float,
    pan_y: float,
    zoom: float,
    color_u: float = 0.0,
    window_rect: tuple[float, float, float, float] | None = None,
) -> None:
    """Desaturated analyst earth/coastal orthophoto mosaic with optional true-colour reveal window."""
    s = c.scale
    c.clear("#070B0E")
    # Procedural coastal delta & port basin grid strips in world coords
    cols_mono = ("#2B3034", "#3E4549", "#555D61", "#6D7478", "#82888A")
    cols_true = ("#173446", "#234E52", "#7E7858", "#9D9171", "#B9AA89")
    step = 80.0 * s * zoom
    nx = int(c.w / max(24.0, step)) + 3
    ny = int(c.h / max(24.0, step)) + 3
    ox = (pan_x * s * zoom) % step
    oy = (pan_y * s * zoom) % step
    for iy in range(-1, ny):
        for ix in range(-1, nx):
            wx = int(math.floor((ix * step - pan_x * s * zoom) / max(1.0, step)))
            wy = int(math.floor((iy * step - pan_y * s * zoom) / max(1.0, step)))
            h = _hash2(wx, wy)
            coast = (wx * 0.25 + wy * 0.15 + math.sin(wx * 0.4) * 1.4)
            band = 0 if coast < -0.5 else (1 if coast < 0.8 else (2 if h < 0.4 else (3 if h < 0.78 else 4)))
            x0, y0 = ix * step - ox, iy * step - oy
            col = cols_true[band] if color_u > 0.5 else cols_mono[band]
            c.rect(x0, y0, step + 1.5, step + 1.5, fill=col)
            if band >= 2 and h > 0.62:
                # Orthorectified pier/block rooftop footprint
                c.rect(x0 + step * 0.22, y0 + step * 0.26, step * 0.46, step * 0.34, fill="#9BA1A4" if color_u <= 0.5 else "#D6D1C2", stroke="#181E22", width=1.0 * s)
    if window_rect is not None and color_u <= 0.5:
        wx, wy, ww, wh = window_rect
        c.rect(wx, wy, ww, wh, fill="#24535B", stroke="#FFBE55", width=2.4 * s)
        c.rect(wx + ww * 0.36, wy + wh * 0.12, ww * 0.56, wh * 0.76, fill="#A59876")
        c.rect(wx + ww * 0.44, wy + wh * 0.26, ww * 0.30, wh * 0.22, fill="#D8D2C0", stroke="#181E22", width=1.2 * s)
        c.text("TRUE-COLOUR SPECTRAL BAND 4-3-2", wx + ww * 0.5, wy - 14 * s, size=14, color="#FFBE55", role="mono", bold=True, shadow=None, pass_check=True)
    # Subtle faint lat/lon graticule
    for gx in range(1, 5):
        xx = c.w * gx / 5.0
        c.line(xx, 0, xx, c.h, color=(200, 210, 216, 22), width=1.0 * s)
    for gy in range(1, 4):
        yy = c.h * gy / 4.0
        c.line(0, yy, c.w, yy, color=(200, 210, 216, 22), width=1.0 * s)


def draw_sat_chrome(c: Canvas, coords: str, scale_km: str, stamp: str) -> None:
    """Thin analyst telemetry corners + metric scale bar."""
    s = c.scale
    c.rect(36 * s, 26 * s, 380 * s, 34 * s, fill=(7, 11, 14, 210), stroke="#455056", width=1.2 * s)
    c.text(coords, 226 * s, 43 * s, size=15, color="#D8DFE2", role="mono", bold=True, shadow=None, pass_check=True)
    c.rect(c.w - 310 * s, 26 * s, 274 * s, 34 * s, fill=(7, 11, 14, 210), stroke="#455056", width=1.2 * s)
    c.text(stamp, c.w - 173 * s, 43 * s, size=15, color="#FFBE55", role="mono", bold=True, shadow=None, pass_check=True)
    # Scale bar top-right below stamp
    bx, by = c.w - 230 * s, 82 * s
    c.line(bx, by, bx + 160 * s, by, color="#ECEFF0", width=2.4 * s)
    c.line(bx, by - 7 * s, bx, by + 7 * s, color="#ECEFF0", width=2.4 * s)
    c.line(bx + 160 * s, by - 7 * s, bx + 160 * s, by + 7 * s, color="#ECEFF0", width=2.4 * s)
    c.text(scale_km, bx + 80 * s, by + 18 * s, size=14, color="#ECEFF0", role="mono", bold=True, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 2. ENGINEERING BRIEFING BOARD
# ---------------------------------------------------------------------------

def draw_briefing_wall(c: Canvas, frame_pad: float = 42.0) -> None:
    """Physical lacquered whiteboard wall with brushed aluminium frame, soft window sheen & erased marker ghosts."""
    s = c.scale
    c.clear("#D3CFC7")
    p = frame_pad * s
    # Aluminium bezel
    c.rect(p - 12 * s, p - 12 * s, c.w - 2 * (p - 12 * s), c.h - 2 * (p - 12 * s), fill="#9EA3A8", stroke="#5B6066", width=2.0 * s, radius=8 * s)
    c.rect(p, p, c.w - 2 * p, c.h - 2 * p, fill="#F3F1EC")
    # Diagonal window daylight reflection band
    c.polygon([(c.w * 0.62, p), (c.w * 0.84, p), (c.w * 0.68, c.h - p), (c.w * 0.46, c.h - p)], fill=(255, 255, 252, 42))
    # Faint wiped dry-erase ghosts
    c.line(p + 120 * s, c.h * 0.28, p + 420 * s, c.h * 0.28, color=(40, 62, 110, 20), width=4.0 * s)
    c.circle(c.w * 0.26, c.h * 0.44, 62 * s, stroke=(30, 32, 36, 18), width=3.0 * s)
    # Marker tray at bottom lip
    c.rect(c.w * 0.36, c.h - p - 6 * s, c.w * 0.28, 12 * s, fill="#B0B5BA", stroke="#686E74", width=1.2 * s)


def draw_pinned_photo_card(
    c: Canvas,
    cx: float,
    cy: float,
    w: float,
    h: float,
    title: str,
    pin_col: Color = "#D62828",
    draw_inner_fn=None,
) -> None:
    """Cut-out printed photo card taped/magnet-pinned to physical whiteboard with contact shadow."""
    s = c.scale
    ws, hs = w * s, h * s
    x0, y0 = cx - ws * 0.5, cy - hs * 0.5
    c.rect(x0 + 8 * s, y0 + 10 * s, ws, hs, fill=(20, 22, 24, 52), radius=3 * s)
    c.rect(x0, y0, ws, hs, fill="#FAF8F4", stroke="#C6C0B4", width=1.4 * s, radius=3 * s)
    if draw_inner_fn is not None:
        draw_inner_fn(c, x0 + 12 * s, y0 + 12 * s, ws - 24 * s, hs - 54 * s)
    c.text(title, cx, y0 + hs - 22 * s, size=15, color="#1F2226", role="mono", bold=True, shadow=None, pass_check=True)
    # Round magnet/pin at top center
    c.circle(cx + 2 * s, y0 + 4 * s, 10 * s, fill=(0, 0, 0, 70))
    c.circle(cx, y0 + 2 * s, 9.5 * s, fill=pin_col, stroke="#1A1A1A", width=1.4 * s)


# ---------------------------------------------------------------------------
# 3. LIDAR SURVEY
# ---------------------------------------------------------------------------

def draw_lidar_cloud(
    c: Canvas,
    scan_x: float,
    yaw: float,
    pitch: float,
    pulse_r: float = 0.0,
    contour_u: float = 0.0,
    seed: int = 19,
) -> None:
    """Near-black #05080A LiDAR survey: raw airborne return points condensing behind #D4FFF0 scan plane into warm #BDB5A6 relief ridges."""
    s = c.scale
    c.clear("#05080A")
    cols, rows = 44, 24
    cy, sx_base = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    pts_grid: list[list[tuple[float, float, float]]] = []
    for r in range(rows):
        row_pts: list[tuple[float, float, float]] = []
        gz = (r - rows * 0.5) * 26.0
        for col in range(cols):
            gx = (col - cols * 0.5) * 26.0
            # Ridge + caldera/aqueduct relief height
            dist_c = math.hypot(gx * 0.011, gz * 0.013)
            elev = 115.0 * math.exp(-dist_c * dist_c * 1.1) - 42.0 * math.exp(-((dist_c - 0.55) * 4.0) ** 2)
            elev += 28.0 * math.sin(gx * 0.014 + 0.5) * math.cos(gz * 0.018)
            rx = gx * cy - gz * sx_base
            rz = gx * sx_base + gz * cy
            sy = (rz * sp - elev * cp) * s + c.h * 0.53
            px = rx * s + c.w * 0.52
            row_pts.append((px, sy, elev))
        pts_grid.append(row_pts)
    # Behind scan plane: thin warm-grey #BDB5A6 wireframe mesh; ahead: raw point cloud dots
    for r in range(rows - 1):
        for col in range(cols - 1):
            p0 = pts_grid[r][col]
            p1 = pts_grid[r][col + 1]
            p2 = pts_grid[r + 1][col]
            if p0[0] < scan_x:
                c.line(p0[0], p0[1], p1[0], p1[1], color=(189, 181, 166, 95), width=1.1 * s)
                c.line(p0[0], p0[1], p2[0], p2[1], color=(189, 181, 166, 85), width=1.1 * s)
            # Point cloud returns colored by elevation (cool #6AA8B8 low -> mint #D4FFF0 mid -> warm #FFB347 crest)
            if _hash2(col + seed, r) > 0.14:
                h_n = clamp((p0[2] + 45.0) / 170.0, 0.0, 1.0)
                if contour_u > 0.25 and abs((p0[2] % 28.0) - 14.0) < 3.5:
                    dot_col = "#FFB347"
                    rad = 2.6 * s
                elif abs(p0[0] - scan_x) < 34 * s:
                    dot_col = "#D4FFF0"
                    rad = 2.8 * s
                elif h_n > 0.65:
                    dot_col = "#E8D4B0"
                    rad = 2.1 * s
                else:
                    dot_col = "#79C5D4"
                    rad = 1.9 * s
                c.circle(p0[0], p0[1], rad, fill=dot_col)
    # Bright #D4FFF0 vertical laser cutting sheet
    if 0.0 <= scan_x <= c.w:
        c.rect(scan_x - 2 * s, 72 * s, 4 * s, c.h - 210 * s, fill=(212, 255, 240, 210))
        c.rect(scan_x - 14 * s, 72 * s, 28 * s, c.h - 210 * s, fill=(212, 255, 240, 32))
    # Expanding #FFB347 range ring around surveyed crest
    if pulse_r > 4.0:
        c.ellipse(c.w * 0.52, c.h * 0.44, pulse_r * s, pulse_r * 0.46 * s, stroke="#FFB347", width=2.4 * s)


# ---------------------------------------------------------------------------
# 4. UNDER THE MICROSCOPE
# ---------------------------------------------------------------------------

def draw_microscope_stage(
    c: Canvas,
    cx: float,
    cy: float,
    r: float,
    cells: Sequence[tuple[float, float, float, Color]],
    focus_y: float = 0.0,
    magnification: str = "40x",
    scan_u: float = 0.0,
) -> None:
    """Graphite #16181C stage surrounding circular illuminated wet-mount specimen with translucent optics rim & focal-plane band."""
    s = c.scale
    rs = r * s
    c.clear("#14161A")
    # Faint bench stage ticks
    c.rect(60 * s, 46 * s, c.w - 120 * s, c.h - 92 * s, stroke="#242830", width=1.4 * s, radius=16 * s)
    # Illuminated transmitted circle
    c.circle(cx, cy, rs + 18 * s, fill="#0D0F12", stroke="#383E4A", width=3.5 * s)
    c.circle(cx, cy, rs, fill="#FAF6F0")
    for ox, oy, cr, col in cells:
        px, py = cx + ox * rs, cy + oy * rs
        if math.hypot(px - cx, py - cy) < rs * 0.88:
            sharp = clamp(1.0 - abs(oy - focus_y) * 1.4, 0.22, 1.0)
            c.circle(px, py, cr * rs, fill=parse_color(col, 0.52 * sharp), stroke=parse_color("#6C2B5E", 0.78 * sharp), width=max(1.2, 2.2 * s * sharp))
            c.circle(px + cr * 0.18 * rs, py - cr * 0.15 * rs, cr * 0.34 * rs, fill=parse_color("#4B1A4A", 0.72 * sharp))
    # Active count scan ring inside dish
    if scan_u > 0.01:
        ang = -90.0 + 360.0 * clamp(scan_u, 0.0, 1.0)
        c.arc(cx, cy, rs * 0.62, -90.0, ang, color="#26C281", width=4.0 * s)
    # Outer dark optical vignette ring + reticle ticks
    c.circle(cx, cy, rs, stroke="#14161A", width=14.0 * s)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        c.line(cx + math.cos(rad) * (rs - 14 * s), cy + math.sin(rad) * (rs - 14 * s), cx + math.cos(rad) * (rs - 2 * s), cy + math.sin(rad) * (rs - 2 * s), color="#3A404B", width=1.6 * s)
    # Turret objective HUD pill top-left
    c.rect(48 * s, 32 * s, 210 * s, 44 * s, fill="#1E222A", stroke="#4C5564", width=1.6 * s, radius=8 * s)
    c.text(f"OBJ · {magnification} APO", 153 * s, 54 * s, size=16, color="#E2ECE9", role="mono", bold=True, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 5. ARCHIVE LIGHT TABLE
# ---------------------------------------------------------------------------

def draw_lighttable_surface(c: Canvas, power_u: float = 1.0) -> None:
    """Cool backlit glass table #F7F9FB inside brushed aluminium frame on dark bench."""
    s = c.scale
    c.clear("#1A1C1F")
    p = 28 * s
    glow = clamp(power_u, 0.05, 1.0)
    bg_rgb = (int(24 + 223 * glow), int(26 + 223 * glow), int(29 + 222 * glow))
    c.rect(p - 10 * s, p - 10 * s, c.w - 2 * (p - 10 * s), c.h - 2 * (p - 10 * s), fill="#8D939A", radius=8 * s)
    c.rect(p, p, c.w - 2 * p, c.h - 2 * p, fill=bg_rgb, stroke="#C6CDD4", width=1.5 * s, radius=4 * s)


def draw_loupe_lens(c: Canvas, lx: float, ly: float, lr: float, draw_positive_fn=None) -> None:
    """Circular optical loupe with clear acrylic skirt glow, black bevel rim, and interior positive develop space."""
    s = c.scale
    rs = lr * s
    c.circle(lx + 10 * s, ly + 12 * s, rs + 16 * s, fill=(0, 0, 0, 48))
    c.circle(lx, ly, rs + 14 * s, fill=(242, 248, 255, 180), stroke="#D0DBE6", width=2.0 * s)
    c.circle(lx, ly, rs, fill="#FAF7F0", stroke="#15171A", width=12.0 * s)
    if draw_positive_fn is not None:
        draw_positive_fn(lx, ly, rs - 8 * s)
    c.circle(lx, ly, rs, stroke="#15171A", width=11.0 * s)
    c.arc(lx, ly, rs - 4 * s, -145, -35, color="#FFFFFF", width=2.2 * s)


# ---------------------------------------------------------------------------
# 6. SECURITY X-RAY
# ---------------------------------------------------------------------------

def draw_xray_console(
    c: Canvas,
    bag_no: str,
    clock_str: str,
    status: str,
    status_col: Color = "#60E88C",
) -> tuple[float, float, float, float]:
    """Dual-energy checkpoint scanner chrome (#080F1A belt, material legend, clock & bag counter) returning (bx, by, bw, bh)."""
    s = c.scale
    c.clear("#050911")
    # Top status header
    c.rect(28 * s, 20 * s, c.w - 56 * s, 56 * s, fill="#0D1626", stroke="#23334E", width=1.6 * s)
    c.text(f"LANE 03 · {bag_no}", 175 * s, 48 * s, size=18, color="#DCE7F5", role="mono", bold=True, shadow=None, pass_check=True)
    c.rect(c.w * 0.43, 28 * s, 230 * s, 40 * s, fill=parse_color(status_col, 0.16), stroke=status_col, width=1.8 * s, radius=4 * s)
    c.text(status, c.w * 0.43 + 115 * s, 48 * s, size=17, color=status_col, role="mono", bold=True, shadow=None, pass_check=True)
    c.text(clock_str, c.w - 135 * s, 48 * s, size=22, color="#FFFFFF", role="mono", bold=True, shadow=None, pass_check=True)
    # Material color-code legend bar along right rail
    rx = c.w - 230 * s
    ry = 98 * s
    c.rect(rx, ry, 202 * s, 250 * s, fill="#0A1220", stroke="#23334E", width=1.4 * s)
    c.text("Z-EFF CLASS", rx + 101 * s, ry + 26 * s, size=14, color="#90A4BE", role="mono", bold=True, shadow=None, pass_check=True)
    classes = (("ORGANIC <10", "#FF851A"), ("MIXED 10-18", "#73EB33"), ("METAL >18", "#2E7AFF"), ("OPAQUE", "#12161E"))
    for idx, (lbl, col) in enumerate(classes):
        yy = ry + 62 * s + idx * 46 * s
        c.rect(rx + 16 * s, yy - 12 * s, 28 * s, 24 * s, fill=col, stroke="#4A5C75", width=1.2 * s)
        c.text(lbl, rx + 124 * s, yy, size=13, color="#DCE7F5", role="mono", bold=True, shadow=None, pass_check=True)
    # Belt viewport
    bx, by, bw, bh = 28 * s, 96 * s, c.w - 278 * s, c.h - 272 * s
    c.rect(bx, by, bw, bh, fill="#080F1A", stroke="#273B59", width=2.0 * s)
    return (bx, by, bw, bh)


# ---------------------------------------------------------------------------
# 7. RADAR SWEEP DOCUMENTARY
# ---------------------------------------------------------------------------

def draw_radar_terrain(
    c: Canvas,
    scan_x: float,
    echo_decay: float = 1.0,
    target_pt: tuple[float, float] | None = None,
    ping_r: float = 0.0,
) -> None:
    """Near-black terrain/structure echoes (#B3DBFF) lit only behind sweeping bright front + single warm #F2C48D target."""
    s = c.scale
    c.clear("#040608")
    # Survey grid + horizon echo ridges
    for row in range(6):
        y_base = c.h * (0.44 + row * 0.072)
        pts: list[tuple[float, float]] = []
        for col in range(34):
            xx = (col / 33.0) * c.w
            if xx <= scan_x:
                h_r = math.sin(col * 0.42 + row * 0.8) * 18.0 + math.cos(col * 0.9 - row) * 10.0
                pts.append((xx, y_base - h_r * s))
        if len(pts) >= 2:
            c.polyline(pts, color=parse_color("#B3DBFF", clamp(0.24 + 0.35 * echo_decay, 0.1, 0.7)), width=1.6 * s)
    # Bright white-blue 1px scan front line
    if 0.0 <= scan_x <= c.w:
        c.rect(scan_x - 16 * s, 0, 18 * s, c.h, fill=(179, 219, 255, 28))
        c.line(scan_x, 0, scan_x, c.h, color="#FFFFFF", width=2.2 * s)
    if target_pt is not None:
        tx, ty = target_pt
        c.circle(tx, ty, 8 * s, fill="#F2C48D", stroke="#FFFFFF", width=1.6 * s)
        for ring in (38, 84, 140):
            c.circle(tx, ty, ring * s, stroke=(179, 219, 255, 70), width=1.2 * s)
        if ping_r > 4.0:
            c.circle(tx, ty, ping_r * s, stroke="#F2C48D", width=2.5 * s)


# ---------------------------------------------------------------------------
# 8. THERMAL CAMERA
# ---------------------------------------------------------------------------

_IRON_LUT = (
    (0, 0, 8),
    (18, 5, 84),
    (77, 8, 148),
    (153, 18, 148),
    (219, 51, 82),
    (250, 120, 18),
    (255, 191, 33),
    (255, 250, 219),
)


def iron_color(u: float) -> tuple[int, int, int]:
    """Interpolate FLIR-style iron radiometric palette (never neon rainbow)."""
    x = clamp(u, 0.0, 1.0) * (len(_IRON_LUT) - 1)
    i0 = min(len(_IRON_LUT) - 2, int(x))
    f = x - i0
    c0, c1 = _IRON_LUT[i0], _IRON_LUT[i0 + 1]
    return (int(lerp(c0[0], c1[0], f)), int(lerp(c0[1], c1[1], f)), int(lerp(c0[2], c1[2], f)))


def draw_thermal_sensor_field(
    c: Canvas,
    split_x: float,
    hotspots: Sequence[tuple[float, float, float, float]],
    isotherm_thr: float = 0.85,
    span_lo: float = 12.0,
    span_hi: float = 64.0,
    frame_idx: int = 0,
) -> None:
    """Coarse LWIR 64x36 thermal grid right of split_x vs natural night visible left of split_x + right-edge scale bar."""
    s = c.scale
    cols, rows = 64, 36
    cw, ch = c.w / cols, c.h / rows
    for ry in range(rows):
        for rx in range(cols):
            px, py = (rx + 0.5) * cw, (ry + 0.5) * ch
            nx, ny = px / c.w, py / c.h
            if px < split_x:
                # Cool visible baseline facade/roof
                v = 26 + int(14 * math.sin(nx * 9.0) * math.cos(ny * 7.0))
                col = (v, v + 4, v + 10)
                c.rect(rx * cw, ry * ch, cw + 1.0, ch + 1.0, fill=col)
            else:
                # Radiometric thermal sum of hotspots + subtle sensor FPN + temporal noise
                temp = 0.16 + 0.10 * (1.0 - ny) + 0.03 * hash1(rx * 13 + frame_idx * 7)
                for hx, hy, rad, strength in hotspots:
                    d2 = ((nx - hx) / rad) ** 2 + ((ny - hy) / (rad * 1.4)) ** 2
                    temp += strength * math.exp(-d2 * 1.6)
                u = clamp(temp, 0.0, 1.0)
                col = "#2BD14A" if u >= isotherm_thr else iron_color(u)
                c.rect(rx * cw, ry * ch, cw + 1.0, ch + 1.0, fill=col)
    # Visible/thermal scan edge
    if 0.0 < split_x < c.w:
        c.line(split_x, 0, split_x, c.h, color="#FFFFFF", width=2.4 * s)
    # Right-edge radiometric scale bar
    bx, by, bw, bh = c.w - 76 * s, 96 * s, 26 * s, c.h - 240 * s
    c.rect(bx - 6 * s, by - 32 * s, bw + 66 * s, bh + 64 * s, fill=(10, 10, 14, 185), radius=6 * s)
    steps = 28
    for k in range(steps):
        u = 1.0 - k / (steps - 1)
        yy = by + k * (bh / steps)
        c.rect(bx, yy, bw, bh / steps + 1.0, fill=iron_color(u))
    c.text(f"{span_hi:.0f}°C", bx + bw * 0.5, by - 16 * s, size=14, color="#FFFADB", role="mono", bold=True, shadow=None, pass_check=True)
    c.text(f"{span_lo:.0f}°C", bx + bw * 0.5, by + bh + 18 * s, size=14, color="#A8B0C4", role="mono", bold=True, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 9. DATA STORYTELLING (DATAVIZ)
# ---------------------------------------------------------------------------

def draw_cream_chart_paper(c: Canvas) -> None:
    """Warm cream #F7F2E7 editorial paper with subtle graphite dot grid and fixed margins."""
    s = c.scale
    c.clear("#F7F2E7")
    step = 48.0 * s
    y = 64.0 * s
    while y < c.h - 140 * s:
        x = 64.0 * s
        while x < c.w - 64.0 * s:
            c.circle(x, y, 1.3 * s, fill="#D5CCB8")
            x += step
        y += step


def draw_red_blue_pencil(c: Canvas, tip_x: float, tip_y: float, use_red: bool = False, lift: float = 0.0) -> None:
    """Hexagonal wooden red-blue checking pencil entering from bottom-right with cast shadow."""
    s = c.scale
    dx = 105.0 * s
    dy = 112.0 * s
    sh_off = (7.0 + lift * 20.0) * s
    # Soft offset cast shadow
    c.line(tip_x + sh_off, tip_y + sh_off, tip_x + dx + sh_off, tip_y + dy + sh_off, color=(32, 28, 22, 48), width=20 * s)
    # Sharpened wood cone
    c.polygon([(tip_x, tip_y), (tip_x + 30 * s, tip_y + 22 * s), (tip_x + 18 * s, tip_y + 34 * s)], fill="#DFC092", stroke="#2C2722", width=1.6 * s)
    lead_col = "#D62828" if use_red else "#1D4E89"
    c.polygon([(tip_x, tip_y), (tip_x + 10 * s, tip_y + 7 * s), (tip_x + 6 * s, tip_y + 11 * s)], fill=lead_col)
    # Hex body split blue/red
    c.line(tip_x + 24 * s, tip_y + 28 * s, tip_x + dx, tip_y + dy, color=lead_col, width=20 * s)
    c.line(tip_x + 26 * s, tip_y + 26 * s, tip_x + dx + 2 * s, tip_y + dy - 2 * s, color="#EFECE6" if use_red else "#5B88B8", width=3.5 * s)


# ---------------------------------------------------------------------------
# 10. PROJECTION-MAPPED MODEL (WHITE MODEL)
# ---------------------------------------------------------------------------

def draw_projection_model(
    c: Canvas,
    blocks: Sequence[tuple[float, float, float, float, float, bool]],
    proj_col: Color,
    proj_u: float = 1.0,
    house_light: float = 0.12,
    sun_angle: float = 0.55,
) -> None:
    """Matte white #F3F3F1 city massing blocks on dark plinth receiving soft-throw projected colour only on lit faces."""
    s = c.scale
    c.clear("#07080B")
    # Dark satin plinth + recessed water channel
    c.polygon([(c.w * 0.10, c.h * 0.64), (c.w * 0.52, c.h * 0.36), (c.w * 0.90, c.h * 0.64), (c.w * 0.48, c.h * 0.86)], fill="#16181E", stroke="#2C3038", width=2.0 * s)
    c.polygon([(c.w * 0.24, c.h * 0.71), (c.w * 0.64, c.h * 0.44), (c.w * 0.72, c.h * 0.48), (c.w * 0.32, c.h * 0.75)], fill="#0C1720")
    pr, pg, pb, _ = parse_color(proj_col)
    base_v = int(lerp(65, 243, clamp(house_light, 0.0, 1.0)))
    # Draw blocks sorted back-to-front
    for bx, by, bw, bh, elev, highlighted in sorted(blocks, key=lambda b: b[1]):
        sx, sy = c.w * bx, c.h * by
        ww, hh = bw * s, bh * s
        eh = elev * s
        # Cast shadow along low sun_angle
        sh_x = sx + eh * math.cos(sun_angle) * 0.7
        sh_y = sy + eh * math.sin(sun_angle) * 0.28
        c.polygon([(sx, sy), (sx + ww, sy - ww * 0.28), (sh_x + ww, sh_y - ww * 0.28), (sh_x, sh_y)], fill=(6, 7, 10, 150))
        lit = clamp(proj_u, 0.0, 1.0) if highlighted else 0.0
        roof = (int(lerp(base_v, min(255, base_v * 0.4 + pr * 0.85), lit)), int(lerp(base_v, min(255, base_v * 0.4 + pg * 0.85), lit)), int(lerp(base_v, min(255, base_v * 0.4 + pb * 0.85), lit)))
        left_f = (int(roof[0] * 0.82), int(roof[1] * 0.82), int(roof[2] * 0.82))
        right_f = (int(roof[0] * 0.62), int(roof[1] * 0.62), int(roof[2] * 0.62))
        # Left face
        c.polygon([(sx - ww * 0.5, sy - eh), (sx, sy + hh * 0.4 - eh), (sx, sy + hh * 0.4), (sx - ww * 0.5, sy)], fill=left_f, stroke="#1A1C22", width=1.0 * s)
        # Right face
        c.polygon([(sx, sy + hh * 0.4 - eh), (sx + ww * 0.5, sy - eh), (sx + ww * 0.5, sy), (sx, sy + hh * 0.4)], fill=right_f, stroke="#1A1C22", width=1.0 * s)
        # Roof face
        c.polygon([(sx, sy - hh * 0.4 - eh), (sx + ww * 0.5, sy - eh), (sx, sy + hh * 0.4 - eh), (sx - ww * 0.5, sy - eh)], fill=roof, stroke="#22252C", width=1.0 * s)


# ---------------------------------------------------------------------------
# 11. DATA PHYSICALIZATION
# ---------------------------------------------------------------------------

def draw_physical_studio_base(c: Canvas) -> None:
    """Warm greige #C4BEB4 studio sweep + walnut wood base slab with inlaid calibration lines."""
    s = c.scale
    c.gradient_v("#CFC9BF", "#B6AFA4")
    # Walnut wood base
    c.polygon([(c.w * 0.12, c.h * 0.72), (c.w * 0.22, c.h * 0.54), (c.w * 0.78, c.h * 0.54), (c.w * 0.88, c.h * 0.72)], fill="#4B3426", stroke="#2C1E15", width=2.0 * s)
    c.rect(c.w * 0.12, c.h * 0.72, c.w * 0.76, 22 * s, fill="#38251A", stroke="#2C1E15", width=1.4 * s)
    # Inlaid brass calibration ticks on walnut surface
    for k in range(5):
        xx = c.w * (0.24 + k * 0.13)
        c.line(xx, c.h * 0.67, xx + 30 * s, c.h * 0.58, color=(210, 176, 122, 110), width=1.6 * s)


def draw_physical_stack(
    c: Canvas,
    cx: float,
    base_y: float,
    count: int,
    mat_top: Color,
    mat_side: Color,
    width_px: float = 84.0,
    ruler_col: Color = "#D2B07A",
) -> float:
    """Stack countable wafers bottom-to-top with brass ruler every 10th wafer and studio drop shadow."""
    s = c.scale
    w = width_px * s
    h_wafer = 7.5 * s
    # Long soft warm shadow to right
    c.polygon([(cx, base_y), (cx + w * 0.5, base_y), (cx + w * 0.5 + count * 4.0 * s, base_y + 12 * s), (cx - w * 0.2, base_y + 12 * s)], fill=(28, 22, 18, 52))
    top_y = base_y
    for i in range(max(0, count)):
        yy = base_y - i * (h_wafer + 1.5 * s)
        jit = (hash1(i * 19) - 0.5) * 3.0 * s
        is_tenth = ((i + 1) % 10 == 0)
        sc = ruler_col if is_tenth else mat_side
        tc = "#E9CF9E" if is_tenth else mat_top
        c.rect(cx - w * 0.5 + jit, yy - h_wafer, w, h_wafer, fill=sc, stroke="#242220", width=0.9 * s, radius=1.5 * s)
        c.line(cx - w * 0.45 + jit, yy - h_wafer + 1.5 * s, cx + w * 0.45 + jit, yy - h_wafer + 1.5 * s, color=tc, width=2.0 * s)
        top_y = yy - h_wafer
    return top_y


# ---------------------------------------------------------------------------
# 12. TRANSIT MAP
# ---------------------------------------------------------------------------

def draw_transit_sheet(c: Canvas, tilt: float = 0.2) -> None:
    """Warm #F2EEE5 octilinear metro map paper lying on near-black #1B1918 table + north-west raking sheen."""
    s = c.scale
    c.clear("#1B1918")
    inset_x = (34 + tilt * 36) * s
    inset_y = (26 + tilt * 14) * s
    c.rect(inset_x + 10 * s, inset_y + 12 * s, c.w - 2 * inset_x, c.h - 2 * inset_y, fill=(10, 9, 8, 120), radius=4 * s)
    c.rect(inset_x, inset_y, c.w - 2 * inset_x, c.h - 2 * inset_y, fill="#F2EEE5", stroke="#D6CEC0", width=1.8 * s)
    # Octilinear pale river band (#BCD6EA with #8FB5D6 edges)
    river = [(inset_x + 20 * s, c.h * 0.62), (c.w * 0.36, c.h * 0.62), (c.w * 0.52, c.h * 0.44), (c.w - inset_x - 20 * s, c.h * 0.44)]
    c.polyline(river, color="#8FB5D6", width=42 * s)
    c.polyline(river, color="#BCD6EA", width=34 * s)


def draw_transit_line_with_tip(
    c: Canvas,
    pts: Sequence[tuple[float, float]],
    u: float,
    col: Color,
    dashed: bool = False,
) -> tuple[float, float]:
    """Draw octilinear line up to fraction u and render glowing pen tip halo at active front."""
    s = c.scale
    if len(pts) < 2 or u <= 0.0:
        return pts[0]
    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = max(1e-5, sum(segs))
    target = clamp(u, 0.0, 1.0) * total
    drawn: list[tuple[float, float]] = [pts[0]]
    acc = 0.0
    tip = pts[0]
    for i, slen in enumerate(segs):
        if acc + slen <= target:
            drawn.append(pts[i + 1])
            tip = pts[i + 1]
            acc += slen
        else:
            f = clamp((target - acc) / max(1e-5, slen), 0.0, 1.0)
            tip = (lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f))
            drawn.append(tip)
            break
    if dashed:
        for i in range(len(drawn) - 1):
            p0, p1 = drawn[i], drawn[i + 1]
            d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            n_dash = max(1, int(d / (18 * s)))
            for k in range(0, n_dash, 2):
                a, b = k / n_dash, min(1.0, (k + 0.65) / n_dash)
                c.line(lerp(p0[0], p1[0], a), lerp(p0[1], p1[1], a), lerp(p0[0], p1[0], b), lerp(p0[1], p1[1], b), color=col, width=7.5 * s)
    else:
        c.polyline(drawn, color=col, width=8.5 * s)
    if 0.01 < u < 0.995:
        c.circle(tip[0], tip[1], 24 * s, fill=parse_color(col, 0.28))
        c.circle(tip[0], tip[1], 9 * s, fill="#FFFFFF", stroke=col, width=3.5 * s)
    return tip


# ---------------------------------------------------------------------------
# 13. 3D MAP EXPLAINER
# ---------------------------------------------------------------------------

def draw_relief_map(
    c: Canvas,
    route_pts: Sequence[tuple[float, float]],
    route_u: float = 1.0,
    cut_u: float = 0.0,
) -> None:
    """Bathymetric navy-to-teal sea (#0E2230->#1F5A5C) + warm sandy extruded coastal relief + glowing #FFA63D lane."""
    s = c.scale
    c.gradient_v("#0E2230", "#174247")
    # Coastal shallows shelf
    shelf = [(c.w * 0.06, c.h * 0.72), (c.w * 0.28, c.h * 0.44), (c.w * 0.56, c.h * 0.34), (c.w * 0.88, c.h * 0.52), (c.w * 0.94, c.h * 0.78), (c.w * 0.14, c.h * 0.82)]
    c.polygon(shelf, fill="#1F5A5C")
    # Extruded warm highland terraces
    terraces = [
        ([(0.16, 0.68), (0.34, 0.48), (0.58, 0.42), (0.76, 0.58), (0.64, 0.72), (0.28, 0.74)], "#9A8767"),
        ([(0.24, 0.64), (0.38, 0.46), (0.54, 0.45), (0.66, 0.57), (0.52, 0.66)], "#C4AB80"),
        ([(0.34, 0.56), (0.44, 0.44), (0.53, 0.48), (0.48, 0.58)], "#E8D2A6"),
    ]
    for poly_n, col in terraces:
        pts = [(c.w * x, c.h * y) for x, y in poly_n]
        # Low-sun cast shadow
        c.polygon([(px + 12 * s, py + 8 * s) for px, py in pts], fill=(14, 24, 30, 120))
        c.polygon(pts, fill=col, stroke="#2B2119", width=1.4 * s)
    # Glowing amber data route on dark casing
    if len(route_pts) >= 2 and route_u > 0.01:
        n_show = max(2, int(len(route_pts) * clamp(route_u, 0.0, 1.0)))
        seg = route_pts[:n_show]
        c.polyline(seg, color="#2B2119", width=9.0 * s)
        c.polyline(seg, color="#FFA63D", width=5.0 * s)
        hx, hy = seg[-1]
        c.circle(hx, hy, 14 * s, fill=(255, 166, 61, 80))
        c.circle(hx, hy, 6 * s, fill="#FFC36B")
    # Optional cross-section rock wall cutaway
    if cut_u > 0.05:
        wy = lerp(c.h * 0.78, c.h * 0.56, clamp(cut_u, 0.0, 1.0))
        wh = max(2.0 * s, c.h * 0.80 - wy)
        c.rect(c.w * 0.14, wy, c.w * 0.72, wh, fill="#2B2119", stroke="#FFA63D", width=2.4 * s)
        c.line(c.w * 0.14, wy + min(26 * s, wh * 0.5), c.w * 0.86, wy + min(26 * s, wh * 0.5), color="#4FD1C5", width=2.2 * s)
        if wh > 50 * s:
            for k in range(1, 4):
                sy = wy + wh * (k * 0.24)
                c.line(c.w * 0.16, sy, c.w * 0.84, sy, color=(232, 210, 166, 38), width=1.2 * s)


# ---------------------------------------------------------------------------
# 14. BLOB SIMULATION (PIP SIMULATION)
# ---------------------------------------------------------------------------

def draw_pip_board(c: Canvas, tilt: float = 0.25) -> None:
    """Warm #ECE6DA paper lab board on #E2D9C9 floor with shader-style 1-unit/5-unit grid lines."""
    s = c.scale
    c.clear("#E9E2D5")
    c.rect(0, c.h * 0.18, c.w, c.h * 0.82, fill="#E2D9C9")
    bx, by, bw, bh = 54 * s, 96 * s, c.w - 108 * s, c.h - 230 * s
    c.rect(bx + 6 * s, by + 10 * s, bw, bh, fill=(38, 42, 59, 44), radius=24 * s)
    c.rect(bx, by, bw, bh, fill="#ECE6DA", stroke="#C4BFB6", width=2.4 * s, radius=24 * s)
    step = 44 * s
    x = bx + step
    idx = 1
    while x < bx + bw - 12 * s:
        col = "#D3C6B1" if idx % 5 == 0 else "#E0D7C7"
        c.line(x, by + 12 * s, x, by + bh - 12 * s, color=col, width=1.4 * s if idx % 5 == 0 else 1.0 * s)
        x += step
        idx += 1
    y = by + step
    idy = 1
    while y < by + bh - 12 * s:
        col = "#D3C6B1" if idy % 5 == 0 else "#E0D7C7"
        c.line(bx + 12 * s, y, bx + bw - 12 * s, y, color=col, width=1.4 * s if idy % 5 == 0 else 1.0 * s)
        y += step
        idy += 1


def draw_mochi_pip(
    c: Canvas,
    cx: float,
    cy: float,
    radius: float,
    body_col: Color,
    hop_u: float = 0.0,
    facing: float = 1.0,
    mood: str = "happy",
) -> None:
    """Flocked wide-base domed 'mochi' Pip with curly tuft, dark feet, cheeky blush & blink/happy ink face."""
    s = c.scale
    r = radius * s
    hop_y = abs(math.sin(hop_u * math.pi)) * r * 0.24
    # Contact blob on board (stays grounded while Pip hops)
    c.ellipse(cx, cy + r * 0.44, r * 0.86, r * 0.26, fill=(38, 42, 59, 64))
    py = cy - hop_y
    br, bg, bb, _ = parse_color(body_col)
    foot_col = (int(br * 0.8), int(bg * 0.8), int(bb * 0.8))
    rim_col = (min(255, br + 46), min(255, bg + 46), min(255, bb + 46))
    # Two oval feet
    c.ellipse(cx - r * 0.34, py + r * 0.36, r * 0.24, r * 0.14, fill=foot_col)
    c.ellipse(cx + r * 0.34, py + r * 0.36, r * 0.24, r * 0.14, fill=foot_col)
    # Domed mochi body
    c.ellipse(cx, py, r * 1.04, r * 0.86, fill=body_col, stroke=rim_col, width=2.2 * s)
    # Top curled tuft
    c.arc(cx, py - r * 0.82, r * 0.24, 170, 20, color=body_col, width=max(2.0, r * 0.18))
    # Cheeks & eyes
    fx = facing * r * 0.12
    c.circle(cx - r * 0.38 + fx, py + r * 0.08, r * 0.14, fill=(255, 154, 143, 125))
    c.circle(cx + r * 0.38 + fx, py + r * 0.08, r * 0.14, fill=(255, 154, 143, 125))
    eye_y = py - r * 0.14
    for ex in (cx - r * 0.24 + fx, cx + r * 0.24 + fx):
        if mood == "sleepy":
            c.line(ex - r * 0.10, eye_y, ex + r * 0.10, eye_y, color="#262A3B", width=2.2 * s)
        else:
            c.ellipse(ex, eye_y, r * 0.10, r * 0.14, fill="#262A3B")
            c.circle(ex - r * 0.03, eye_y - r * 0.05, r * 0.04, fill="#FFFFFF")
    if mood == "happy":
        c.arc(cx + fx, py + r * 0.04, r * 0.14, 15, 165, color="#262A3B", width=max(1.5, 2.0 * s))
    else:
        c.line(cx + fx - r * 0.10, py + r * 0.12, cx + fx + r * 0.10, py + r * 0.12, color="#262A3B", width=max(1.5, 2.0 * s))
