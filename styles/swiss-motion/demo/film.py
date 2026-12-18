"""Swiss Motion Graphics (स्विस मोशन ग्राफिक्स) — Five Grid Rules: Zurich modular grid, beat snaps, rebel red circle."""
from __future__ import annotations

from movipy import Film, eo, fx, lerp, seg
from movipy.engines.print_type import draw_swiss_grid

STYLE = "swiss-motion"
DUR = 18.5
PAPER = "#F4F2EC"
BLACK = "#101010"
GREY = "#DCDAD3"
RED = "#E0241A"

film = Film(title_hi="पाँच ग्रिड नियम", title_en="Five Grid Rules", style=STYLE, dur=DUR, still_t=12.4)

film.cue(0.5, 4.4, "नियम एक: सब कुछ एक सटीक ग्रिड की रेखाओं में बंधेगा।", "Rule 1: every type block locks flush onto the modular grid.")
film.cue(5.0, 9.4, "दो से चार: कोई सजावट नहीं, कोई उछाल नहीं — केवल ताल।", "Rules 2–4: no bounce, sharp scale contrast, one signal hue.")
film.cue(9.8, 13.8, "नियम पाँच: एक लाल वृत्त ग्रिड तोड़कर आज़ाद घूमने लगता है।", "Rule 5: one signal-red circle breaks the grid and claims motion.")
film.cue(14.3, 18.0, "तभी दिखता है — पूरा पोस्टर ख़ुद संगीत का स्कोर था!", "Surprise reveal: the strict grid poster was a musical score!")

for k, p in enumerate(("D3", "A3", "D4", "F4", "C4", "A3")):
    film.note(0.5 + k * 0.65, "bass", p, dur=0.45, vel=0.72, pan=-0.1)
    film.note(5.2 + k * 0.65, "keys", ("D5", "F5", "A5", "G5", "F5", "D5")[k], dur=0.38, vel=0.65, pan=0.2)
for k, p in enumerate(("D4", "F4", "A4", "D5")):
    film.note(14.4 + k * 0.72, "bell", p, dur=1.2, vel=0.72, pan=0.0)

for b in (0.5, 1.5, 2.5, 3.5, 5.5, 6.5, 7.5, 8.5):
    film.hit("woodblock", at=b, pitch=1.3, gain=0.42)
film.hit("pop", at=10.5, gain=0.58)
film.hit("bell_chime", at=14.4, f0=587.3, d=1.2, gain=0.42)


def shot_grid_foundation(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=PAPER)
    draw_swiss_grid(c, cols=6, rows=4, color="#CBC7BC", alpha=0.85)
    for k in range(3):
        if lt > 0.4 + k * 0.5:
            bw = (420 + k * 140) * s
            c.rect(56 * s, (120 + k * 96) * s, bw, 46 * s, fill=BLACK)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("पाँच ग्रिड नियम", c.w * 0.68, c.h * 0.30, size=50, color=BLACK, role="hi_sans", bold=True, alpha=ta, track_id="sw_hi", shadow=None)
    c.text("FIVE GRID RULES", c.w * 0.68, c.h * 0.38, size=24, color=RED, role="en_sans", bold=True, alpha=ta, track_id="sw_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.22)


def shot_rules_two_four(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=PAPER)
    draw_swiss_grid(c, cols=6, rows=4, color="#CBC7BC", alpha=0.75)
    step = int(lt / 0.5)
    mx = 56 * s
    col_w = (c.w - 2 * mx) / 6.0
    for i in range(min(5, step + 1)):
        x = mx + i * col_w
        y = 90 * s + (i % 2) * 140 * s
        c.rect(x, y, col_w - 6 * s, 210 * s, fill=BLACK if i != 2 else GREY)
        c.text(f"0{i + 1}", x + col_w * 0.5, y + 60 * s, size=48, color=PAPER if i != 2 else BLACK, role="mono", bold=True, track_id=f"sw_n{i}", shadow=None)
    c.text("ALIGNMENT · RHYTHM · CONTRAST", mx + 310 * s, c.h * 0.68, size=26, color=BLACK, role="en_sans", bold=True, track_id="sw_sub_hdr", shadow=None)
    fx.post_pass(c, "paper", t=4.9 + lt, grain=0.22)


def shot_rebel_circle(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=PAPER)
    draw_swiss_grid(c, cols=6, rows=4, color="#CBC7BC", alpha=0.75)
    mx = 56 * s
    col_w = (c.w - 2 * mx) / 6.0
    for i in range(6):
        if i % 2 == 0:
            c.rect(mx + i * col_w, 80 * s, col_w * 0.72, c.h * 0.56, fill=BLACK)
        else:
            c.rect(mx + i * col_w, 160 * s, col_w * 0.72, c.h * 0.44, fill=GREY)
    rx = lerp(mx + 60 * s, c.w - mx - 90 * s, eo(seg(lt, 0.2, 3.8)))
    ry = c.h * 0.42 - abs((lt * 1.4 % 1.0) - 0.5) * 260 * s
    c.circle(rx, ry, 72 * s, fill=RED)
    c.text("EXCEPTION 05", c.w * 0.87, 30 * s, size=22, color=RED, role="mono", bold=True, track_id="sw_ex", shadow=None)
    fx.post_pass(c, "paper", t=9.7 + lt, grain=0.22)


def shot_poster_score(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=PAPER)
    draw_swiss_grid(c, cols=6, rows=4, color="#CBC7BC", alpha=0.80)
    play_x = lerp(56 * s, c.w - 56 * s, seg(lt, 0.1, 3.6))
    notes = [(0, 1), (1, 2), (2, 0), (3, 1), (4, 2), (5, 0)]
    mx = 56 * s
    col_w = (c.w - 2 * mx) / 6.0
    for col_idx, row_idx in notes:
        bx = mx + col_idx * col_w
        by = 90 * s + row_idx * 130 * s
        lit = play_x >= bx
        c.rect(bx, by, col_w * 0.85, 68 * s, fill=RED if (lit and col_idx % 2 == 1) else BLACK)
    c.line(play_x, 44 * s, play_x, c.h * 0.72, color=RED, width=3.2 * s)
    c.circle(play_x, c.h * 0.36, 16 * s, fill=RED)
    c.text("TONHALLE · ZURICH GRID SCORE", c.w * 0.50, c.h * 0.68, size=24, color=BLACK, role="mono", bold=True, track_id="sw_score_lbl", shadow=None)
    fx.post_pass(c, "paper", t=14.3 + lt, grain=0.22)


film.scene("grid_foundation", 4.9, shot_grid_foundation)
film.scene("rules_two_four", 4.8, shot_rules_two_four)
film.scene("rebel_circle", 4.6, shot_rebel_circle)
film.scene("poster_score", 4.2, shot_poster_score)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
