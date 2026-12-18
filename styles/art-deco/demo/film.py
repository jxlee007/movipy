"""Art Deco (आर्ट डेको) — Starlight Midnight: black lacquer, gold keylines, chevron stairs, marquee bulbs."""
from __future__ import annotations

import math

from movipy import Film, eo, fx, lerp, seg
from movipy.canvas import parse_color
from movipy.engines.print_type import draw_deco_sunburst

STYLE = "art-deco"
DUR = 18.5
LACQUER = "#0A0908"
GOLD = "#D9AF3D"
IVORY = "#F8E9BE"
EMERALD = "#1D5E4C"
COBALT = "#1E3A6E"

film = Film(title_hi="आधी रात स्टारलाइट", title_en="Starlight Midnight", style=STYLE, dur=DUR, still_t=14.6)

film.cue(0.5, 4.4, "1930 की अंतिम रात — स्टारलाइट होटल के सुनहरे कपाट खुले।", "New Year's Eve 1930: twin gold doors part into the Starlight lobby.")
film.cue(5.0, 9.5, "लिफ़्ट बंद है! बेलबॉय पिप मुहरबंद स्वरलिपि लेकर दौड़ा।", "Elevator OUT OF ORDER! Bellboy Pip races the chevron stairs.")
film.cue(9.9, 13.6, "ठीक बारह बजे संगीत थमा — सन्नाटे में घड़ी की सुई मिली।", "At midnight the jazz halts in silence — the dial hits XII.")
film.cue(14.0, 18.0, "एक-एक कर बारह सुनहरे बल्ब दमकते ही पूरा होटल जगमगाया!", "Twelve golden marquee bulbs ignite one by one into full light!")

for k, p in enumerate(("G3", "B3", "D4", "E4", "G4", "F#4")):
    film.note(0.5 + k * 0.68, "clarinet", p, dur=0.55, vel=0.68, pan=-0.15)
    film.note(5.0 + k * 0.68, "brass", ("G3", "D4", "B4", "A4", "G4", "E4")[k], dur=0.50, vel=0.62, pan=0.2)
for k, p in enumerate(("G3", "B3", "D4", "G4")):
    film.note(13.8 + k * 0.72, "brass", p, dur=1.8, vel=0.72, pan=0.0)

film.hit("bell_chime", at=0.6, f0=784.0, d=1.2, gain=0.45)
film.hit("clack", at=5.1, pitch=1.1, gain=0.52)
film.hit("gong", at=12.2, f0=196.0, d=2.0, gain=0.62)
for k in range(6):
    film.hit("bell_chime", at=13.0 + k * 0.28, f0=880.0 + k * 90.0, d=0.45, gain=0.32)


def shot_deco_doors(c, lt, sd):
    s = c.scale
    draw_deco_sunburst(c, c.w * 0.50, c.h * 0.56, rays=18, gold=GOLD, bg=LACQUER, prog=eo(seg(lt, 0.0, 1.4)))
    open_u = eo(seg(lt, 0.2, 2.4))
    door_w = c.w * 0.45 * (1.0 - open_u * 0.68)
    c.rect(40 * s, 40 * s, door_w, c.h - 80 * s, fill=COBALT, stroke=GOLD, width=3.0 * s)
    c.rect(c.w - 40 * s - door_w, 40 * s, door_w, c.h - 80 * s, fill=COBALT, stroke=GOLD, width=3.0 * s)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("आधी रात स्टारलाइट", c.w * 0.50, c.h * 0.34, size=54, color=IVORY, role="hi_serif", bold=True, alpha=ta, track_id="deco_hi", shadow=None)
    c.text("STARLIGHT MIDNIGHT · 1930", c.w * 0.50, c.h * 0.44, size=24, color=GOLD, role="en_serif", bold=True, alpha=ta, track_id="deco_en", shadow=None)
    fx.post_pass(c, "vignette")


def shot_elevator_stairs(c, lt, sd):
    s = c.scale
    draw_deco_sunburst(c, c.w * 0.50, c.h * 0.68, rays=14, gold=GOLD, bg=LACQUER, prog=1.0)
    ex, ey = c.w * 0.32, c.h * 0.48
    c.arc(ex, ey, 145 * s, 180, 360, color=GOLD, width=5.0 * s)
    c.rect(ex - 135 * s, ey - 10 * s, 270 * s, 54 * s, fill=EMERALD, stroke=GOLD, width=2.5 * s)
    c.text("OUT OF ORDER", ex, ey + 17 * s, size=22, color=IVORY, role="mono", bold=True, track_id="elev_msg", shadow=None)
    for st in range(6):
        sx = c.w * 0.56 + st * 48 * s
        sy = c.h * 0.64 - st * 36 * s
        c.rect(sx, sy, 52 * s, 18 * s, fill=GOLD)
    climb = eo(seg(lt, 0.2, sd))
    px = lerp(c.w * 0.58, c.w * 0.80, climb)
    py = lerp(c.h * 0.60, c.h * 0.40, climb)
    c.circle(px, py - 34 * s, 11 * s, fill=GOLD)
    c.polygon([(px - 10 * s, py - 22 * s), (px + 10 * s, py - 22 * s), (px + 14 * s, py + 8 * s), (px - 14 * s, py + 8 * s)], fill=EMERALD, stroke=GOLD, width=2.0 * s)
    c.rect(px + 12 * s, py - 18 * s, 20 * s, 14 * s, fill=IVORY)
    fx.post_pass(c, "vignette")


def shot_midnight_dial(c, lt, sd):
    s = c.scale
    draw_deco_sunburst(c, c.w * 0.50, c.h * 0.45, rays=20, gold=GOLD, bg=LACQUER, prog=1.0)
    cx, cy = c.w * 0.50, c.h * 0.44
    c.circle(cx, cy, 178 * s, fill="#11100E", stroke=GOLD, width=5.5 * s)
    c.circle(cx, cy, 154 * s, stroke=parse_color(GOLD, 0.55), width=2.0 * s)
    c.text("XII", cx, cy - 118 * s, size=34, color=GOLD, role="en_serif", bold=True, track_id="clk_xii", shadow=None)
    ang = lerp(-math.pi * 0.68, -math.pi * 0.50, eo(seg(lt, 0.1, 2.5)))
    c.line(cx, cy, cx + math.cos(ang) * 124 * s, cy + math.sin(ang) * 124 * s, color=IVORY, width=5.0 * s)
    c.line(cx, cy, cx, cy - 92 * s, color=GOLD, width=6.5 * s)
    fx.post_pass(c, "vignette")


def shot_marquee_skyline(c, lt, sd):
    s = c.scale
    draw_deco_sunburst(c, c.w * 0.50, c.h * 0.56, rays=24, gold=GOLD, bg=LACQUER, prog=1.0)
    for side in (-1, 1):
        for tier in range(3):
            tw = (150 - tier * 36) * s
            th = (180 + tier * 75) * s
            tx = c.w * 0.5 + side * (410 * s) - tw * 0.5
            c.rect(tx, c.h * 0.72 - th, tw, th, fill=COBALT if tier % 2 == 0 else "#151822", stroke=GOLD, width=2.2 * s)
    letters = "THE STARLIGHT"
    lit_n = int(lerp(2, len(letters) + 1, eo(seg(lt, 0.0, 2.0))))
    bx0 = c.w * 0.50 - (len(letters) - 1) * 44 * s * 0.5
    c.rect(c.w * 0.50 - 320 * s, c.h * 0.34 - 52 * s, 640 * s, 104 * s, fill=LACQUER, stroke=GOLD, width=3.5 * s)
    for i, ch in enumerate(letters):
        lx = bx0 + i * 44 * s
        on = i < lit_n
        c.circle(lx, c.h * 0.34 - 36 * s, 6.0 * s, fill="#FFE680" if on else "#3A311D")
        c.circle(lx, c.h * 0.34 + 36 * s, 6.0 * s, fill="#FFE680" if on else "#3A311D")
        c.text(ch, lx, c.h * 0.34, size=34, color=IVORY if on else "#3A311D", role="en_serif", bold=True, track_id=f"marq_{i}", shadow=None)
    fx.post_pass(c, "vignette")


film.scene("deco_doors", 4.9, shot_deco_doors)
film.scene("elevator_stairs", 4.8, shot_elevator_stairs)
film.scene("midnight_dial", 4.1, shot_midnight_dial)
film.scene("marquee_skyline", 4.7, shot_marquee_skyline)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
