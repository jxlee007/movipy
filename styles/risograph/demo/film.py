"""Risograph Print (रिसोग्राफ़ प्रिंट) — Two-Drum Morning: 3 translucent spot inks, misregistration, and pigeon burst."""
from __future__ import annotations

import math

from movipy import Film, eo, fx, lerp, seg
from movipy.canvas import parse_color
from movipy.engines.print_type import draw_halftone_dots, draw_paper_stock, draw_registration_marks

STYLE = "risograph"
DUR = 18.5
BLUE = "#1D56B8"
YELLOW = "#F2B81C"
PINK = "#F03874"
PAPER = "#F5EFE1"

film = Film(title_hi="दो रंग सुबह", title_en="Two-Drum Morning", style=STYLE, dur=DUR, still_t=13.2)

film.cue(0.5, 4.4, "नीली स्याही में सोया हुआ रविवार शहर।", "A quiet Sunday street printed in blue ink alone.")
film.cue(5.2, 9.6, "बेकरी के पास पीला ड्रम मुड़ता है — बिना रुके क्रोसाँ!", "Past the bakery, the yellow drum locks in mid-glide.")
film.cue(10.0, 14.2, "पार्क में गुलाबी प्लेट चमकती है और कबूतर उड़ उठते हैं!", "Pink strikes the park — pigeons burst across every plate!")
film.cue(14.7, 18.0, "तीनों रंग नदी पर मिले, हर छाप कुछ अलग ही रही।", "Three plates meet by the river: never quite the same print.")

# Acoustic Sunday waltz score (music_box, upright_bass, nylon_guitar, clarinet) + 0.5s breath at 13.8-14.3
for k, p in enumerate(("D4", "F#4", "A4", "B4", "A4", "F#4")):
    film.note(0.4 + k * 0.72, "nylon_guitar", p, dur=0.7, vel=0.68, pan=-0.2)
for k, p in enumerate(("D3", "G3", "A3", "D3", "B2", "A2")):
    film.note(5.2 + k * 0.75, "upright_bass", p, dur=0.7, vel=0.72, pan=0.0)
    film.note(5.5 + k * 0.75, "clarinet", ("F#4", "B4", "C#5", "D5", "B4", "A4")[k], dur=0.65, vel=0.65, pan=0.25)
for k, p in enumerate(("D5", "E5", "F#5", "A5", "D6")):
    film.note(10.1 + k * 0.65, "music_box", p, dur=0.8, vel=0.75, pan=-0.25 + k * 0.1)
for k, p in enumerate(("D3", "A3", "F#4", "D5")):
    film.note(14.5 + k * 0.75, "pad", p, dur=2.2, vel=0.42, pan=0.0)

film.hit("bell_chime", at=0.6, f0=1180.0, d=0.9, gain=0.40)
film.hit("press_stamp", at=5.3, gain=0.55)
film.hit("press_stamp", at=10.1, gain=0.58)
film.hit("whoosh", at=12.2, d=0.45, gain=0.48)
film.hit("gong", at=14.5, f0=196.0, d=1.6, gain=0.42)


def _draw_cyclist(c, x: float, y: float, ped: float, has_bread: bool, pigeon: bool, pink_prog: float) -> None:
    s = c.scale
    for wx in (x - 42 * s, x + 42 * s):
        if pink_prog > 0.1:
            c.circle(wx + 4 * s, y + 3 * s, 26 * s, stroke=parse_color(PINK, 0.42 * pink_prog), width=4.5 * s)
        c.circle(wx, y, 26 * s, stroke=parse_color(BLUE, 0.92), width=4.5 * s)
        for k in range(6):
            a = ped + k * (math.pi / 3.0)
            c.line(wx, y, wx + math.cos(a) * 24 * s, y + math.sin(a) * 24 * s, color=parse_color(BLUE, 0.55), width=1.6 * s)
    c.polyline([(x - 42 * s, y), (x - 6 * s, y - 36 * s), (x + 30 * s, y - 36 * s), (x + 42 * s, y)], color=BLUE, width=4.5 * s)
    c.line(x - 6 * s, y - 36 * s, x + 2 * s, y, color=BLUE, width=4.5 * s)
    c.circle(x - 8 * s, y - 92 * s, 14 * s, fill=parse_color(BLUE, 0.88))
    c.circle(x - 3 * s, y - 94 * s, 5.5 * s, stroke=PAPER, width=2.0 * s)
    c.polygon([(x - 24 * s, y - 76 * s), (x + 4 * s, y - 76 * s), (x - 2 * s, y - 34 * s), (x - 20 * s, y - 34 * s)], fill=parse_color(BLUE, 0.85))
    c.line(x - 4 * s, y - 68 * s, x + 24 * s, y - 44 * s, color=BLUE, width=6.0 * s)
    if has_bread:
        c.polygon([(x + 22 * s, y - 56 * s), (x + 74 * s, y - 68 * s), (x + 78 * s, y - 52 * s), (x + 26 * s, y - 42 * s)], fill=parse_color(YELLOW, 0.90))
    if pigeon and pink_prog > 0.2:
        px, py = x + 56 * s, y - 72 * s
        c.circle(px, py, 11 * s, fill=parse_color(PINK, 0.86))
        c.circle(px + 9 * s, py - 10 * s, 6.5 * s, fill=parse_color(PINK, 0.90))
        c.polygon([(px + 14 * s, py - 11 * s), (px + 22 * s, py - 8 * s), (px + 14 * s, py - 6 * s)], fill=YELLOW)


def shot_blue_plate(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, PAPER, "#C4B9A2", seed=21)
    roll = eo(seg(lt, 0.1, 1.3))
    c.rect(0, c.h * 0.72, c.w * roll, c.h * 0.28, fill=parse_color(BLUE, 0.24))
    draw_halftone_dots(c, 0, c.h * 0.72, c.w * roll, c.h * 0.28, spacing=18, dot_r=3.2, color=BLUE, alpha=0.45)
    for k in range(5):
        bx = 160 * s + k * 340 * s - lt * 45 * s
        bh = (140 + (k % 3) * 55) * s
        if bx < c.w * roll:
            c.rect(bx, c.h * 0.72 - bh, 190 * s, bh, fill=parse_color(BLUE, 0.76))
    _draw_cyclist(c, lerp(c.w * 0.18, c.w * 0.42, seg(lt, 0.5, sd)), c.h * 0.72, lt * 6.0, False, False, 0.0)
    draw_registration_marks(c, BLUE, BLUE, 0.0, 0.0)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("दो रंग सुबह", c.w * 0.5, c.h * 0.22, size=58, color=BLUE, role="hi_sans", bold=True, alpha=ta, track_id="riso_hi", shadow=None)
    c.text("TWO-DRUM MORNING", c.w * 0.5, c.h * 0.30, size=30, color="#192136", role="en_sans", bold=True, alpha=ta, track_id="riso_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.45)


def shot_bakery_yellow(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, PAPER, "#C4B9A2", seed=22)
    ysweep = eo(seg(lt, 0.0, 0.7))
    c.circle(c.w * 0.78 + 5 * s, c.h * 0.24 - 4 * s, 94 * s * ysweep, fill=parse_color(YELLOW, 0.85))
    c.rect(0, c.h * 0.73, c.w, c.h * 0.27, fill=parse_color(BLUE, 0.24))
    bx = c.w * 0.56
    c.rect(bx, c.h * 0.28, 360 * s, c.h * 0.45, fill=parse_color(YELLOW, 0.78 * ysweep))
    c.rect(bx + 7 * s, c.h * 0.28 + 6 * s, 360 * s, c.h * 0.45, stroke=parse_color(BLUE, 0.8), width=3.0 * s)
    draw_halftone_dots(c, bx, c.h * 0.28, 360 * s, 120 * s, spacing=16, dot_r=3.4, color=BLUE, alpha=0.45)
    c.text("BOULANGERIE", bx + 180 * s, c.h * 0.36, size=26, color=BLUE, role="mono", bold=True, alpha=ysweep, track_id="bakery_sign", shadow=None)
    _draw_cyclist(c, lerp(c.w * 0.16, c.w * 0.78, seg(lt, 0.0, sd)), c.h * 0.73, lt * 7.5, lt > 2.0, False, 0.0)
    draw_registration_marks(c, BLUE, YELLOW, 4.5, 3.0)
    fx.post_pass(c, "paper", t=5.0 + lt, grain=0.45)


def shot_park_pink_burst(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, PAPER, "#C4B9A2", seed=23)
    pink_in = eo(seg(lt, 0.0, 0.45))
    c.circle(c.w * 0.74, c.h * 0.26, 130 * s, fill=parse_color(YELLOW, 0.85))
    c.circle(c.w * 0.70 + 6 * s, c.h * 0.29 + 5 * s, 118 * s * pink_in, fill=parse_color(PINK, 0.74))
    c.rect(0, c.h * 0.73, c.w, c.h * 0.27, fill=parse_color(BLUE, 0.28))
    draw_halftone_dots(c, 0, c.h * 0.73, c.w, c.h * 0.27, spacing=17, dot_r=3.3, color=PINK, alpha=0.45 * pink_in)
    for tx, tr in ((c.w * 0.18, 95 * s), (c.w * 0.34, 78 * s), (c.w * 0.86, 108 * s)):
        c.rect(tx - 10 * s, c.h * 0.56, 20 * s, c.h * 0.17, fill=BLUE)
        c.circle(tx - 5 * s, c.h * 0.50, tr, fill=parse_color(YELLOW, 0.84))
        c.circle(tx + 7 * s, c.h * 0.51, tr * 0.94, fill=parse_color(BLUE, 0.58))
    burst = eo(seg(lt, 1.5, 4.2))
    for k in range(9):
        px = lerp(c.w * 0.24 + (k % 3) * 38 * s, c.w * 0.12 + k * 145 * s, burst)
        py = lerp(c.h * 0.69, c.h * 0.18 + ((k * 47) % 160) * s, burst)
        wing = math.sin(lt * 16.0 + k) * 18 * s
        col = PINK if k % 2 == 0 else BLUE
        c.polygon([(px - 18 * s, py + wing), (px, py - 8 * s), (px + 18 * s, py + wing), (px, py + 6 * s)], fill=parse_color(col, 0.86))
    _draw_cyclist(c, lerp(c.w * 0.28, c.w * 0.66, seg(lt, 0.0, sd)), c.h * 0.73, lt * 8.0, True, True, pink_in)
    draw_registration_marks(c, BLUE, PINK, -4.0, 3.5)
    fx.post_pass(c, "paper", t=10.0 + lt, grain=0.45)


def shot_stacked_print_out(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#D5CCB8")
    pull = eo(seg(lt, 0.2, 1.8))
    for idx, ang_off in ((0, -28 * s), (1, 18 * s)):
        ox, oy = 110 * s + ang_off, 68 * s + idx * 14 * s
        c.rect(ox, oy, c.w - 220 * s, c.h - 160 * s, fill=PAPER, stroke="#9E9480", width=2.5 * s)
    pad_x = lerp(40 * s, 130 * s, pull)
    pad_y = lerp(30 * s, 85 * s, pull)
    pw, ph = c.w - 2 * pad_x, c.h - 2 * pad_y
    c.rect(pad_x + 8 * s, pad_y + 10 * s, pw, ph, fill=parse_color("#181512", 0.25))
    c.rect(pad_x, pad_y, pw, ph, fill=PAPER, stroke="#887F6D", width=2.5 * s)
    c.circle(c.w * 0.50, c.h * 0.34, 110 * s, fill=parse_color(YELLOW, 0.86))
    c.circle(c.w * 0.52, c.h * 0.36, 98 * s, fill=parse_color(PINK, 0.72))
    c.rect(pad_x + 24 * s, c.h * 0.54, pw - 48 * s, c.h * 0.22, fill=parse_color(BLUE, 0.75))
    c.circle(c.w * 0.50, c.h * 0.64, 48 * s, fill=parse_color(PINK, 0.68))
    _draw_cyclist(c, c.w * 0.42, c.h * 0.54, lt * 3.0, True, True, 1.0)
    c.text("EDITION 03 / 50 · SAME RIDE", c.w * 0.5, pad_y + ph - 42 * s, size=24, color=BLUE, role="mono", bold=True, alpha=pull, track_id="riso_edition", shadow=None)
    fx.post_pass(c, "paper", t=14.4 + lt, grain=0.4)


film.scene("blue_plate", 5.2, shot_blue_plate)
film.scene("bakery_yellow", 4.8, shot_bakery_yellow)
film.scene("park_pink_burst", 4.4, shot_park_pink_burst)
film.scene("stacked_print_out", 4.1, shot_stacked_print_out)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
