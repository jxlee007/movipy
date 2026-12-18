"""Bauhaus Shapes (बाउहाउस आकार) — Compound 128: matte construction grid, true-area geometric discs, Rule of 72."""
from __future__ import annotations

import math

from movipy import Film, eo, fx, lerp, seg
from movipy.engines.print_type import draw_bauhaus_grid

STYLE = "bauhaus-shapes"
DUR = 18.5
PAPER = "#F4F1EA"
GREEN = "#1E8A5B"
BLUE = "#2255A4"
AMBER = "#E09624"
CHARCOAL = "#181A1D"

film = Film(title_hi="चक्रवृद्धि १२८", title_en="Compound 128", style=STYLE, dur=DUR, still_t=12.0)

film.cue(0.5, 4.4, "एक हरा बिंदु हर दस साल में दोगुना होकर 128 गुना बन जाता है।", "One green dot doubles every decade: 1 becomes 128 in 70 years.")
film.cue(5.0, 9.5, "साधारण ब्याज केवल 6.02 — क्षेत्रफल की तुलना साफ़ दिखाती है।", "Without compounding, simple interest stops at just 6.02.")
film.cue(9.9, 13.9, "आख़िरी दस वर्षों का जोड़ पिछले साठ वर्षों से भी बड़ा है: 64 = 63 + 1।", "The final decade alone adds 64 — more than all 60 before it.")
film.cue(14.3, 18.0, "72 का नियम: 72 को ब्याज दर से भाग दें — दोगुने होने के वर्ष तैयार!", "Rule of 72: divide 72 by the rate on the grid for doubling time.")

for k, p in enumerate(("F3", "A3", "C4", "F4", "E4", "C4")):
    film.note(0.5 + k * 0.72, "kalimba", p, dur=0.65, vel=0.72, pan=-0.15)
    film.note(5.2 + k * 0.72, "pad", ("F3", "A3", "C4", "D4", "C4", "A3")[k], dur=0.75, vel=0.45, pan=0.15)
for k, p in enumerate(("F4", "A4", "C5", "F5")):
    film.note(14.4 + k * 0.68, "bell", p, dur=1.2, vel=0.70, pan=0.0)

film.hit("pop", at=0.6, gain=0.50)
film.hit("woodblock", at=5.2, pitch=1.1, gain=0.48)
film.hit("bell_chime", at=10.8, f0=587.3, d=1.1, gain=0.42)
film.hit("press_stamp", at=14.4, gain=0.48)


def shot_snowball_doubling(c, lt, sd):
    s = c.scale
    draw_bauhaus_grid(c)
    step = int(lerp(0, 7, eo(seg(lt, 0.2, 3.6))))
    val = 2 ** step
    r = 16.0 * s * math.sqrt(val)
    cx, cy = c.w * 0.34, c.h * 0.48
    c.circle(cx, cy, r, fill=GREEN)
    c.text(f"{val}x", cx, cy, size=34 if val < 16 else 54, color=PAPER, role="mono", bold=True, track_id="bh_val", pass_check=True, shadow=None)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("चक्रवृद्धि १२८", c.w * 0.72, c.h * 0.32, size=50, color=CHARCOAL, role="hi_sans", bold=True, alpha=ta, track_id="bh_hi", shadow=None)
    c.text("COMPOUND 128 · TRUE AREA", c.w * 0.72, c.h * 0.41, size=22, color=BLUE, role="mono", bold=True, alpha=ta, track_id="bh_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.22)


def shot_simple_vs_compound(c, lt, sd):
    s = c.scale
    draw_bauhaus_grid(c)
    grow = eo(seg(lt, 0.2, 1.8))
    sq_side = 36.0 * s * math.sqrt(6.02)
    r_big = 17.5 * s * math.sqrt(128) * grow
    c.rect(c.w * 0.24 - sq_side * 0.5, c.h * 0.48 - sq_side * 0.5, sq_side, sq_side, fill=BLUE)
    c.text("6.02 SIMPLE", c.w * 0.24, c.h * 0.64, size=22, color=BLUE, role="mono", bold=True, track_id="bh_simp", shadow=None)
    c.circle(c.w * 0.66, c.h * 0.46, r_big, fill=GREEN)
    c.text("128 COMPOUND", c.w * 0.66, c.h * 0.46, size=32, color=PAPER, role="mono", bold=True, alpha=grow, track_id="bh_comp", shadow=None)
    fx.post_pass(c, "paper", t=5.2 + lt, grain=0.22)


def shot_last_ten_years(c, lt, sd):
    s = c.scale
    draw_bauhaus_grid(c)
    cx, cy = c.w * 0.50, c.h * 0.46
    r = 188 * s
    c.circle(cx, cy, r, fill=AMBER)
    c.circle(cx, cy, r * 0.707, fill=GREEN)
    c.line(cx - r, cy - r, cx + r, cy - r, color=CHARCOAL, width=2.2 * s)
    c.line(cx - r, cy + r, cx + r, cy + r, color=CHARCOAL, width=2.2 * s)
    c.text("YEARS 0–60: 63", cx, cy, size=24, color=PAPER, role="mono", bold=True, track_id="bh_63", shadow=None)
    c.text("LAST 10 YRS: +64", cx, cy - r - 24 * s, size=24, color=CHARCOAL, role="mono", bold=True, track_id="bh_64", shadow=None)
    fx.post_pass(c, "paper", t=10.2 + lt, grain=0.22)


def shot_rule_of_72(c, lt, sd):
    s = c.scale
    draw_bauhaus_grid(c)
    u = eo(seg(lt, 0.1, 1.2))
    cy = c.h * 0.44
    c.text("72", c.w * 0.28, cy, size=106, color=GREEN, role="mono", bold=True, alpha=u, track_id="bh_72", shadow=None)
    c.polygon([(c.w * 0.39, cy - 30 * s), (c.w * 0.43, cy + 30 * s), (c.w * 0.37, cy + 30 * s)], fill=AMBER)
    c.text("7.2%", c.w * 0.51, cy, size=82, color=BLUE, role="mono", bold=True, alpha=u, track_id="bh_rate", shadow=None)
    c.text("= 10 YRS", c.w * 0.73, cy, size=68, color=CHARCOAL, role="mono", bold=True, alpha=u, track_id="bh_10y", shadow=None)
    fx.post_pass(c, "paper", t=14.3 + lt, grain=0.22)


film.scene("snowball_doubling", 5.2, shot_snowball_doubling)
film.scene("simple_vs_compound", 5.0, shot_simple_vs_compound)
film.scene("last_ten_years", 4.1, shot_last_ten_years)
film.scene("rule_of_72", 4.2, shot_rule_of_72)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
