"""Firefly Pointillism — The Lantern Boat (pitch-black night #050708, 100% conserved warm bokeh & crisp pointillist silhouettes)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.math import hash1

STYLE = "firefly-pointillism"

film = Film(
    title_hi="जुगनू की नाव",
    title_en="THE LANTERN BOAT · FIREFLIES",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "गहरी अँधेरी रात में सुनहरे जुगनुओं की धारा तैरती हुई शांत नदी पर उतरती है।", "Warm golden fireflies pour across pitch-black night onto calm river water.")
film.cue(4.8, 9.2, "सारे जुगनू घूमकर नाविक और उसकी नाव का रूप ले लेते हैं — एक लालटेन चमकती है।", "Points swirl into a dotted reed boat and boatman holding one guiding lantern.")
film.cue(9.6, 13.8, "दूर किनारे की झाड़ियाँ एक साथ जुगनू लहर से जवाब देती हैं!", "Distant shoreline reeds answer in synchronous golden waves across dark water.")
film.cue(14.2, 18.2, "नाविक और जुगनू ऊपर आकाश में तारे और नक्षत्र बनकर चमक उठते हैं।", "Points lift skyward into cool stars and a shimmering pointillist constellation.")

# Harp, glockenspiel & hand-chime Lydian D major score (STYLE.md §7)
_lydian = [62, 66, 69, 73, 74, 73, 69, 66]
for i in range(44):
    t0 = i * 0.42
    p = _lydian[i % len(_lydian)]
    film.note(t0, "harp", p, dur=0.52, vel=0.38, pan=-0.22 if i % 2 == 0 else 0.22)
    if i % 4 == 0:
        film.note(t0, "pad", p - 12, dur=1.2, vel=0.32)
    if 9.6 <= t0 <= 13.8 and i % 3 == 0:
        film.note(t0, "bell", p + 12, dur=0.40, vel=0.34, pan=0.3)

film.hit("bell_chime", at=5.0, gain=0.42)
film.hit("bell_chime", at=9.8, gain=0.46)
film.hit("ding", at=14.6, gain=0.40)


def _splat_dot(c, x: float, y: float, r: float, core_col: tuple[int, int, int], edge_col: tuple[int, int, int], bright: float = 1.0) -> None:
    c.circle(x, y, r * 2.6, fill=(edge_col[0], edge_col[1], edge_col[2], int(28 * bright)))
    c.circle(x, y, r * 1.5, fill=(edge_col[0], edge_col[1], edge_col[2], int(90 * bright)))
    c.circle(x, y, max(1.2, r * 0.65), fill=(core_col[0], core_col[1], core_col[2], int(245 * bright)))


def _draw_firefly_world(c, form_u: float, ripple_u: float, sky_u: float, t: float) -> None:
    s = c.scale
    c.gradient_v("#050708", "#060907")
    # Background out-of-focus meadow bokeh (dim)
    for b in range(28):
        bx = c.w * (0.06 + 0.88 * hash1(b * 37 + 11))
        by = c.h * (0.48 + 0.28 * hash1(b * 53 + 7)) + math.sin(t * 0.9 + b) * 6 * s
        br = (8 + 14 * hash1(b * 19)) * s
        if (b + int(t * 2)) % 4 == 0:
            _splat_dot(c, bx, by, br, (240, 245, 200), (130, 155, 85), bright=0.45)
    # Foreground reeds (lime green dots)
    for r in range(22):
        rx = c.w * (0.04 + 0.92 * hash1(r * 71 + 3))
        ry = c.h * 0.72
        for seg_i in range(5):
            px = rx + seg_i * (hash1(r * 13) - 0.5) * 14 * s + math.sin(t * 1.4 + r) * seg_i * 1.5 * s
            py = ry - seg_i * 18 * s
            _splat_dot(c, px, py, 2.2 * s, (238, 245, 214), (115, 150, 95), bright=0.65)
    # Reed boat + boatman silhouette formed from conserved amber/lime points
    if form_u > 0.05:
        cx = c.w * (0.28 + 0.24 * form_u)
        cy = c.h * (0.62 - 0.26 * sky_u)
        # Boat crescent outline points
        for k in range(22):
            u = (k / 21.0) * 2.0 - 1.0
            bx = cx + u * 125 * s * (1.0 - 0.4 * sky_u)
            by = cy + (1.0 - u * u) * 32 * s
            col_c = (240, 242, 245) if sky_u > 0.5 else (238, 245, 214)
            col_e = (166, 170, 178) if sky_u > 0.5 else (163, 178, 134)
            _splat_dot(c, bx, by, 3.0 * s, col_c, col_e, bright=0.95)
            # Water reflection below when near river
            if sky_u < 0.4:
                _splat_dot(c, bx + math.sin(t * 3 + k) * 4 * s, cy + 52 * s + (1.0 - u * u) * 18 * s, 2.5 * s, (238, 245, 214), (115, 150, 95), bright=0.35)
        # Boatman amber outline (#B2A076 / #F5ECC6)
        for p_idx in range(16):
            ang = (p_idx / 16.0) * math.tau
            hx = cx - 10 * s + math.cos(ang) * 14 * s
            hy = cy - 66 * s + math.sin(ang) * 14 * s
            _splat_dot(c, hx, hy, 2.6 * s, (245, 236, 198), (178, 160, 118), bright=0.92)
        for torso_k in range(12):
            ty = cy - 50 * s + torso_k * 4.5 * s
            _splat_dot(c, cx - 16 * s, ty, 2.8 * s, (245, 236, 198), (178, 160, 118), bright=0.90)
            _splat_dot(c, cx + 2 * s, ty, 2.8 * s, (245, 236, 198), (178, 160, 118), bright=0.90)
        # Guiding bright lantern point
        lx, ly = cx + 44 * s, cy - 42 * s
        _splat_dot(c, lx, ly, 6.0 * s, (255, 250, 224), (245, 210, 110), bright=1.0)
    # Synchronous flash wave on far shore
    if ripple_u > 0.01:
        for k in range(36):
            fx = c.w * (0.08 + (k / 35.0) * 0.84)
            fy = c.h * (0.34 + 0.06 * math.sin(k * 1.4))
            d_wave = abs((k / 35.0) - ripple_u)
            pulse = 1.0 if d_wave < 0.14 else 0.25
            _splat_dot(c, fx, fy, 3.2 * s * (1.4 if pulse > 0.5 else 0.9), (245, 242, 226), (166, 178, 121), bright=pulse)


def scene_pour(c, lt: float, sd: float) -> None:
    _draw_firefly_world(c, form_u=eo(seg(lt, 1.8, 4.2)) * 0.4, ripple_u=0.0, sky_u=0.0, t=lt)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("जुगनू की नाव", c.w * 0.26, c.h * 0.16, size=48, color="#F5ECC6", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="fp_hi")
        c.text("THE LANTERN BOAT · POINTILLISM", c.w * 0.26, c.h * 0.23, size=19, color="#D8E0BA", role="en_serif", alpha=ta, shadow=None, track_id="fp_en")


def scene_gather(c, lt: float, sd: float) -> None:
    _draw_firefly_world(c, form_u=0.4 + 0.6 * eo(seg(lt, 0.2, 2.2)), ripple_u=0.0, sky_u=0.0, t=lt + 4.5)


def scene_reply(c, lt: float, sd: float) -> None:
    _draw_firefly_world(c, form_u=1.0, ripple_u=lt / sd, sky_u=0.0, t=lt + 9.0)


def scene_constellation(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.2, 2.6))
    _draw_firefly_world(c, form_u=1.0, ripple_u=0.5, sky_u=u, t=lt + 13.5)
    # Cool stars in sky
    for st in range(18):
        sx = c.w * (0.08 + 0.84 * hash1(st * 41))
        sy = c.h * (0.08 + 0.30 * hash1(st * 23))
        _splat_dot(c, sx, sy, 2.2 * c.scale, (240, 242, 245), (166, 170, 178), bright=u * 0.8)


film.scene("pour", 4.5, scene_pour)
film.scene("gather", 4.5, scene_gather)
film.scene("reply", 4.5, scene_reply)
film.scene("constellation", 5.0, scene_constellation)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
