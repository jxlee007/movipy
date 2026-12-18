"""Vintage Engraving Collage (पुरानी नक़्क़ाशी कोलाज) — The Inverted Stamp: torn sky, upside-down biplane, Slot 66."""
from __future__ import annotations

from movipy import Film, eo, fx, lerp, seg
from movipy.canvas import parse_color
from movipy.engines.print_type import draw_halftone_dots, draw_paper_stock, draw_torn_sheet

STYLE = "vintage-collage"
DUR = 18.5
TABLE = "#D9CEB8"
TEAL = "#2F6B7A"
MUSTARD = "#DBA02E"
RED = "#BD2B25"
INK = "#1E1B18"
CREAM = "#F6F0E3"

film = Film(title_hi="उल्टा टिकट", title_en="The Inverted Jenny", style=STYLE, dur=DUR, still_t=7.8)

film.cue(0.5, 4.4, "मई 1918: नीले दुपंख विमान वाला 24 सेंट का हवाई डाक टिकट।", "May 1918: a blue biplane framed inside a red 24-cent stamp.")
film.cue(5.0, 9.4, "पर एक शीट प्रेस में उल्टी चली गई — विमान सिर के बल छपा!", "One sheet fed upside down — every biplane printed inverted!")
film.cue(9.8, 14.0, "24 सेंट का टिकट 2023 में बीस लाख डॉलर से ऊपर बिका।", "One 24-cent stamp climbed past $2,006,000 by 2023.")
film.cue(14.4, 18.0, "पर नंबर 66 आज भी गायब है — उल्टा विमान बादलों में उड़ता रहा।", "Slot 66 stays empty as the inverted Jenny flies across the sun.")

for k, p in enumerate(("E3", "G3", "B3", "C4", "B3", "G3")):
    film.note(0.5 + k * 0.7, "banjo", p, dur=0.5, vel=0.68, pan=-0.15)
for k, p in enumerate(("E4", "G4", "B4", "E5", "D5", "B4")):
    film.note(5.5 + k * 0.65, "harp", p, dur=0.6, vel=0.68, pan=0.2)
for k, p in enumerate(("E3", "B3", "E4")):
    film.note(14.5 + k * 0.9, "pad", p, dur=2.2, vel=0.45, pan=0.0)

film.hit("snip", at=0.6, gain=0.50)
film.hit("press_stamp", at=5.5, gain=0.62)
film.hit("typewriter", at=10.0, pitch=1.1, gain=0.52)
film.hit("snip", at=14.5, gain=0.48)


def _draw_biplane(c, cx: float, cy: float, sc: float, inverted: bool = False) -> None:
    s = c.scale * sc
    inv = -1.0 if inverted else 1.0
    c.ellipse(cx, cy, 88 * s, 46 * s, fill=CREAM, stroke=parse_color(INK, 0.25), width=1.6 * s)
    c.rect(cx - 56 * s, cy - 8 * s, 112 * s, 16 * s, fill=TEAL, stroke=INK, width=2.4 * s)
    c.rect(cx - 42 * s, cy - 30 * s * inv, 84 * s, 10 * s, fill=TEAL, stroke=INK, width=2.0 * s)
    c.rect(cx - 34 * s, cy + 16 * s * inv, 68 * s, 9 * s, fill=TEAL, stroke=INK, width=2.0 * s)
    c.line(cx + 58 * s, cy - 24 * s, cx + 58 * s, cy + 24 * s, color=INK, width=2.6 * s)


def _draw_stamp_frame(c, cx: float, cy: float, w: float, h: float, inverted: bool) -> None:
    s = c.scale
    c.rect(cx - w * 0.5 + 7 * s, cy - h * 0.5 + 8 * s, w, h, fill=parse_color(INK, 0.25))
    c.rect(cx - w * 0.5, cy - h * 0.5, w, h, fill=CREAM, stroke=INK, width=2.0 * s)
    for k in range(11):
        px = (cx - w * 0.5) + k * (w / 10.0)
        c.circle(px, cy - h * 0.5, 5.5 * s, fill=TABLE)
        c.circle(px, cy + h * 0.5, 5.5 * s, fill=TABLE)
    c.rect(cx - w * 0.43, cy - h * 0.42, w * 0.86, h * 0.84, fill=RED, stroke=INK, width=2.4 * s)
    c.rect(cx - w * 0.34, cy - h * 0.28, w * 0.68, h * 0.54, fill="#EFE6D0", stroke=INK, width=2.0 * s)
    c.text("U.S. POSTAGE · 24¢", cx, cy - h * 0.35, size=20, color=CREAM, role="mono", bold=True, track_id="stamp_top", shadow=None)
    _draw_biplane(c, cx, cy - 4 * s, sc=1.05, inverted=inverted)


def shot_collage_sky(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, TABLE, "#B0A289", seed=51)
    draw_torn_sheet(c, [(60 * s, 50 * s), (c.w - 60 * s, 66 * s), (c.w - 80 * s, c.h * 0.62), (72 * s, c.h * 0.60)], TEAL)
    c.circle(c.w * 0.78, c.h * 0.24, 72 * s, fill=MUSTARD, stroke=CREAM, width=5.0 * s)
    draw_halftone_dots(c, 80 * s, c.h * 0.36, 460 * s, 210 * s, spacing=18, dot_r=3.0, color=INK, alpha=0.25)
    _draw_stamp_frame(c, c.w * 0.34, c.h * 0.46, 360 * s, 300 * s, inverted=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.54, c.h * 0.28, 430 * s, 165 * s, fill=CREAM, stroke=INK, width=3.0 * s)
    c.text("उल्टा टिकट", c.w * 0.54 + 215 * s, c.h * 0.28 + 56 * s, size=48, color=INK, role="hi_serif", bold=True, alpha=ta, track_id="col_hi", shadow=None)
    c.text("THE INVERTED JENNY", c.w * 0.54 + 215 * s, c.h * 0.28 + 118 * s, size=22, color=RED, role="mono", bold=True, alpha=ta, track_id="col_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.45)


def shot_press_flip(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, TABLE, "#B0A289", seed=52)
    draw_torn_sheet(c, [(80 * s, 64 * s), (c.w - 80 * s, 54 * s), (c.w - 70 * s, c.h * 0.68), (90 * s, c.h * 0.66)], "#2B5662")
    _draw_stamp_frame(c, c.w * 0.50, c.h * 0.44, 420 * s, 350 * s, inverted=lt > 0.6)
    tag_in = eo(seg(lt, 0.8, 1.4))
    if tag_in > 0.05:
        c.rect(c.w * 0.68, c.h * 0.18, 250 * s, 64 * s, fill=MUSTARD, stroke=CREAM, width=4.0 * s)
        c.text("UPSIDE DOWN!", c.w * 0.68 + 125 * s, c.h * 0.18 + 32 * s, size=22, color=INK, role="mono", bold=True, alpha=tag_in, track_id="inv_tag", shadow=None)
    fx.post_pass(c, "paper", t=4.9 + lt, grain=0.45)


def shot_engraved_data(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, TABLE, "#B0A289", seed=53)
    grow = eo(seg(lt, 0.2, 3.0))
    c.rect(240 * s, c.h * 0.58, 160 * s, 34 * s, fill=TEAL, stroke=CREAM, width=4.0 * s)
    c.text("1918: 24¢", 320 * s, c.h * 0.66, size=24, color=INK, role="mono", bold=True, track_id="val_1918", shadow=None)
    bh = lerp(34 * s, 380 * s, grow)
    c.rect(620 * s, c.h * 0.61 - bh, 240 * s, bh, fill=RED, stroke=CREAM, width=4.5 * s)
    draw_halftone_dots(c, 620 * s, c.h * 0.61 - bh, 240 * s, bh, spacing=15, dot_r=3.2, color=INK, alpha=0.35)
    c.text("2023: $2,006,000", 740 * s, c.h * 0.66, size=26, color=RED, role="mono", bold=True, track_id="val_2023", shadow=None)
    c.text("8,360,000 ×", 1040 * s, c.h * 0.38, size=48, color=INK, role="mono", bold=True, alpha=grow, track_id="val_mult", shadow=None)
    fx.post_pass(c, "paper", t=9.7 + lt, grain=0.45)


def shot_slot_66(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, TABLE, "#B0A289", seed=54)
    c.rect(180 * s, 80 * s, c.w - 360 * s, c.h * 0.64, fill=CREAM, stroke=INK, width=3.5 * s)
    for k in range(3):
        sx = 250 * s + k * 270 * s
        if k == 1:
            c.rect(sx, 180 * s, 210 * s, 260 * s, fill=TEAL, stroke=RED, width=4.0 * s)
            c.circle(sx + 150 * s, 235 * s, 34 * s, fill=MUSTARD)
            _draw_biplane(c, lerp(sx + 60 * s, sx + 150 * s, seg(lt, 0.3, sd)), 310 * s, sc=0.72, inverted=True)
            c.text("SLOT 66 · STOLEN", sx + 105 * s, 470 * s, size=18, color=RED, role="mono", bold=True, track_id="slot_66", shadow=None)
        else:
            c.rect(sx, 180 * s, 210 * s, 260 * s, fill=TABLE, stroke=INK, width=2.2 * s)
            c.text("SOLD", sx + 105 * s, 310 * s, size=24, color=INK, role="mono", bold=True, track_id=f"sold_{k}", shadow=None)
    fx.post_pass(c, "paper", t=14.3 + lt, grain=0.45)


film.scene("collage_sky", 4.9, shot_collage_sky)
film.scene("press_flip", 4.8, shot_press_flip)
film.scene("engraved_data", 4.6, shot_engraved_data)
film.scene("slot_66", 4.2, shot_slot_66)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
