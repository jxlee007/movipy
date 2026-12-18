"""Batch 8 specialized engines for Edit & Documentary styles:
1. caption-news: Ledger account-book ruled sheets, channel bug + source tag + document highlighter sweep + split ledger
2. newsreel: 1.37:1 projected silver gate with weave, scratches, dust, spinning headline page, wire globe ident
3. countdown: Hard-edged live split-screen grid on #06080A, fixed-slot #FF5B1F T-/T+ clock, 10-seg bar, sync chips
4. city-symphony: 1.85:1 35mm release print matte, 360-deg frame-blended light trails, sodium Day Ring, 3x3 scattered grid
5. visual-investigation: Cold #0B0C0E desk, monochrome evidence plates, clockwise #FF4A2E circle + 2x loupe, teletype card
6. kino-montage: Constructivist #141210/#EDE4D0/#D52B1E print, -18 deg girders, paper-bordered cut-outs, red wipe
7. telestrator: Broadcast pitch overlay (bug, score flip, source clock), player ring, comet trail, 3D flatten to #0C1411 board
8. news-package: Lemon/gold brand plate sting -> top-right bug, vertical band wipe, split-flap tiles, stamp
"""
from __future__ import annotations

import math


from movipy.canvas import Canvas, Color, parse_color
from movipy.math import clamp, hash1


# ---------------------------------------------------------------------------
# 1. CAPTION NEWS
# ---------------------------------------------------------------------------

def draw_ledger_sheet(c: Canvas, slide_u: float = 1.0) -> float:
    """#151512 ledger sheet sliding from right with ruled horizontal lines every 54px and red double margin."""
    s = c.scale
    ox = (1.0 - clamp(slide_u, 0.0, 1.0)) * c.w
    c.rect(ox, 0, c.w, c.h, fill="#151512")
    y = 54 * s
    while y < c.h - 20 * s:
        c.line(ox, y, ox + c.w, y, color=(255, 255, 255, 13), width=1.2 * s)
        y += 54 * s
    c.line(ox + 78 * s, 0, ox + 78 * s, c.h, color=(255, 74, 61, 140), width=1.5 * s)
    c.line(ox + 86 * s, 0, ox + 86 * s, c.h, color=(255, 74, 61, 140), width=1.5 * s)
    return ox


def draw_news_bug_and_source(c: Canvas, desk_name: str, src_tag: str, credit: str = "", src_u: float = 1.0) -> None:
    """Top-left yellow channel bug + sliding dark source tag + optional top-right CC BY credit chip."""
    s = c.scale
    c.rect(48 * s, 26 * s, 226 * s, 38 * s, fill="#FFC21A")
    c.text(desk_name, 161 * s, 45 * s, size=18, color="#0E0E0C", role="hi_sans", bold=True, shadow=None, pass_check=True)
    if src_u > 0.05 and src_tag:
        sx = 48 * s - (1.0 - clamp(src_u, 0.0, 1.0)) * 220 * s
        c.rect(sx, 70 * s, 310 * s, 30 * s, fill=(14, 14, 12, 220), stroke="#5E5C55", width=1.2 * s)
        c.text(src_tag, sx + 155 * s, 85 * s, size=14, color="#F7F5EF", role="mono", bold=True, shadow=None, pass_check=True)
    if credit:
        c.rect(c.w - 280 * s, 26 * s, 236 * s, 28 * s, fill=(14, 14, 12, 165))
        c.text(credit, c.w - 162 * s, 40 * s, size=13, color="#E4E0D4", role="mono", bold=False, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 2. 1920s NEWSREEL
# ---------------------------------------------------------------------------

def draw_newsreel_gate(c: Canvas, t: float, draw_inner_fn) -> tuple[float, float, float, float]:
    """1.37:1 warm silver projected gate on pure black surround with subtle weave, scratches & dust specks."""
    s = c.scale
    gw = c.h * 1.37
    gx = (c.w - gw) * 0.5
    f_idx = int(t * 24.0)
    wx = (hash1(f_idx * 17 + 3) - 0.5) * 3.0 * s
    wy = (hash1(f_idx * 29 + 5) - 0.5) * 2.4 * s
    c.rect(0, 0, c.w, c.h, fill="#000000")
    # Warm silver field inside gate
    c.rect(gx + wx, 6 * s + wy, gw, c.h - 12 * s, fill="#DED5C2", radius=24 * s)
    draw_inner_fn(gx + wx, 6 * s + wy, gw, c.h - 12 * s)
    # 1..2 brief vertical scratches & dust specks inside gate
    for k in range(2):
        if hash1(f_idx // 9 + k * 41) > 0.45:
            sx = gx + (0.18 + 0.64 * hash1(f_idx // 9 + k * 73)) * gw
            c.line(sx, 16 * s, sx + 1.5 * s, c.h - 16 * s, color=(35, 30, 24, 55), width=1.4 * s)
    # Pure black mask frame around 1.37:1 perimeter
    c.rect(0, 0, max(0.0, gx), c.h, fill="#000000")
    c.rect(gx + gw, 0, max(0.0, c.w - (gx + gw)), c.h, fill="#000000")
    c.rect(gx, 0, gw, c.h, stroke="#1A1814", width=6 * s, radius=24 * s)
    return (gx, 0.0, gw, c.h)


def draw_wire_globe(c: Canvas, cx: float, cy: float, r: float, rot: float, col: Color = "#ECE7DC") -> None:
    """Art Deco wireframe newsreel globe spinning with latitude/longitude ellipses."""
    s = c.scale
    rs = r * s
    c.circle(cx, cy, rs, stroke=col, width=2.8 * s)
    for k in range(4):
        phase = ((rot + k * 0.25) % 1.0) * math.pi
        rx = max(3.0 * s, abs(math.cos(phase)) * rs)
        c.ellipse(cx, cy, rx, rs, stroke=parse_color(col, 0.8), width=1.8 * s)
    for lat in (-0.55, 0.0, 0.55):
        w_lat = math.sqrt(max(0.05, 1.0 - lat * lat)) * rs
        y_lat = cy + lat * rs
        c.line(cx - w_lat, y_lat, cx + w_lat, y_lat, color=parse_color(col, 0.75), width=1.6 * s)


# ---------------------------------------------------------------------------
# 3. LIVE COUNTDOWN SPLIT-SCREEN
# ---------------------------------------------------------------------------

def draw_countdown_clock(
    c: Canvas,
    cx: float,
    cy: float,
    w: float,
    h: float,
    t_rel: float,
    stage: str = "RELEASE",
) -> None:
    """Fixed-slot T-/T+ countdown block: orange on near-black before 0, inverted solid #FF5B1F at >=0."""
    s = c.scale
    after_zero = t_rel >= 0.0
    bg = "#FF5B1F" if after_zero else "#0B0E11"
    fg = "#0A0B0C" if after_zero else "#FF5B1F"
    sub_col = "#1E120C" if after_zero else "#7C878D"
    x0, y0 = cx - w * 0.5, cy - h * 0.5
    c.rect(x0, y0, w, h, fill=bg, stroke="#FF5B1F" if after_zero else "#2E3238", width=2.0 * s)
    # Top 3-segment control strip
    segs = ("DAM OPS", "GATE LOCK", "SPILLWAY")
    active_i = 2 if after_zero else (1 if t_rel > -5.0 else 0)
    sw = (w - 24 * s) / 3.0
    for idx, name in enumerate(segs):
        sx = x0 + 12 * s + idx * sw
        is_act = idx == active_i
        pill_bg = "#0A0B0C" if (after_zero and is_act) else ("#FF5B1F" if is_act else "#161B20")
        pill_fg = "#FF5B1F" if (after_zero and is_act) else ("#0A0B0C" if is_act else "#7C878D")
        c.rect(sx, y0 + 8 * s, sw - 4 * s, 20 * s, fill=pill_bg)
        c.text(name, sx + (sw - 4 * s) * 0.5, y0 + 18 * s, size=11, color=pill_fg, role="mono", bold=True, shadow=None, pass_check=True)
    # Formatted fixed-width T-/T+ timer
    sign = "T+" if after_zero else "T-"
    val = abs(t_rel)
    mins = int(val // 60)
    secs = int(val % 60)
    tenths = int((val - math.floor(val)) * 10)
    clock_str = f"{sign}{mins:02d}:{secs:02d}.{tenths}"
    c.text(clock_str, cx, cy + 4 * s, size=44, color=fg, role="mono", bold=True, shadow=None, pass_check=True)
    # 10-segment sub-second bar
    frac = val - math.floor(val)
    filled = int(frac * 10) if after_zero else (10 - int(frac * 10))
    bw = (w - 40 * s) / 10.0
    for k in range(10):
        col = fg if k < filled else sub_col
        c.rect(x0 + 20 * s + k * bw, y0 + h - 18 * s, bw - 3 * s, 8 * s, fill=col)
    c.text(stage, cx, y0 + h - 30 * s, size=11, color=sub_col, role="mono", bold=True, shadow=None, pass_check=True)


def draw_sync_chip(c: Canvas, x: float, y: float, cam_name: str, synced: bool = True) -> None:
    """Top-left camera chip inside split cell: orange dot if LIVE SYNC, grey if SAME WINDOW."""
    s = c.scale
    c.rect(x, y, 168 * s, 24 * s, fill=(6, 8, 10, 215), stroke="#2E3238", width=1.0 * s)
    dot = "#FF5B1F" if synced else "#7C878D"
    lbl = f"{cam_name} · SYNC" if synced else f"{cam_name} · WIN"
    c.circle(x + 12 * s, y + 12 * s, 4.2 * s, fill=dot)
    c.text(lbl, x + 94 * s, y + 12 * s, size=11, color="#F2F5F7" if synced else "#7C878D", role="mono", bold=True, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 4. CITY SYMPHONY (1.85:1 Release Print + Sodium Accent + Day Ring)
# ---------------------------------------------------------------------------

def draw_symphony_matte_and_ring(c: Canvas, hour_24: float, freeze_ring: bool = False) -> None:
    """1.85:1 top/bottom black release-print matte + thin #D9772F sodium Day Ring bottom-right."""
    s = c.scale
    # 1.85:1 matte inside 16:9 (~2.2% bar top & bottom)
    bar_h = int(c.h * 0.025)
    c.rect(0, 0, c.w, bar_h, fill="#000000")
    c.rect(0, c.h - bar_h, c.w, bar_h, fill="#000000")
    # Thin sodium Day Ring bottom right
    rx, ry, rr = c.w - 72 * s, c.h - 118 * s, 32 * s
    ring_col = "#70533C" if freeze_ring else "#D9772F"
    c.circle(rx, ry, rr, stroke=(237, 232, 223, 85), width=2.0 * s)
    ang = (hour_24 / 24.0) * math.tau - math.pi * 0.5
    arc = [(rx + math.cos(ang - k * 0.09) * rr, ry + math.sin(ang - k * 0.09) * rr) for k in range(9)]
    c.polyline(arc, color=ring_col, width=3.0 * s)
    c.line(rx, ry, rx + math.cos(ang) * (rr - 5 * s), ry + math.sin(ang) * (rr - 5 * s), color=ring_col, width=2.4 * s)


# ---------------------------------------------------------------------------
# 5. VISUAL INVESTIGATION (Forensic Cold Desk)
# ---------------------------------------------------------------------------

def draw_forensic_circle_loupe(
    c: Canvas,
    tx: float,
    ty: float,
    r: float,
    prog: float,
    label: str,
    lx: float,
    ly: float,
) -> None:
    """Clockwise #FF4A2E forensic red ring + leader line + bold mono/sans finding card."""
    s = c.scale
    u = clamp(prog, 0.0, 1.0)
    if u <= 0.02:
        return
    steps = max(4, int(36 * u))
    pts = [(tx + math.cos(-math.pi * 0.5 + (k / 36.0) * math.tau) * r * s, ty + math.sin(-math.pi * 0.5 + (k / 36.0) * math.tau) * r * s) for k in range(steps + 1)]
    c.polyline(pts, color="#FF4A2E", width=3.0 * s)
    if u > 0.55:
        lu = (u - 0.55) / 0.45
        sx = tx + math.cos(-0.6) * r * s
        sy = ty + math.sin(-0.6) * r * s
        ex = sx + (lx - sx) * lu
        ey = sy + (ly - sy) * lu
        c.line(sx, sy, ex, ey, color="#FF4A2E", width=2.0 * s)
        if u > 0.85:
            c.rect(lx, ly - 16 * s, 210 * s, 32 * s, fill="#141619", stroke="#FF4A2E", width=1.6 * s)
            c.text(label, lx + 105 * s, ly, size=14, color="#ECEAE4", role="mono", bold=True, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 6. CONSTRUCTIVIST MONTAGE
# ---------------------------------------------------------------------------

def draw_constructivist_girder(
    c: Canvas,
    cx: float,
    cy: float,
    length: float,
    thickness: float,
    angle_deg: float = -18.0,
    col: Color = "#D52B1E",
) -> None:
    """Slanted beam along -18 deg constructive axis."""
    s = c.scale
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad) * (length * 0.5 * s), math.sin(rad) * (length * 0.5 * s)
    nx, ny = -math.sin(rad) * (thickness * 0.5 * s), math.cos(rad) * (thickness * 0.5 * s)
    pts = [(cx - dx - nx, cy - dy - ny), (cx + dx - nx, cy + dy - ny), (cx + dx + nx, cy + dy + ny), (cx - dx + nx, cy - dy + ny)]
    c.polygon(pts, fill=col)


def draw_constructivist_cutout_worker(c: Canvas, x: float, fy: float, scale_f: float = 1.0) -> None:
    """Halftone silhouette worker scissored out with crisp #EDE4D0 7px paper border."""
    s = c.scale * scale_f
    # 7px cream paper border silhouette
    c.circle(x, fy - 76 * s, 16 * s, fill="#EDE4D0")
    c.polygon([(x - 24 * s, fy), (x - 16 * s, fy - 58 * s), (x + 16 * s, fy - 58 * s), (x + 24 * s, fy)], fill="#EDE4D0")
    # Dark monochrome cutout body inside
    c.circle(x, fy - 76 * s, 11 * s, fill="#141210")
    c.polygon([(x - 17 * s, fy - 3 * s), (x - 11 * s, fy - 53 * s), (x + 11 * s, fy - 53 * s), (x + 17 * s, fy - 3 * s)], fill="#141210")


# ---------------------------------------------------------------------------
# 7. SPORTS TELESTRATOR
# ---------------------------------------------------------------------------

def draw_telestrator_packaging(c: Canvas, mode_lbl: str, home_s: int, away_s: int, minute_str: str, clock_txt: str = "") -> None:
    """Always-on top-right corner bug + bottom-right score bar + top-left analysis clock."""
    s = c.scale
    # Corner bug top-right (present from frame 1)
    bx, by, bw, bh = c.w - 280 * s, 26 * s, 248 * s, 54 * s
    c.rect(bx, by, bw, bh, fill=(8, 12, 14, 240), stroke="#2B323A", width=1.4 * s)
    c.rect(bx, by, bw, 24 * s, fill="#FFD400")
    c.text("PITCH LAB TV", bx + bw * 0.5, by + 12 * s, size=13, color="#080C0E", role="en_sans", bold=True, shadow=None, pass_check=True)
    m_col = "#FF3B30" if mode_lbl == "LIVE" else ("#3FD8FF" if mode_lbl == "REPLAY" else "#FFD400")
    c.circle(bx + 22 * s, by + 39 * s, 5.5 * s, fill=m_col)
    c.text(mode_lbl, bx + bw * 0.5 + 8 * s, by + 39 * s, size=14, color=m_col, role="mono", bold=True, shadow=None, pass_check=True)
    # Score bar bottom-right
    sx, sy, sw, sh = c.w - 306 * s, c.h - 84 * s, 274 * s, 46 * s
    c.rect(sx, sy, sw, sh, fill=(8, 12, 14, 242), stroke="#FFD400", width=1.8 * s)
    c.text(f"HOM {home_s} - {away_s} AWY   {minute_str}", sx + sw * 0.5, sy + sh * 0.5, size=17, color="#F4F1E8", role="mono", bold=True, shadow=None, pass_check=True)
    # Top-left source clock in ANALYSIS/REWIND/REPLAY
    if clock_txt:
        c.rect(34 * s, 26 * s, 224 * s, 38 * s, fill=(8, 12, 14, 230), stroke="#3A424C", width=1.2 * s)
        c.text(clock_txt, 146 * s, 45 * s, size=15, color="#F4F1E8", role="mono", bold=True, shadow=None, pass_check=True)


# ---------------------------------------------------------------------------
# 8. BROADCAST NEWS PACKAGE
# ---------------------------------------------------------------------------

def draw_brand_plate(c: Canvas, cx: float, cy: float, sc_plate: float = 1.0) -> None:
    """Signature 520x180 lemon parallelogram brand plate with ink & gold stripes + NEWS DESK."""
    s = c.scale * sc_plate
    pw, ph = 390 * s, 112 * s
    sl = 28 * s
    pts = [(cx - pw * 0.5 + sl, cy - ph * 0.5), (cx + pw * 0.5 + sl, cy - ph * 0.5), (cx + pw * 0.5 - sl, cy + ph * 0.5), (cx - pw * 0.5 - sl, cy + ph * 0.5)]
    c.polygon(pts, fill="#F2CF1D", stroke="#121417", width=2.4 * s)
    # Left ink & gold stripes along slant
    c.polygon([(pts[0][0], pts[0][1]), (pts[0][0] + 22 * s, pts[0][1]), (pts[3][0] + 22 * s, pts[3][1]), (pts[3][0], pts[3][1])], fill="#121417")
    c.polygon([(pts[0][0] + 24 * s, pts[0][1]), (pts[0][0] + 36 * s, pts[0][1]), (pts[3][0] + 36 * s, pts[3][1]), (pts[3][0] + 24 * s, pts[3][1])], fill="#D4B064")
    c.text("NEWS DESK", cx + 16 * s, cy, size=max(11, int(25 * sc_plate)), color="#121417", role="en_sans", bold=True, shadow=None, pass_check=True)
