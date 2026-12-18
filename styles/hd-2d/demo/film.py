"""2.5D Pixel Art (HD-2D) — The Bridge Lantern Bearer (3D diorama bridge, pixel sprites, warm lantern particles, tilt-shift DOF)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.cartoons_games import apply_tilt_shift_blur

STYLE = "hd-2d"

film = Film(
    title_hi="पुल की लालटेन",
    title_en="THE BRIDGE LANTERN",
    style=STYLE,
    dur=18.5,
    still_t=10.2,
)

film.cue(0.4, 4.4, "ऊँची 2.5D घाटी में लकड़ी के पुल और झोपड़ियों की शाम।", "High 3/4 twilight gorge — miniature timber bridge and glowing cottages.")
film.cue(4.8, 9.2, "छोटी लालटेन लिए यात्री कोहरे के बीच पुल पार करती है।", "The pixel lantern-bearer steps across the mist-lit wooden trestle.")
film.cue(9.6, 13.8, "सुनहरी चिंगारियाँ उठती हैं और बुझा हुआ स्तंभ फिर चमक उठता है।", "Warm amber embers rise as the great harbor brazier ignites!")
film.cue(14.2, 18.2, "गहराई और रोशनी से जगमगाती पिक्सेल घाटी मुस्कुराती है।", "Depth-of-field blooms over the pixel timber village at nightfall.")

# Lush orchestral harp + celesta + deep wooden strings score
_harp = [55, 62, 67, 71, 74, 71, 67, 62, 52, 59, 64, 67, 71, 67, 64, 59]
for i in range(44):
    t0 = i * 0.42
    p = _harp[i % len(_harp)]
    film.note(t0, "harp", p, dur=0.55, vel=0.45, pan=-0.22 if i % 2 == 0 else 0.22)
    if i % 4 == 0:
        film.note(t0, "strings", p - 12, dur=1.4, vel=0.35)
    if i % 8 == 3:
        film.note(t0, "celesta", p + 12, dur=0.65, vel=0.32, pan=0.15)

film.hit("step", at=5.2, gain=0.45)
film.hit("step", at=6.4, gain=0.45)
film.hit("ignite", at=10.0, gain=0.62)
film.hit("bell_chime", at=14.6, gain=0.46)


def _draw_pixel_diorama_bg(c, cam_x: float, lit: float, t: float) -> float:
    s = c.scale
    # Deep twilight atmospheric mist background (smooth fog behind stepped pixel geometry)
    c.rect(0, 0, c.w, c.h, fill="#191628")
    for b in range(6):
        u = b / 6.0
        c.rect(0, c.h * u, c.w, c.h * 0.18, fill=(int(24 + 28 * u), int(22 + 22 * u), int(48 + 20 * u)))
    # Stepped distant cliffs & pixel cottages on stone cliff
    cy = c.h * 0.56
    # Left & right 3D perspective cliff blocks with pixel brick highlights
    c.rect(0, cy - 110 * s, c.w * 0.28 - cam_x * 0.2, c.h * 0.55, fill="#2A263A", stroke="#14111E", width=3 * s)
    c.rect(c.w * 0.72 - cam_x * 0.2, cy - 135 * s, c.w * 0.34, c.h * 0.60, fill="#2D283E", stroke="#14111E", width=3 * s)
    # 3/4 Cottage on left cliff with glowing amber pixel windows
    hx, hy = c.w * 0.14 - cam_x * 0.25, cy - 175 * s
    c.rect(hx, hy, 130 * s, 90 * s, fill="#6E5242", stroke="#241918", width=3 * s)
    c.polygon([(hx - 14 * s, hy), (hx + 65 * s, hy - 54 * s), (hx + 144 * s, hy)], fill="#4A3238", stroke="#241918", width=3 * s)
    for wx in (hx + 22 * s, hx + 76 * s):
        c.rect(wx, hy + 26 * s, 26 * s, 30 * s, fill="#FFBE55", stroke="#241918", width=2.5 * s)
    # 3D perspective wooden bridge deck spanning the misty gorge
    c.rect(0, cy, c.w, 42 * s, fill="#684A38", stroke="#241812", width=3 * s)
    c.rect(0, cy - 12 * s, c.w, 12 * s, fill="#8A644A", stroke="#241812", width=2 * s)
    # Wooden bridge posts
    for p in range(11):
        px = (p * 195 * s - cam_x * 0.5) % (c.w + 180 * s) - 90 * s
        c.rect(px, cy - 42 * s, 14 * s, 42 * s, fill="#583E2E", stroke="#241812", width=2 * s)
        c.rect(px - 4 * s, cy + 42 * s, 22 * s, 190 * s, fill="#402C24")
    # Great Harbor Brazier tower on right pier
    bx, by = c.w * 0.78 - cam_x * 0.3, cy - 90 * s
    c.rect(bx - 22 * s, by, 44 * s, 90 * s, fill="#48465C", stroke="#1B1926", width=3 * s)
    c.polygon([(bx - 32 * s, by), (bx + 32 * s, by), (bx + 22 * s, by + 22 * s), (bx - 22 * s, by + 22 * s)], fill="#323042", stroke="#1B1926", width=3 * s)
    if lit > 0.1:
        for mult, alp in ((1.0, 0.14), (0.68, 0.22), (0.42, 0.34)):
            c.circle(bx, by - 16 * s, (72 + 78 * lit) * mult * s, fill=(255, 168, 56, int(255 * alp * lit)))
        c.circle(bx, by - 16 * s, (16 + 10 * lit) * s, fill="#FFCA57")
        c.circle(bx, by - 16 * s, (8 + 5 * lit) * s, fill="#FFF6C4")
    # Drifting golden embers
    for k in range(14):
        ex = ((k * 147 + t * 44) % 1920) * (c.w / 1920.0)
        ey = cy - 40 * s - ((k * 63 + t * 38) % 240) * s
        c.rect(ex, ey, 5 * s, 5 * s, fill=(255, 211, 122, 204))
    return cy


def _draw_pixel_walker(c, cx: float, fy: float, t: float) -> None:
    s = c.scale
    # Flat pixel cutout sprite standing on bridge with contact drop shadow
    c.ellipse(cx, fy + 4 * s, 26 * s, 8 * s, fill=(14, 10, 20, 165))
    ps = 6.5 * s  # crisp chunky pixel grid unit
    bob = int(abs(math.sin(t * 7)) * 1.5) * ps
    # Cloak + pixel face + lantern held forward
    c.rect(cx - 2 * ps, fy - 7 * ps - bob, 4 * ps, 6 * ps, fill="#436B9E", stroke="#182238", width=1.5 * s)
    c.rect(cx - 2 * ps, fy - 10 * ps - bob, 4 * ps, 3 * ps, fill="#F4CFB0")
    c.rect(cx - 2.5 * ps, fy - 11 * ps - bob, 5 * ps, 2 * ps, fill="#D94F42")
    # Soft multi-ring amber lantern glow sphere
    lx, ly = cx + 5.0 * ps, fy - 5 * ps - bob
    c.circle(lx, ly, 46 * s, fill=(255, 190, 74, 48))
    c.circle(lx, ly, 26 * s, fill=(255, 210, 96, 85))
    c.rect(lx - ps, ly - ps, 2 * ps, 2.5 * ps, fill="#FFE680", stroke="#2C1D14", width=1.5 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    cy = _draw_pixel_diorama_bg(c, cam_x=0.0, lit=0.15, t=lt)
    _draw_pixel_walker(c, c.w * 0.24, cy - 6 * s, lt)
    apply_tilt_shift_blur(c, 0.36, 0.68)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.24, c.h * 0.12, c.w * 0.52, 122 * s, fill=(22, 17, 20, int(230 * ta)), stroke=(216, 157, 74, int(250 * ta)), width=2.8 * s, radius=6 * s)
    c.text("पुल की लालटेन", c.w * 0.5, c.h * 0.165, size=50, color="#FFF2D6", role="hi_serif", bold=True, alpha=ta, track_id="hd_t_hi")
    c.text("THE BRIDGE LANTERN · 2.5D", c.w * 0.5, c.h * 0.222, size=23, color="#F2B968", role="en_serif", bold=True, alpha=ta, track_id="hd_t_en")


def scene_cross(c, lt: float, sd: float) -> None:
    s = c.scale
    u = lt / sd
    cy = _draw_pixel_diorama_bg(c, cam_x=u * 90 * s, lit=0.2, t=lt + 4.5)
    _draw_pixel_walker(c, c.w * (0.28 + 0.32 * u), cy - 6 * s, lt + 4.5)
    apply_tilt_shift_blur(c, 0.36, 0.68)


def scene_ignite(c, lt: float, sd: float) -> None:
    s = c.scale
    lit = eo(seg(lt, 0.35, 1.8))
    cy = _draw_pixel_diorama_bg(c, cam_x=90 * s, lit=0.2 + 0.8 * lit, t=lt + 9.0)
    _draw_pixel_walker(c, c.w * 0.64, cy - 6 * s, lt + 9.0)
    apply_tilt_shift_blur(c, 0.34, 0.68)


def scene_beacon(c, lt: float, sd: float) -> None:
    s = c.scale
    cy = _draw_pixel_diorama_bg(c, cam_x=95 * s, lit=1.0, t=lt + 13.5)
    _draw_pixel_walker(c, c.w * 0.68, cy - 6 * s, lt + 13.5)
    apply_tilt_shift_blur(c, 0.32, 0.70)


film.scene("open", 4.5, scene_open)
film.scene("cross", 4.5, scene_cross)
film.scene("ignite", 4.5, scene_ignite)
film.scene("beacon", 5.0, scene_beacon)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
