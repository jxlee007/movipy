"""Pictogram Motion (चित्रलिपि गति) — 313 Yellow Umbrellas: chapter palettes, round-capped geometry, canopy bloom."""
from __future__ import annotations

from movipy import Film, eo, fx, lerp, seg
from movipy.canvas import parse_color

STYLE = "pictogram-motion"
DUR = 18.5
NAVY = "#122442"
TEAL = "#1B6E68"
CORAL = "#D44A3A"
YELLOW = "#F2C12E"
INK = "#141824"
WHITE = "#F8FAFC"

film = Film(title_hi="३१३ पीली छतरियाँ", title_en="Left Behind · 313 Umbrellas", style=STYLE, dur=DUR, still_t=15.6)

film.cue(0.5, 4.4, "बारिश की सुबह: एक चमकीली पीली छतरी खुलती है।", "Rainy morning: one bright yellow umbrella snaps open.")
film.cue(5.0, 9.4, "धूप निकलते ही सवारी उतरी, छतरी बस की रेल पर छूट गई।", "Sun returns — riders step off and leave it behind on the bus.")
film.cue(9.8, 13.9, "शाम को अचानक तूफ़ान आया — डिपो की अलमारी में 313 छतरियाँ!", "Sudden evening storm — 313 lost umbrellas wait on the shelf!")
film.cue(14.3, 18.0, "सभी 313 छतरियाँ एक साथ खुलीं और शहर रंगों से खिल उठा!", "All 313 open at once, turning the storm into a warm pattern!")

for k, p in enumerate(("G4", "B4", "D5", "G5", "D5", "B4")):
    film.note(0.5 + k * 0.65, "kalimba", p, dur=0.55, vel=0.70, pan=-0.15)
    film.note(5.2 + k * 0.65, "music_box", ("D5", "E5", "G5", "B5", "A5", "G5")[k], dur=0.55, vel=0.65, pan=0.2)
for k, p in enumerate(("G3", "B3", "D4", "G4")):
    film.note(14.4 + k * 0.72, "pad", p, dur=2.2, vel=0.45, pan=0.0)

film.hit("rain_drop", at=0.6, f0=1420.0, gain=0.48)
film.hit("pop", at=5.1, gain=0.52)
film.hit("ignite", at=9.9, gain=0.48)
film.hit("pop", at=14.4, gain=0.62)
film.hit("bell_chime", at=14.6, f0=784.0, d=1.2, gain=0.44)


def _draw_index_chip(c, idx: str, col: str) -> None:
    s = c.scale
    c.rect(c.w - 190 * s, 34 * s, 146 * s, 44 * s, fill=parse_color(WHITE, 0.14), stroke=parse_color(WHITE, 0.55), width=2.0 * s, radius=22 * s)
    c.text(idx, c.w - 117 * s, 56 * s, size=20, color=col, role="mono", bold=True, track_id="pic_idx", shadow=None)


def _draw_umbrella(c, cx: float, cy: float, r: float, col: str = YELLOW, opened: bool = True) -> None:
    c.line(cx, cy - r * 0.18, cx, cy + r * 0.78, color=WHITE, width=max(2.0, r * 0.08))
    c.arc(cx - r * 0.10, cy + r * 0.78, r * 0.10, 0, 180, color=WHITE, width=max(2.0, r * 0.08))
    if opened:
        c.arc(cx, cy, r, 180, 360, color=col, width=r * 0.92)
        c.polygon([(cx - r, cy), (cx + r, cy), (cx + r * 0.78, cy - r * 0.62), (cx, cy - r * 0.96), (cx - r * 0.78, cy - r * 0.62)], fill=col)
    else:
        c.polygon([(cx, cy - r * 0.85), (cx - r * 0.22, cy + 0.28), (cx + r * 0.22, cy + 0.28)], fill=col)


def shot_rain_chapter(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=NAVY)
    _draw_index_chip(c, "01 / 04", YELLOW)
    for i in range(18):
        rx = 120 * s + ((i * 197) % 1040) * s
        ry = (80 * s + ((i * 113 + int(lt * 480)) % 560) * s)
        c.line(rx, ry, rx, ry + 26 * s, color=parse_color("#6FA6E8", 0.55), width=4.0 * s)
    open_u = eo(seg(lt, 0.2, 1.0))
    _draw_umbrella(c, c.w * 0.34, c.h * 0.44, 124 * s, col=YELLOW, opened=open_u > 0.3)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("३१३ पीली छतरियाँ", c.w * 0.68, c.h * 0.36, size=46, color=WHITE, role="hi_sans", bold=True, alpha=ta, track_id="pic_hi", shadow=None)
    c.text("LEFT BEHIND · CH. 01", c.w * 0.68, c.h * 0.45, size=24, color=YELLOW, role="mono", bold=True, alpha=ta, track_id="pic_en", shadow=None)
    fx.post_pass(c, "vignette")


def shot_teal_bus(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=TEAL)
    _draw_index_chip(c, "02 / 04", WHITE)
    bx = lerp(c.w * 0.12, c.w * 0.36, eo(seg(lt, 0.0, 2.2)))
    by = c.h * 0.28
    c.rect(bx, by, 520 * s, 210 * s, fill=WHITE, radius=24 * s)
    for wx in (bx + 44 * s, bx + 188 * s, bx + 332 * s):
        c.rect(wx, by + 34 * s, 118 * s, 86 * s, fill=TEAL, radius=10 * s)
    c.circle(bx + 112 * s, by + 214 * s, 32 * s, fill=INK)
    c.circle(bx + 408 * s, by + 214 * s, 32 * s, fill=INK)
    _draw_umbrella(c, bx + 245 * s, by + 84 * s, 54 * s, col=YELLOW, opened=False)
    c.text("STOP 09 · TERMINAL", c.w * 0.50, c.h * 0.68, size=26, color=WHITE, role="mono", bold=True, track_id="pic_bus", shadow=None)


def shot_coral_depot(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=CORAL)
    _draw_index_chip(c, "03 / 04", YELLOW)
    cnt = int(lerp(1, 313, eo(seg(lt, 0.1, 2.4))))
    c.text(f"{cnt}", c.w * 0.34, c.h * 0.38, size=144, color=WHITE, role="mono", bold=True, track_id="pic_313", pass_check=True, shadow=None)
    c.text("LOST & FOUND SHELF", c.w * 0.34, c.h * 0.54, size=24, color=NAVY, role="en_sans", bold=True, track_id="pic_lf", shadow=None)
    for r in range(3):
        for col_i in range(4):
            _draw_umbrella(c, c.w * 0.62 + col_i * 68 * s, c.h * 0.24 + r * 124 * s, 40 * s, col=YELLOW, opened=False)


def shot_pattern_bloom(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=INK)
    _draw_index_chip(c, "04 / 04", YELLOW)
    pop_u = eo(seg(lt, 0.0, 1.0))
    for r in range(3):
        for col_i in range(6):
            cx = c.w * 0.11 + col_i * c.w * 0.15
            cy = c.h * 0.21 + r * c.h * 0.21
            shift = (r % 2) * c.w * 0.045 * pop_u
            _draw_umbrella(c, cx + shift, cy, 68 * s, col=YELLOW if (r + col_i) % 2 == 0 else "#F7D859", opened=pop_u > 0.2)


film.scene("rain_chapter", 4.9, shot_rain_chapter)
film.scene("teal_bus", 4.8, shot_teal_bus)
film.scene("coral_depot", 4.5, shot_coral_depot)
film.scene("pattern_bloom", 4.3, shot_pattern_bloom)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
