"""Silhouette Rhythm (छायांकन ताल) — Half a Beat Late: black silhouettes, sunset bands, water freeze."""
from __future__ import annotations

import math

from movipy import Film, clamp, eo, lerp, seg
from movipy.canvas import parse_color
from movipy.engines.print_type import draw_sunset_gradient_bands

STYLE = "silhouette-rhythm"
DUR = 18.5
SIL = "#080308"
SUN = "#FFF5D8"

film = Film(title_hi="आधी ताल पीछे", title_en="Half a Beat Late", style=STYLE, dur=DUR, still_t=15.6)

film.cue(0.5, 4.4, "डूबते सूरज के सामने चार बड़े सारस एक ताल में सिर उठाते हैं।", "Five silhouettes flag on the beat while the smallest lags behind.")
film.cue(5.0, 9.4, "पूरी पाँत एक साथ उड़ी — नन्हा सारस पानी में लय खो बैठा।", "The flock launches on every half beat; the young bird falls.")
film.cue(9.8, 13.8, "जलतरंगों पर सूरज की चमक ने ताल का रास्ता फिर जगाया।", "Ripples along the water pulse on the beat toward the setting sun.")
film.cue(14.2, 18.0, "निर्णायक क्षण: पंख आसमान में थमे, केवल शाम का रंग बढ़ता गया!", "Signature freeze: droplets hang mid-air while only the sunset deepens!")

for k, p in enumerate(("D3", "F3", "A3", "D4", "C4", "A3")):
    film.note(0.4 + k * 0.65, "kalimba", p, dur=0.50, vel=0.72, pan=-0.1)
    film.note(5.0 + k * 0.65, "upright_bass", ("D2", "F2", "G2", "A2", "G2", "F2")[k], dur=0.55, vel=0.76, pan=0.0)
for k, p in enumerate(("F3", "A3", "C4", "F4")):
    film.note(14.4 + k * 0.65, "strings", p, dur=2.2, vel=0.58, pan=0.0)

for b in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
    film.hit("woodblock", at=b, pitch=0.95, gain=0.40)
film.hit("rain_drop", at=10.7, f0=980.0, gain=0.55)
film.hit("gong", at=14.5, f0=174.6, d=1.8, gain=0.58)


def _draw_bird(c, x: float, y: float, sc: float, head_flag: float, flying: bool, wing: float = 0.0) -> None:
    s = c.scale * sc
    if not flying:
        c.line(x - 4 * s, y, x - 4 * s, y + 72 * s, color=SIL, width=4.0 * s)
        c.line(x + 8 * s, y, x + 8 * s, y + 72 * s, color=SIL, width=4.0 * s)
        c.ellipse(x, y, 28 * s, 16 * s, fill=SIL)
        nx = x + 14 * s + head_flag * 14 * s
        ny = y - 62 * s + abs(head_flag) * 14 * s
        c.polyline([(x + 14 * s, y - 6 * s), (x + 20 * s, y - 36 * s), (nx, ny)], color=SIL, width=6.0 * s)
        c.circle(nx, ny, 9.0 * s, fill=SIL)
        c.polygon([(nx + 6 * s, ny - 3 * s), (nx + 24 * s, ny + 4 * s), (nx + 6 * s, ny + 5 * s)], fill=SIL)
    else:
        wy = -abs(math.sin(wing)) * 62 * s
        c.polygon([(x - 20 * s, y), (x + 24 * s, y - 6 * s), (x - 16 * s, y + wy), (x - 42 * s, y - 16 * s)], fill=SIL)
        c.ellipse(x, y, 34 * s, 12 * s, fill=SIL)
        c.line(x + 22 * s, y, x + 68 * s, y - 6 * s, color=SIL, width=5.5 * s)
        c.line(x - 24 * s, y + 2 * s, x - 74 * s, y + 6 * s, color=SIL, width=4.0 * s)


def shot_unison_flag(c, lt, sd):
    s = c.scale
    horiz_y, _ = draw_sunset_gradient_bands(c, 0.08 + 0.08 * (lt / sd))
    c.circle(c.w * 0.50, horiz_y - 110 * s, 195 * s, fill=SUN)
    beat_pos = (lt * 2.0) % 1.0
    adult_flag = 1.0 if beat_pos < 0.35 else 0.0
    for i in range(4):
        _draw_bird(c, c.w * 0.30 + i * 138 * s, horiz_y - 72 * s, 1.05, adult_flag, False)
    chick_flag = 1.0 if ((lt * 2.0 + 0.5) % 1.0) < 0.35 else -0.4
    _draw_bird(c, c.w * 0.16, horiz_y - 46 * s - max(0.0, chick_flag) * 28 * s, 0.72, chick_flag, False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("आधी ताल पीछे", c.w * 0.50, c.h * 0.18, size=54, color=SIL, role="hi_sans", bold=True, alpha=ta, track_id="sr_hi", shadow=None)
    c.text("HALF A BEAT LATE", c.w * 0.50, c.h * 0.26, size=26, color=SIL, role="en_sans", bold=True, alpha=ta, track_id="sr_en", shadow=None)


def shot_cascade_takeoff(c, lt, sd):
    s = c.scale
    horiz_y, _ = draw_sunset_gradient_bands(c, 0.32 + 0.20 * (lt / sd))
    c.circle(c.w * 0.62, horiz_y - 82 * s, 175 * s, fill=SUN)
    for i in range(5):
        rise = eo(seg(lt, i * 0.45, i * 0.45 + 2.2))
        fx_p = lerp(c.w * 0.18 + i * 70 * s, c.w * 0.38 + i * 115 * s, rise)
        fy_p = lerp(horiz_y - 68 * s, c.h * 0.22 + (4 - i) * 32 * s, rise)
        _draw_bird(c, fx_p, fy_p, 0.92, 0.0, flying=rise > 0.2, wing=lt * 10.0 + i)
    _draw_bird(c, c.w * 0.20, horiz_y - 26 * s, 0.72, -1.0, False)
    c.ellipse(c.w * 0.20, horiz_y + 4 * s, 46 * s, 12 * s, stroke=SUN, width=3.0 * s)


def shot_ripple_runway(c, lt, sd):
    s = c.scale
    horiz_y, _ = draw_sunset_gradient_bands(c, 0.55 + 0.15 * (lt / sd))
    c.circle(c.w * 0.74, horiz_y - 54 * s, 155 * s, fill=SUN)
    n_lit = int(eo(seg(lt, 0.6, 3.8)) * 7)
    for r in range(7):
        rx = lerp(c.w * 0.22, c.w * 0.74, r / 6.0)
        ry = lerp(horiz_y + 92 * s, horiz_y + 18 * s, r / 6.0)
        lit = r < n_lit
        c.ellipse(rx, ry, (46 - r * 4) * s, (14 - r * 1.4) * s, stroke=SUN if lit else parse_color("#FFB347", 0.35), width=3.2 * s if lit else 1.5 * s)
    run = eo(seg(lt, 1.4, 4.0))
    _draw_bird(c, lerp(c.w * 0.18, c.w * 0.58, run), horiz_y - 42 * s, 0.72, 1.0, flying=run > 0.65, wing=lt * 12.0)


def shot_sky_freeze(c, lt, sd):
    s = c.scale
    sky_p = lerp(0.68, 0.96, clamp(lt / sd))
    horiz_y, _ = draw_sunset_gradient_bands(c, sky_p)
    c.circle(c.w * 0.50, horiz_y - 68 * s, 215 * s, fill=SUN)
    cx = c.w * 0.44
    for dx, dy in ((-64, -18), (-40, -44), (-14, -56), (16, -54), (44, -40), (68, -16)):
        c.circle(cx + dx * s, horiz_y + dy * s, 5.5 * s, fill=SIL)
    c.ellipse(cx, horiz_y + 14 * s, 84 * s, 16 * s, stroke=SUN, width=3.5 * s)
    _draw_bird(c, cx, horiz_y - 108 * s, 1.05, 0.0, flying=True, wing=1.35)
    for k in range(5):
        _draw_bird(c, c.w * 0.56 + k * 78 * s, c.h * 0.30 + k * 14 * s, 0.72, 0.0, flying=True, wing=1.35)


film.scene("unison_flag", 4.9, shot_unison_flag)
film.scene("cascade_takeoff", 5.3, shot_cascade_takeoff)
film.scene("ripple_runway", 4.1, shot_ripple_runway)
film.scene("sky_freeze", 4.2, shot_sky_freeze)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
