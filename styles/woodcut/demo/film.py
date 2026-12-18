"""Woodcut Print (काष्ठ मुद्रण) — The Iron Bell: carved relief sky gouges, molten pour, split-bell silence, vermilion seal."""
from __future__ import annotations

import math

from movipy import Film, eo, fx, lerp, seg
from movipy.canvas import parse_color
from movipy.engines.print_type import draw_woodcut_sky

STYLE = "woodcut"
DUR = 18.5
WOOD = "#120E0B"
CREAM = "#F1E6D0"
RED = "#B52B1D"

film = Film(title_hi="लोहे का घंटा", title_en="The Iron Bell", style=STYLE, dur=DUR, still_t=15.2)

film.cue(0.5, 4.4, "लकड़ी के तख़्ते पर ख़ाली घंटाघर उकेरा गया।", "An empty belfry carved deep into charred pine wood.")
film.cue(5.1, 9.5, "भट्टी से पिघला लोहा साँचे में बह चला।", "Molten iron pours down the dark channels of the mould.")
film.cue(9.9, 13.4, "पहला घंटा ठंडा होते ही बीच से चटक गया।", "As the first bell cools, a sharp crack splits its rim.")
film.cue(13.8, 18.0, "दूसरी ढलाई गूँजी और आकाश पर लाल मुहर लग गई।", "The second casting rings out, stamped by a crimson seal.")

for k, p in enumerate(("A2", "E3", "C4", "A3", "B3", "E3")):
    film.note(0.4 + k * 0.72, "guqin", p, dur=0.85, vel=0.72, pan=-0.2)
for k, p in enumerate(("A2", "F2", "E2", "A2")):
    film.note(5.2 + k * 1.1, "bass", p, dur=1.0, vel=0.78, pan=0.0)
for k, p in enumerate(("A3", "C4", "E4", "A4")):
    film.note(14.0 + k * 0.85, "strings", p, dur=2.6, vel=0.55, pan=0.1)

film.hit("chisel_cut", at=0.6, d=0.18, gain=0.52)
film.hit("ignite", at=5.2, gain=0.55)
film.hit("glass_shatter", at=10.0, gain=0.60)
film.hit("gong", at=14.0, f0=146.8, d=2.4, gain=0.72)


def _draw_belfry(c, bx: float, by: float, has_bell: bool, cracked: bool = False, swing: float = 0.0) -> None:
    s = c.scale
    c.polygon([(bx - 120 * s, by), (bx - 92 * s, by - 320 * s), (bx + 92 * s, by - 320 * s), (bx + 120 * s, by)], fill=WOOD, stroke=CREAM, width=4.0 * s)
    c.polygon([(bx - 150 * s, by - 315 * s), (bx, by - 420 * s), (bx + 150 * s, by - 315 * s)], fill=CREAM, stroke=WOOD, width=4.0 * s)
    c.rect(bx - 64 * s, by - 280 * s, 128 * s, 180 * s, fill=WOOD, stroke=CREAM, width=3.2 * s)
    for k in range(8):
        yy = by - 30 * s - k * 28 * s
        c.line(bx - 95 * s, yy, bx - 40 * s, yy, color=CREAM, width=2.2 * s)
    if has_bell:
        ang = math.sin(swing) * 0.16
        bcx, bcy = bx + math.sin(ang) * 48 * s, by - 190 * s
        c.polygon([(bcx - 36 * s, bcy - 54 * s), (bcx + 36 * s, bcy - 54 * s), (bcx + 56 * s, bcy + 36 * s), (bcx - 56 * s, bcy + 36 * s)], fill=CREAM, stroke=WOOD, width=3.5 * s)
        c.circle(bcx, bcy + 44 * s, 11 * s, fill=RED if not cracked else WOOD)
        if cracked:
            c.polyline([(bcx + 8 * s, bcy - 36 * s), (bcx - 6 * s, bcy - 6 * s), (bcx + 14 * s, bcy + 34 * s)], color=RED, width=4.5 * s)


def shot_empty_belfry(c, lt, sd):
    s = c.scale
    carve = eo(seg(lt, 0.1, 2.2))
    draw_woodcut_sky(c, c.w * 0.24, c.h * 0.26, 56 * s, WOOD, CREAM, rays=22, carve_prog=carve)
    c.polygon([(0, c.h * 0.72), (c.w * 0.35, c.h * 0.62), (c.w * 0.72, c.h * 0.66), (c.w, c.h * 0.70), (c.w, c.h), (0, c.h)], fill=WOOD, stroke=CREAM, width=4.0 * s)
    _draw_belfry(c, c.w * 0.66, c.h * 0.72, has_bell=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("लोहे का घंटा", c.w * 0.36, c.h * 0.44, size=56, color=CREAM, role="hi_serif", bold=True, alpha=ta, track_id="wc_hi", shadow=None)
    c.text("THE IRON BELL", c.w * 0.36, c.h * 0.53, size=28, color=RED, role="en_serif", bold=True, alpha=ta, track_id="wc_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.5)


def shot_molten_pour(c, lt, sd):
    s = c.scale
    draw_woodcut_sky(c, c.w * 0.50, c.h * 0.18, 42 * s, WOOD, CREAM, rays=18, carve_prog=1.0)
    c.rect(0, c.h * 0.72, c.w, c.h * 0.28, fill=WOOD, stroke=CREAM, width=3.0 * s)
    pour = eo(seg(lt, 0.3, 3.6))
    c.polygon([(c.w * 0.32, c.h * 0.22), (c.w * 0.46, c.h * 0.26), (c.w * 0.42, c.h * 0.38), (c.w * 0.30, c.h * 0.34)], fill=CREAM, stroke=WOOD, width=3.0 * s)
    c.line(c.w * 0.44, c.h * 0.32, c.w * 0.50, lerp(c.h * 0.34, c.h * 0.66, pour), color=RED, width=14.0 * s)
    c.polygon([(c.w * 0.43, c.h * 0.54), (c.w * 0.57, c.h * 0.54), (c.w * 0.62, c.h * 0.74), (c.w * 0.38, c.h * 0.74)], fill=CREAM, stroke=WOOD, width=4.0 * s)
    c.polygon([(c.w * 0.46, c.h * 0.58), (c.w * 0.54, c.h * 0.58), (c.w * 0.57, c.h * 0.71), (c.w * 0.43, c.h * 0.71)], fill=parse_color(RED, 0.25 + 0.65 * pour))
    fx.post_pass(c, "paper", t=5.0 + lt, grain=0.5)


def shot_split_crack(c, lt, sd):
    s = c.scale
    draw_woodcut_sky(c, c.w * 0.76, c.h * 0.24, 52 * s, WOOD, CREAM, rays=20, carve_prog=1.0)
    c.rect(0, c.h * 0.72, c.w, c.h * 0.28, fill=WOOD, stroke=CREAM, width=3.5 * s)
    _draw_belfry(c, c.w * 0.50, c.h * 0.73, has_bell=True, cracked=lt > 0.25)
    fx.post_pass(c, "paper", t=9.9 + lt, grain=0.5)


def shot_bell_rings(c, lt, sd):
    s = c.scale
    draw_woodcut_sky(c, c.w * 0.32, c.h * 0.28, 74 * s, WOOD, CREAM, rays=26, carve_prog=1.0)
    c.rect(0, c.h * 0.72, c.w, c.h * 0.28, fill=WOOD, stroke=CREAM, width=3.5 * s)
    for hx in (170 * s, 320 * s, 1460 * s):
        c.rect(hx, c.h * 0.63, 110 * s, 95 * s, fill=WOOD, stroke=CREAM, width=3.0 * s)
        c.polygon([(hx - 14 * s, c.h * 0.63), (hx + 55 * s, c.h * 0.56), (hx + 124 * s, c.h * 0.63)], fill=CREAM)
    _draw_belfry(c, c.w * 0.62, c.h * 0.72, has_bell=True, cracked=False, swing=lt * 6.5)
    for k in range(3):
        rr = ((lt * 160 + k * 70) % 240) * s
        c.circle(c.w * 0.62, c.h * 0.45, 70 * s + rr, stroke=parse_color(CREAM, 0.55), width=2.4 * s)
    seal = eo(seg(lt, 0.35, 0.9))
    c.rect(c.w * 0.20, c.h * 0.20, 62 * s, 88 * s, fill=parse_color(RED, seal), stroke=CREAM, width=2.4 * s)
    c.text("नाद", c.w * 0.20 + 31 * s, c.h * 0.20 + 44 * s, size=26, color=CREAM, role="hi_serif", bold=True, alpha=seal, track_id="wc_seal", shadow=None)
    fx.post_pass(c, "paper", t=13.8 + lt, grain=0.5)


film.scene("empty_belfry", 5.0, shot_empty_belfry)
film.scene("molten_pour", 4.9, shot_molten_pour)
film.scene("split_crack", 3.9, shot_split_crack)
film.scene("bell_rings", 4.7, shot_bell_rings)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
