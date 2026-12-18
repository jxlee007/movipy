"""Scratchboard Long Take (खुरचनी लॉन्ग टेक) — Winter River: ink, paper, one red crane crown, unbroken camera glide."""
from __future__ import annotations

import math

from movipy import Film, clamp, eo, fx, lerp, seg
from movipy.canvas import parse_color

STYLE = "printed-long-take"
DUR = 18.5
INK = "#0D0D0D"
PAPER = "#F3EDE0"
RED = "#D4261E"

film = Film(title_hi="बर्फीली नदी", title_en="Thirty-Three Cranes", style=STYLE, dur=DUR, still_t=12.6)

film.cue(0.5, 4.4, "जनवरी की भोर: शून्य से बीस डिग्री नीचे, बिना जमे बहती नदी।", "January dawn at minus twenty: spring water steams unfrozen.")
film.cue(5.0, 9.5, "एक लाल शिखा जागती है — सन् 1952 में केवल 33 सारस बचे थे।", "One red crown wakes — in 1952 only thirty-three survived.")
film.cue(9.9, 14.0, "सफ़ेद पहाड़ों के पार पूरा झुंड एक साथ उड़ चला।", "The flock lifts in one unbroken sweep past snow-cut ridges.")
film.cue(14.4, 18.0, "गिनती 33 से बढ़कर 1,927 हुई — नया संरक्षण अंक मुहर।", "Count climbs from 33 to 1,927 — stamped Near Threatened.")

for k, p in enumerate(("C3", "G3", "A3", "E4", "D4", "C4")):
    film.note(0.5 + k * 0.85, "koto", p, dur=1.1, vel=0.68, pan=-0.2)
for k, p in enumerate(("C3", "D3", "G3", "A3", "C4")):
    film.note(6.0 + k * 0.85, "flute", p, dur=0.95, vel=0.60, pan=0.15)
for k, p in enumerate(("C3", "G3", "C4", "G4")):
    film.note(11.4 + k * 1.1, "strings", p, dur=2.2, vel=0.52, pan=0.0)

film.hit("chisel_cut", at=0.6, d=0.22, gain=0.45)
film.hit("woodblock", at=5.4, pitch=1.15, gain=0.42)
film.hit("whoosh", at=10.9, d=0.65, gain=0.50)
film.hit("press_stamp", at=15.2, gain=0.52)


def _draw_scratchboard_pan(c, pan_x: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=INK)
    for row in range(28):
        yy = 28 * s + row * 18 * s
        w_line = (1.1 + (row / 28.0) * 3.8) * s
        c.line(0, yy, c.w, yy, color=parse_color(PAPER, 0.35 + 0.55 * (row / 28.0)), width=w_line)
    peaks = [(0.15, 0.38), (0.48, 0.30), (0.82, 0.36), (1.18, 0.31), (1.52, 0.37)]
    for px_norm, py_norm in peaks:
        px = px_norm * c.w - pan_x * 0.35
        py = py_norm * c.h
        c.polygon([(px - 320 * s, c.h * 0.58), (px, py), (px + 320 * s, c.h * 0.58)], fill=PAPER, stroke=INK, width=3.0 * s)
        for k in range(7):
            c.line(px + k * 22 * s, py + k * 14 * s, px + 140 * s + k * 18 * s, c.h * 0.58, color=INK, width=2.4 * s)
    c.rect(0, c.h * 0.58, c.w, c.h * 0.14, fill=INK)
    for r in range(8):
        ry = c.h * 0.60 + r * 14 * s
        seg_x = ((r * 270 - pan_x * 0.8) % (c.w + 220 * s)) - 110 * s
        c.line(seg_x, ry, seg_x + 170 * s, ry, color=PAPER, width=2.0 * s)
    c.rect(0, c.h * 0.72, c.w, c.h * 0.28, fill=PAPER, stroke=INK, width=3.5 * s)


def _draw_crane(c, x: float, y: float, flying: bool, flap: float) -> None:
    s = c.scale
    if not flying:
        c.line(x - 6 * s, y, x - 6 * s, y - 52 * s, color=INK, width=3.0 * s)
        c.line(x + 8 * s, y, x + 8 * s, y - 52 * s, color=INK, width=3.0 * s)
        c.ellipse(x, y - 62 * s, 32 * s, 18 * s, fill=PAPER, stroke=INK, width=3.2 * s)
        c.polyline([(x + 18 * s, y - 68 * s), (x + 26 * s, y - 108 * s), (x + 36 * s, y - 114 * s)], color=INK, width=5.0 * s)
        c.circle(x + 28 * s, y - 116 * s, 5.5 * s, fill=RED)
        c.line(x + 36 * s, y - 114 * s, x + 58 * s, y - 112 * s, color=INK, width=2.8 * s)
    else:
        wy = math.sin(flap) * 44 * s
        c.polygon([(x - 28 * s, y), (x + 22 * s, y - 10 * s), (x - 4 * s, y - 58 * s + wy)], fill=PAPER, stroke=INK, width=3.2 * s)
        c.ellipse(x, y, 36 * s, 12 * s, fill=PAPER, stroke=INK, width=3.0 * s)
        c.line(x + 26 * s, y - 2 * s, x + 64 * s, y - 6 * s, color=INK, width=4.5 * s)
        c.circle(x + 56 * s, y - 8 * s, 6.0 * s, fill=RED)
        c.line(x - 26 * s, y + 2 * s, x - 72 * s, y + 8 * s, color=INK, width=3.0 * s)


def shot_unbroken_take(c, lt, sd):
    s = c.scale
    pan = lerp(0.0, c.w * 0.92, clamp(lt / sd))
    _draw_scratchboard_pan(c, pan)
    if lt < 4.9:
        ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, 4.5, 4.7))
        c.text("बर्फीली नदी", c.w * 0.50, c.h * 0.24, size=56, color=PAPER, role="hi_serif", bold=True, alpha=ta, track_id="slt_hi", shadow=None)
        c.text("THIRTY-THREE CRANES", c.w * 0.50, c.h * 0.32, size=26, color=RED, role="en_serif", bold=True, alpha=ta, track_id="slt_en", shadow=None)
    for b in range(5):
        bx = 260 * s + b * 480 * s - pan * 1.15
        if -80 * s < bx < c.w + 80 * s:
            c.rect(bx, c.h * 0.16, 22 * s, c.h * 0.60, fill=PAPER, stroke=INK, width=3.0 * s)
    lift = eo(seg(lt, 8.8, 12.2))
    for i in range(4):
        cx = lerp(c.w * 0.36 + i * 95 * s, c.w * 0.28 + i * 115 * s, lift)
        cy = lerp(c.h * 0.68, c.h * 0.30 + (i % 2) * 34 * s, lift)
        _draw_crane(c, cx, cy, flying=lt > 9.4, flap=lt * 9.5 + i * 0.9)
    if lt > 13.8:
        u = eo(seg(lt, 13.8, 14.8))
        bx = lerp(c.w + 180 * s, c.w * 0.72, u)
        by = c.h * 0.48
        c.rect(bx - 165 * s, by - 110 * s, 330 * s, 210 * s, fill=PAPER, stroke=INK, width=4.0 * s)
        c.text("1952: 33", bx, by - 46 * s, size=28, color=INK, role="mono", bold=True, track_id="board_52", shadow=None)
        c.text("2025: 1,927", bx, by + 4 * s, size=34, color=INK, role="mono", bold=True, track_id="board_25", shadow=None)
        c.rect(bx - 120 * s, by + 38 * s, 240 * s, 40 * s, fill=RED)
        c.text("NEAR THREATENED", bx, by + 58 * s, size=18, color=PAPER, role="mono", bold=True, track_id="board_tag", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.38)


film.scene("unbroken_take", DUR, shot_unbroken_take)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
