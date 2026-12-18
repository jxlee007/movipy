"""Copperplate Engraving (ताम्रपत्र नक़्क़ाशी) — Plate VII Apis Mellifera: burin cut, 3 roundels, honey wash."""
from __future__ import annotations

import math

from movipy import Film, eo, fx, lerp, seg
from movipy.canvas import parse_color
from movipy.engines.print_type import draw_engraving_plate, draw_hatch_band

STYLE = "engraving"
DUR = 18.5
PAPER = "#F6F0E3"
INK = "#1E1A16"
COPPER = "#B66E3C"
AMBER = "#D99326"

film = Film(title_hi="मधुमक्खी पट्ट", title_en="Plate VII: Apis Mellifera", style=STYLE, dur=DUR, still_t=12.4)

film.cue(0.5, 4.4, "ताँबे की पट्टिका पर ब्यूरिन से पहली रेखा खुदी।", "A sharp steel burin cuts the first curl into copper.")
film.cue(5.0, 9.4, "प्लेट VII: 'एपिस मेलिफेरा' — शहद की मक्खी का अंकन।", "Plate VII: Apis mellifera emerges in fine cross-hatching.")
film.cue(9.8, 14.1, "तीन आवर्धक गोलक: नेत्र, पंख हुक और पराग की टोकरी।", "Three detail roundels: eye facets, wing hooks, pollen basket.")
film.cue(14.5, 18.0, "सुनहरे रंग की परत के साथ संग्रहालय की अंतिम छपाई।", "Hand-laid honey wash completes the natural history plate.")

for k, p in enumerate(("G3", "B3", "D4", "G4", "F#4", "D4", "B3", "G3")):
    film.note(0.4 + k * 0.56, "harp", p, dur=0.7, vel=0.68, pan=-0.15 + k * 0.04)
for k, p in enumerate(("G3", "D4", "G4", "B4", "A4", "F#4")):
    film.note(5.2 + k * 0.72, "strings", p, dur=0.9, vel=0.55, pan=0.1)
for k, p in enumerate(("G4", "B4", "D5", "G5")):
    film.note(14.6 + k * 0.65, "bell", p, dur=1.4, vel=0.65, pan=0.0)

film.hit("chisel_cut", at=0.6, d=0.20, gain=0.52)
film.hit("brush", at=5.0, d=0.35, gain=0.42)
film.hit("bell_chime", at=9.9, f0=784.0, d=1.1, gain=0.35)
film.hit("bell_chime", at=14.6, f0=1046.5, d=1.4, gain=0.40)


def _draw_bee(c, cx: float, cy: float, wash_alpha: float = 0.0, wing_prog: float = 1.0) -> None:
    s = c.scale
    if wing_prog > 0.05:
        for side in (-1, 1):
            pts = [(cx + side * 12 * s, cy - 26 * s), (cx + side * 158 * s * wing_prog, cy - 110 * s * wing_prog), (cx + side * 176 * s * wing_prog, cy - 38 * s * wing_prog), (cx + side * 78 * s * wing_prog, cy + 10 * s)]
            c.polygon(pts, fill=parse_color("#EFE6D3", 0.72), stroke=INK, width=2.2 * s)
            c.line(cx + side * 18 * s, cy - 24 * s, cx + side * 140 * s * wing_prog, cy - 68 * s * wing_prog, color=parse_color(INK, 0.5), width=1.4 * s)
    for side in (-1, 1):
        for ly, dy in ((-32, -55), (4, 8), (42, 74)):
            c.polyline([(cx + side * 26 * s, cy + ly * s), (cx + side * 78 * s, cy + (ly + dy * 0.4) * s), (cx + side * 108 * s, cy + (ly + dy) * s)], color=INK, width=2.4 * s)
    c.ellipse(cx, cy + 74 * s, 44 * s, 68 * s, fill=parse_color(AMBER, 0.75 * wash_alpha) if wash_alpha > 0.01 else PAPER, stroke=INK, width=2.8 * s)
    for sy in (42, 66, 90, 114):
        draw_hatch_band(c, cx - 34 * s, cy + sy * s, cx + 34 * s, cy + (sy + 14) * s, step=6.0, color=INK, alpha=0.82, cross=True)
    c.ellipse(cx, cy - 18 * s, 38 * s, 34 * s, fill=parse_color("#684828", 0.55 * wash_alpha) if wash_alpha > 0.01 else PAPER, stroke=INK, width=2.8 * s)
    draw_hatch_band(c, cx - 28 * s, cy - 42 * s, cx + 28 * s, cy + 6 * s, step=5.5, color=INK, alpha=0.72, cross=True)
    c.ellipse(cx, cy - 68 * s, 26 * s, 20 * s, fill=INK)
    for side in (-1, 1):
        c.polyline([(cx + side * 10 * s, cy - 82 * s), (cx + side * 28 * s, cy - 118 * s), (cx + side * 48 * s, cy - 126 * s)], color=INK, width=2.2 * s)


def shot_burin_copper(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#4D2D1B")
    c.rect(40 * s, 34 * s, c.w - 80 * s, c.h - 68 * s, stroke=parse_color("#E4A878", 0.45), width=2.0 * s)
    cut = eo(seg(lt, 0.2, 3.6))
    bx = lerp(c.w * 0.22, c.w * 0.68, cut)
    by = c.h * 0.64 - math.sin(cut * math.pi) * 90 * s
    c.polyline([(c.w * 0.22, c.h * 0.64), (lerp(c.w * 0.22, bx, 0.5), c.h * 0.55), (bx, by)], color="#F6E9D2", width=3.5 * s)
    c.polygon([(bx, by), (bx - 24 * s, by - 98 * s), (bx - 4 * s, by - 112 * s), (bx + 14 * s, by - 10 * s)], fill="#C5C9CE", stroke="#1F1B17", width=2.4 * s)
    c.circle(bx + 12 * s, by - 14 * s, 14 * s, stroke="#E4A878", width=2.6 * s)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("मधुमक्खी पट्ट", c.w * 0.50, c.h * 0.26, size=54, color="#F6EFE1", role="hi_serif", bold=True, alpha=ta, track_id="eng_hi", shadow=None)
    c.text("PLATE VII · APIS MELLIFERA", c.w * 0.50, c.h * 0.35, size=26, color="#E4A878", role="en_serif", bold=True, alpha=ta, track_id="eng_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.35)


def shot_specimen_plate(c, lt, sd):
    s = c.scale
    draw_engraving_plate(c, paper=PAPER, ink=INK)
    c.text("PLATE VII · NAT. HIST. COLLECTION", c.w * 0.50, 74 * s, size=22, color=INK, role="en_serif", bold=True, track_id="plate_hdr", shadow=None)
    _draw_bee(c, c.w * 0.50, c.h * 0.45, wash_alpha=0.0, wing_prog=eo(seg(lt, 0.2, 2.5)))
    c.text("Apis mellifera (del. & sculp.)", c.w * 0.50, c.h * 0.74, size=28, color=INK, role="en_serif", track_id="latin_sub", shadow=None)
    fx.post_pass(c, "paper", t=4.9 + lt, grain=0.35)


def shot_three_roundels(c, lt, sd):
    s = c.scale
    draw_engraving_plate(c, paper=PAPER, ink=INK)
    c.text("PLATE VII · ANATOMICAL DETAILS", c.w * 0.50, 74 * s, size=22, color=INK, role="en_serif", bold=True, track_id="plate_dtl", shadow=None)
    _draw_bee(c, c.w * 0.50, c.h * 0.46, wash_alpha=0.25, wing_prog=1.0)
    specs = [(c.w * 0.22, c.h * 0.30, "1", "EYE FACETS", 0.2), (c.w * 0.78, c.h * 0.30, "2", "WING HOOKS", 0.9), (c.w * 0.22, c.h * 0.62, "3", "POLLEN BASKET", 1.6)]
    for rx, ry, num, lbl, t0 in specs:
        u = eo(seg(lt, t0, t0 + 0.7))
        if u <= 0.05:
            continue
        c.circle(rx, ry, 76 * s * u, fill=PAPER, stroke=INK, width=2.8 * s)
        c.circle(rx, ry, 66 * s * u, stroke=parse_color(INK, 0.45), width=1.2 * s)
        draw_hatch_band(c, rx - 42 * s, ry - 32 * s, rx + 42 * s, ry + 32 * s, step=7.0, color=INK, alpha=0.45 * u, cross=(num == "1"))
        c.circle(rx - 52 * s, ry - 52 * s, 16 * s, fill=INK)
        c.text(num, rx - 52 * s, ry - 52 * s, size=18, color=PAPER, role="mono", bold=True, alpha=u, track_id=f"rnd_n_{num}", shadow=None)
        c.text(lbl, rx, ry + 96 * s, size=18, color=INK, role="en_serif", bold=True, alpha=u, track_id=f"rnd_l_{num}", shadow=None)
    fx.post_pass(c, "paper", t=9.7 + lt, grain=0.35)


def shot_hand_wash(c, lt, sd):
    draw_engraving_plate(c, paper=PAPER, ink=INK)
    wash = eo(seg(lt, 0.1, 1.8))
    _draw_bee(c, c.w * 0.50, c.h * 0.45, wash_alpha=wash, wing_prog=1.0)
    c.text("APIS MELLIFERA · GALLERIA IV", c.w * 0.50, c.h * 0.74, size=26, color=COPPER, role="en_serif", bold=True, alpha=0.6 + 0.4 * wash, track_id="final_plate", shadow=None)
    fx.post_pass(c, "paper", t=14.3 + lt, grain=0.35)


film.scene("burin_copper", 4.9, shot_burin_copper)
film.scene("specimen_plate", 4.8, shot_specimen_plate)
film.scene("three_roundels", 4.6, shot_three_roundels)
film.scene("hand_wash", 4.2, shot_hand_wash)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
