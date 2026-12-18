"""Blueprint — The Wind-Pump Mill Patent Sheet (Prussian cyanotype, white line drafting, balloon callouts, revision breeze)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_blueprint_sheet, draw_gear

STYLE = "blueprint"

film = Film(
    title_hi="पवन-पंप पेंटेंट शीट",
    title_en="WIND-PUMP · PATENT 04",
    style=STYLE,
    dur=18.5,
    still_t=9.8,
)

film.cue(0.4, 4.4, "प्रशियन नीले ब्लूप्रिंट पर सफेद रेखाओं से पंप की रूपरेखा खिंचती है।", "Drafting lines trace the wind-pump frame on cyanotype paper.")
film.cue(4.8, 9.2, "गियर ट्रेन और पिस्टन क्रैंक के आयाम और नंबर गुब्बारे जुड़ते हैं।", "Center lines, gear ratios, and numbered part balloons lock in place.")
film.cue(9.6, 13.8, "विस्तार दृश्य: तीनों हिस्से अलग होकर क्रैंक की चाल दिखाते हैं।", "Exploded view separates rotor, cam shaft, and cylinder stroke.")
film.cue(14.2, 18.2, "संशोधन बादल सचमुच की हवा बन जाता है और पहिया घूमने लगता है।", "The revision cloud sparks a real draft — blades spin and lift water.")

# Precise drafting metronome + wooden marimba/kalimba blueprint rhythm
_notes = [57, 64, 69, 64, 60, 64, 67, 64]
for i in range(44):
    t0 = i * 0.42
    p = _notes[i % len(_notes)]
    film.note(t0, "kalimba", p, dur=0.22, vel=0.38, pan=-0.2 if i % 2 == 0 else 0.2)
    if i % 4 == 0:
        film.note(t0, "upright_bass", p - 24, dur=0.55, vel=0.44)

film.hit("pencil_scratch", at=0.8, gain=0.45)
film.hit("click", at=5.2, gain=0.55)
film.hit("click", at=9.8, gain=0.55)
film.hit("whoosh", at=14.6, gain=0.48)


def _draw_balloon(c, x: float, y: float, num: str, label: str, lx: float, ly: float) -> None:
    s = c.scale
    c.polyline([(lx, ly), (x, y)], color="#EAF3FF", width=1.8 * s)
    c.circle(lx, ly, 4 * s, fill="#EAF3FF")
    c.circle(x, y, 20 * s, fill="#0D2C58", stroke="#EAF3FF", width=2.2 * s)
    c.text(num, x, y, size=18, color="#FFFFFF", role="mono", bold=True, shadow=None, pass_check=True)
    c.text(label, x + 96 * s, y, size=16, color="#A8D4FF", role="mono", bold=True, shadow=None, pass_check=True)


def _draw_dim(c, x0: float, y0: float, x1: float, y1: float, text: str) -> None:
    s = c.scale
    c.line(x0, y0, x1, y1, color="#90C2FF", width=1.6 * s)
    c.line(x0, y0 - 10 * s, x0, y0 + 10 * s, color="#EAF3FF", width=1.8 * s)
    c.line(x1, y1 - 10 * s, x1, y1 + 10 * s, color="#EAF3FF", width=1.8 * s)
    c.rect((x0 + x1) * 0.5 - 46 * s, y0 - 14 * s, 92 * s, 28 * s, fill="#0D2C58")
    c.text(text, (x0 + x1) * 0.5, y0, size=16, color="#FFFFFF", role="mono", bold=True, shadow=None, pass_check=True)


def _draw_windmill_bp(c, cx: float, cy: float, explode: float, spin: float) -> None:
    s = c.scale
    ink = "#EAF3FF"
    # Centerline dashed axis
    for k in range(14):
        yy = cy - 170 * s + k * 24 * s
        c.line(cx, yy, cx, yy + 12 * s, color=(150, 200, 255, 160), width=1.5 * s)
    # Base pump housing
    by = cy + 64 * s + explode * 36 * s
    c.rect(cx - 56 * s, by, 112 * s, 84 * s, fill=(13, 44, 88, 220), stroke=ink, width=2.8 * s)
    c.rect(cx - 32 * s, by + 18 * s, 64 * s, 48 * s, stroke="#90C2FF", width=1.6 * s)
    # Cam gear in center
    draw_gear(c, cx, cy, 48 * s, 10, spin * 0.6, fill="#0D2C58", stroke=ink, hole_r=14 * s)
    # Rotor hub & 4 orthographic turbine blades (left exploded)
    rx = cx - explode * 135 * s
    ry = cy - 92 * s - explode * 16 * s
    c.circle(rx, ry, 24 * s, fill="#0D2C58", stroke=ink, width=2.6 * s)
    for b in range(4):
        ang = spin + b * math.pi * 0.5
        bx = rx + math.cos(ang) * 98 * s
        b_y = ry + math.sin(ang) * 98 * s
        c.line(rx, ry, bx, b_y, color=ink, width=2.4 * s)
        px = -math.sin(ang) * 18 * s
        py = math.cos(ang) * 18 * s
        c.polygon([(rx + math.cos(ang) * 28 * s, ry + math.sin(ang) * 28 * s), (bx + px, b_y + py), (bx, b_y)], stroke=ink, width=2.0 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_blueprint_sheet(c, "SHEET 01 · FIG 1")
    _draw_windmill_bp(c, c.w * 0.50, c.h * 0.48, explode=0.0, spin=0.2)
    _draw_dim(c, c.w * 0.36, c.h * 0.72, c.w * 0.64, c.h * 0.72, "420 MM")
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.06, c.h * 0.08, c.w * 0.40, 112 * s, fill=(9, 32, 68, int(235 * ta)), stroke=(234, 243, 255, int(245 * ta)), width=2.2 * s)
    c.text("पवन-पंप पेंटेंट शीट", c.w * 0.26, c.h * 0.122, size=36, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="bp_hi")
    c.text("WIND-PUMP · PATENT 04", c.w * 0.26, c.h * 0.172, size=19, color="#A8D4FF", role="mono", bold=True, alpha=ta, shadow=None, track_id="bp_en")


def scene_balloons(c, lt: float, sd: float) -> None:
    draw_blueprint_sheet(c, "SHEET 02 · SPECS")
    _draw_windmill_bp(c, c.w * 0.46, c.h * 0.48, explode=0.15, spin=0.4)
    _draw_balloon(c, c.w * 0.26, c.h * 0.28, "1", "ROTOR", c.w * 0.42, c.h * 0.37)
    _draw_balloon(c, c.w * 0.66, c.h * 0.42, "2", "CAM GEAR", c.w * 0.49, c.h * 0.48)
    _draw_balloon(c, c.w * 0.66, c.h * 0.62, "3", "CYLINDER", c.w * 0.50, c.h * 0.60)
    _draw_dim(c, c.w * 0.34, c.h * 0.72, c.w * 0.58, c.h * 0.72, "420 MM")


def scene_explode(c, lt: float, sd: float) -> None:
    draw_blueprint_sheet(c, "SHEET 03 · EXPLODE")
    u = eo(seg(lt, 0.1, 1.4))
    _draw_windmill_bp(c, c.w * 0.52, c.h * 0.46, explode=u, spin=lt * 1.6)
    _draw_balloon(c, c.w * 0.24, c.h * 0.26, "1", "TURBINE", c.w * 0.41, c.h * 0.35)
    _draw_balloon(c, c.w * 0.70, c.h * 0.44, "2", "10T DRIVE", c.w * 0.54, c.h * 0.46)
    _draw_dim(c, c.w * 0.32, c.h * 0.71, c.w * 0.68, c.h * 0.71, "STROKE 95 MM")


def scene_breeze(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_blueprint_sheet(c, "ACTIVE · REV 04")
    _draw_windmill_bp(c, c.w * 0.54, c.h * 0.48, explode=0.0, spin=lt * 3.4)
    # Revision cloud turns into real animated drafting airflow lines
    cx, cy = c.w * 0.22, c.h * 0.34
    for k in range(5):
        c.circle(cx + (k - 2) * 24 * s, cy - (k % 2) * 16 * s, 26 * s, fill="#0D2C58", stroke="#90C2FF", width=2.2 * s)
    for k in range(4):
        sx = c.w * 0.26 + ((lt * 220 + k * 90) % 280) * s
        sy = cy - 28 * s + k * 24 * s
        c.line(sx, sy, sx + 88 * s, sy, color="#FFFFFF", width=2.4 * s)


film.scene("open", 4.5, scene_open)
film.scene("balloons", 4.5, scene_balloons)
film.scene("explode", 4.5, scene_explode)
film.scene("breeze", 5.0, scene_breeze)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
