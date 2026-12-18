"""Neon Tubes — Arcade Owl 2 AM (rainy night fascia boards, bent glass cylinders & electrodes, puddle reflections)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.film_light import draw_neon_tube

STYLE = "neon-tubes"

film = Film(
    title_hi="रात 2 बजे · नीयन उल्लू",
    title_en="ARCADE OWL · 2 AM NEON",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "बरसात की रात में गहरे नीले बोर्ड पर नीयन उल्लू की गुलाबी आँख जल उठती है।", "Rainy night street: electrodes strike a turquoise owl and pink eye alive.")
film.cue(4.8, 9.2, "घड़ी की आर्गन सुई और तीर चेज़र ताल पर आगे चमकते हैं — और उल्लू कूदता है!", "Frame-switched neon owl hops across ticking argon clock and chasing arrows.")
film.cue(9.6, 13.8, "आधे बुझे बेकरी साइन पर उतरकर उल्लू एम्बर चाँद फिर से जगा देता है!", "Landing on the flickering bakery fascia strikes the amber crescent bright.")
film.cue(14.2, 18.2, "दुकानें बंद होती हैं — सिर्फ़ गीले पोखर में उल्लू का प्रतिबिंब चमकता रहता है।", "Street goes dark sign by sign — one owl remains doubled in a rain puddle.")

# City pop / electronic synth groove @ 120 BPM (0.5s per beat) + transformer strikes
_citypop = [53, 57, 60, 65, 62, 60, 57, 55]
for i in range(44):
    t0 = i * 0.42
    if 13.8 <= t0 <= 14.3:
        continue  # Quiet bar before closing puddle reflection
    p = _citypop[i % len(_citypop)]
    film.note(t0, "pulse", p + 12, dur=0.18, vel=0.38, pan=0.2 if i % 2 else -0.2)
    if i % 2 == 0:
        film.note(t0, "sub", p - 12, dur=0.32, vel=0.46)

for ts in (0.4, 4.9, 9.7, 14.4):
    film.hit("tube_strike", at=ts, gain=0.58)
film.hit("rain_drop", at=15.6, gain=0.45)


def _draw_neon_owl(c, cx: float, cy: float, pose: int, lit: bool = True, scale_k: float = 1.0) -> None:
    s = c.scale * scale_k
    dy = -26 * s if (pose % 2 == 1) else 0.0
    body = [
        (cx - 34 * s, cy - 38 * s + dy),
        (cx - 42 * s, cy - 6 * s + dy),
        (cx - 24 * s, cy + 38 * s + dy),
        (cx + 24 * s, cy + 38 * s + dy),
        (cx + 42 * s, cy - 6 * s + dy),
        (cx + 34 * s, cy - 38 * s + dy),
        (cx + 14 * s, cy - 26 * s + dy),
        (cx - 14 * s, cy - 26 * s + dy),
    ]
    draw_neon_tube(c, body, "#1FF2D9", lit=lit, width=6.5 * scale_k, closed=True)
    # Pink neon eyes (#FF3D9E)
    draw_neon_tube(c, [(cx - 22 * s, cy - 12 * s + dy), (cx - 10 * s, cy - 12 * s + dy)], "#FF3D9E", lit=lit, width=5.5 * scale_k, electrodes=False)
    draw_neon_tube(c, [(cx + 10 * s, cy - 12 * s + dy), (cx + 22 * s, cy - 12 * s + dy)], "#FF3D9E", lit=lit, width=5.5 * scale_k, electrodes=False)


def _draw_street_stage(c, t: float, owl_x: float, owl_y: float, moon_lit: bool, all_signs: bool) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#090C12")
    # Three distinct painted fascia boards with brick/plaster dividers
    c.rect(c.w * 0.06, c.h * 0.14, c.w * 0.27, c.h * 0.38, fill="#0A1626", stroke="#1B2A3E", width=3 * s)  # Navy Arcade board
    c.rect(c.w * 0.36, c.h * 0.14, c.w * 0.27, c.h * 0.38, fill="#1A0A24", stroke="#311742", width=3 * s)  # Aubergine Arrow/Clock board
    c.rect(c.w * 0.66, c.h * 0.14, c.w * 0.28, c.h * 0.38, fill="#2A0B0D", stroke="#47171B", width=3 * s)  # Oxblood Bakery board
    # Wet asphalt + puddle below wall base
    c.rect(0, c.h * 0.64, c.w, c.h * 0.36, fill="#0D1119")
    c.ellipse(c.w * 0.50, c.h * 0.74, c.w * 0.42, 44 * s, fill="#111A28", stroke=(45, 75, 105, 95), width=2 * s)
    # Sign 1: Arcade chevron + clock in Argon Blue
    draw_neon_tube(c, [(c.w * 0.10, c.h * 0.24), (c.w * 0.28, c.h * 0.24)], "#3D75FF", lit=all_signs, width=6.0)
    # Sign 2: Chasing arrow segments
    chase_idx = int(t * 6.0) % 3
    for k in range(3):
        x0 = c.w * (0.40 + k * 0.06)
        draw_neon_tube(c, [(x0, c.h * 0.32), (x0 + 28 * s, c.h * 0.32)], "#3D75FF", lit=all_signs and (k <= chase_idx), width=6.0, electrodes=False)
    # Sign 3: Bakery crescent moon in warm Amber
    moon_pts = [(c.w * 0.78 + math.cos(a) * 58 * s, c.h * 0.32 + math.sin(a) * 58 * s) for a in (-1.2, -0.5, 0.2, 0.9, 1.5)]
    draw_neon_tube(c, moon_pts, "#FFB547", lit=moon_lit, width=7.5)
    # Falling rain streaks
    for r in range(18):
        rx = c.w * ((r * 0.07 + t * 0.12) % 0.96)
        ry = c.h * ((t * 0.8 + r * 0.17) % 0.68)
        c.line(rx, ry, rx - 8 * s, ry + 26 * s, color=(140, 210, 255, 55), width=1.4 * s)
    # Character (frame-switched owl) + puddle mirrored reflection!
    _draw_neon_owl(c, owl_x, owl_y, pose=int(t * 4.0), lit=True)
    # Wet puddle reflection (upside down translucent wash)
    c.ellipse(owl_x, c.h * 0.74, 52 * s, 14 * s, fill=parse_color("#1FF2D9", 0.22))
    c.ellipse(owl_x, c.h * 0.74, 24 * s, 7 * s, fill=parse_color("#FF3D9E", 0.28))


def scene_strike(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_street_stage(c, lt, c.w * 0.20, c.h * 0.38, moon_lit=False, all_signs=True)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.rect(c.w * 0.34, c.h * 0.04, c.w * 0.32, 92 * s, fill=(10, 16, 28, int(235 * ta)), stroke=(31, 242, 217, int(235 * ta)), width=2.2 * s, radius=10 * s)
        c.text("रात 2 बजे · नीयन उल्लू", c.w * 0.50, c.h * 0.072, size=28, color="#F4FCFF", role="hi_sans", bold=True, alpha=ta, track_id="nt_hi")
        c.text("ARCADE OWL · 2 AM", c.w * 0.50, c.h * 0.112, size=16, color="#1FF2D9", role="mono", bold=True, alpha=ta, track_id="nt_en")


def scene_hop(c, lt: float, sd: float) -> None:
    step = math.floor(lt * 2.0) / 2.0
    ox = c.w * (0.20 + 0.30 * min(1.0, step / 3.0))
    _draw_street_stage(c, lt + 4.5, ox, c.h * 0.36, moon_lit=False, all_signs=True)


def scene_bakery(c, lt: float, sd: float) -> None:
    ox = c.w * 0.72
    _draw_street_stage(c, lt + 9.0, ox, c.h * 0.36, moon_lit=(lt > 0.4), all_signs=True)


def scene_puddle(c, lt: float, sd: float) -> None:
    _draw_street_stage(c, lt + 13.5, c.w * 0.50, c.h * 0.38, moon_lit=False, all_signs=False)


film.scene("strike", 4.5, scene_strike)
film.scene("hop", 4.5, scene_hop)
film.scene("bakery", 4.5, scene_bakery)
film.scene("puddle", 5.0, scene_puddle)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
