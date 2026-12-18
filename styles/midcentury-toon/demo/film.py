"""1950s Mid-century Cartoon (UPA) — Meet Nimbus: Desk Lamp Setup Guide (off-register fills, broken lines, magnifier call-out)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.cartoons_games import draw_offreg_poly

STYLE = "midcentury-toon"

film = Film(
    title_hi="निंबस डेस्क लैंप गाइड",
    title_en="MEET NIMBUS · SETUP GUIDE",
    style=STYLE,
    dur=18.5,
    still_t=9.8,
)

film.cue(0.4, 4.4, "निंबस लैंप लगाने के तीन आसान कदम — 1950s स्टाइल गाइड।", "Three simple steps to set up Nimbus — clean 1950s guide.")
film.cue(4.8, 9.2, "कदम 1: गोल आधार पर स्टैंड को मजबूती से लगाएँ।", "Step 1: Lock the brushed arm firmly into the circular base.")
film.cue(9.6, 13.8, "कदम 2: पीतल के नॉब से कोण 45° पर सेट करें।", "Step 2: Turn the brass tilt knob to set a crisp 45 degree beam.")
film.cue(14.2, 18.2, "कदम 3: बटन दबाते ही रोशनी पूरे डेस्क पर फैल जाती है।", "Step 3: Click the switch and clean warm light sweeps the desk.")

# 1950s playful pizzicato upright-bass & xylophone/glockenspiel score
_pizz = [48, 52, 55, 57, 55, 52, 50, 48]
for i in range(44):
    t0 = i * 0.42
    p = _pizz[i % len(_pizz)]
    film.note(t0, "upright_bass", p, dur=0.22, vel=0.45)
    if i % 2 == 0:
        film.note(t0 + 0.14, "glockenspiel", p + 24, dur=0.18, vel=0.36, pan=0.22)
    if i % 4 == 0:
        film.note(t0, "clarinet", p + 12, dur=0.38, vel=0.30, pan=-0.25)

for t_s in (4.9, 9.8, 14.5):
    film.hit("click", at=t_s, gain=0.62)
film.hit("ding", at=15.0, gain=0.52)


def _draw_presenter_upa(c, cx: float, fy: float, hand_x: float, hand_y: float, t: float) -> None:
    s = c.scale
    # Body holds rock-still (UPA limited animation); only pointer hand animates!
    skirt = [(cx - 48 * s, fy), (cx - 24 * s, fy - 135 * s), (cx + 24 * s, fy - 135 * s), (cx + 52 * s, fy)]
    draw_offreg_poly(c, skirt, fill="#3D9991", ink="#221F1D", width=3.5 * s, dx=5, dy=4, t=t, seed=1)
    # Egg head + pointed nose silhouette
    head = [(cx - 24 * s, fy - 142 * s), (cx - 24 * s, fy - 196 * s), (cx + 20 * s, fy - 196 * s), (cx + 36 * s, fy - 170 * s), (cx + 20 * s, fy - 142 * s)]
    draw_offreg_poly(c, head, fill="#F3C9A8", ink="#221F1D", width=3.5 * s, dx=4, dy=4, t=t, seed=2)
    c.circle(cx + 8 * s, fy - 176 * s, 4.5 * s, fill="#221F1D")
    # Coral headband
    c.line(cx - 22 * s, fy - 192 * s, cx + 18 * s, fy - 192 * s, color="#D95D43", width=8 * s)
    # Animated geometric arm pointing to the step prop
    c.polyline([(cx + 16 * s, fy - 114 * s), (hand_x, hand_y)], color="#221F1D", width=4.0 * s)
    c.circle(hand_x, hand_y, 9 * s, fill="#F3C9A8", stroke="#221F1D", width=2.8 * s)


def _draw_medallion(c, x: float, y: float, num: str, col: str) -> None:
    s = c.scale
    c.circle(x + 5 * s, y + 4 * s, 28 * s, fill=col)
    c.circle(x, y, 28 * s, stroke="#221F1D", width=3.2 * s)
    c.text(num, x, y, size=30, color="#221F1D", role="en_sans", bold=True, shadow=None)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6EFDD")
    fy = c.h * 0.72
    c.line(c.w * 0.12, fy, c.w * 0.88, fy, color="#221F1D", width=3.5 * s)
    _draw_presenter_upa(c, c.w * 0.30, fy, c.w * 0.44, fy - 120 * s, lt)
    # Hero geometric lamp off-register
    draw_offreg_poly(c, [(c.w * 0.56, fy), (c.w * 0.56, fy - 18 * s), (c.w * 0.72, fy - 18 * s), (c.w * 0.72, fy)], fill="#D95D43", width=3.5 * s, t=lt, seed=5)
    c.polyline([(c.w * 0.64, fy - 18 * s), (c.w * 0.58, fy - 140 * s), (c.w * 0.68, fy - 190 * s)], color="#221F1D", width=5 * s)
    draw_offreg_poly(c, [(c.w * 0.64, fy - 205 * s), (c.w * 0.75, fy - 182 * s), (c.w * 0.73, fy - 152 * s), (c.w * 0.62, fy - 178 * s)], fill="#F2B84B", width=3.5 * s, t=lt, seed=6)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.36 + 6 * s, c.h * 0.11 + 6 * s, c.w * 0.52, 122 * s, fill=(138, 208, 198, int(230 * ta)), radius=6 * s)
    c.rect(c.w * 0.36, c.h * 0.11, c.w * 0.52, 122 * s, stroke=(34, 31, 29, int(255 * ta)), width=3 * s, radius=6 * s)
    c.text("निंबस डेस्क लैंप", c.w * 0.62, c.h * 0.152, size=48, color="#221F1D", role="hi_sans", bold=True, alpha=ta, track_id="upa_t_hi")
    c.text("MEET NIMBUS · 1954 GUIDE", c.w * 0.62, c.h * 0.212, size=23, color="#C84B31", role="en_sans", bold=True, alpha=ta, track_id="upa_t_en")


def scene_step1(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6EFDD")
    fy = c.h * 0.72
    c.line(c.w * 0.12, fy, c.w * 0.88, fy, color="#221F1D", width=3.5 * s)
    _draw_medallion(c, c.w * 0.18, c.h * 0.20, "1", "#F2B84B")
    u = eo(seg(lt, 0.2, 1.2))
    _draw_presenter_upa(c, c.w * 0.28, fy, c.w * 0.48, fy - 76 * s + math.sin(lt * 4) * 14 * s, lt)
    draw_offreg_poly(c, [(c.w * 0.55, fy), (c.w * 0.55, fy - 24 * s), (c.w * 0.74, fy - 24 * s), (c.w * 0.74, fy)], fill="#D95D43", width=3.5 * s, t=lt, seed=8)
    pole_y = fy - 24 * s - (1.0 - u) * 120 * s
    c.line(c.w * 0.645, pole_y, c.w * 0.645, pole_y - 160 * s, color="#221F1D", width=6 * s)
    c.text("SNAP BASE", c.w * 0.645, c.h * 0.21, size=26, color="#221F1D", role="en_sans", bold=True, track_id="upa_s1")


def scene_step2(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6EFDD")
    fy = c.h * 0.72
    c.line(c.w * 0.12, fy, c.w * 0.88, fy, color="#221F1D", width=3.5 * s)
    _draw_medallion(c, c.w * 0.18, c.h * 0.20, "2", "#8AD0C6")
    _draw_presenter_upa(c, c.w * 0.28, fy, c.w * 0.48, fy - 126 * s, lt)
    # Round magnifier call-out circle zooming the brass tilt knob!
    mx, my, mr = c.w * 0.65, c.h * 0.44, 152 * s
    c.circle(mx + 8 * s, my + 6 * s, mr, fill="#E9DEC4")
    c.circle(mx, my, mr, fill="#FFF9EC", stroke="#221F1D", width=4.2 * s)
    ang = -0.78 * eo(seg(lt, 0.2, 1.4))
    c.line(mx - 65 * s, my + 55 * s, mx, my, color="#221F1D", width=8 * s)
    c.line(mx, my, mx + math.cos(ang) * 90 * s, my + math.sin(ang) * 90 * s, color="#221F1D", width=8 * s)
    c.circle(mx + 5 * s, my + 4 * s, 26 * s, fill="#F2B84B")
    c.circle(mx, my, 26 * s, stroke="#221F1D", width=4 * s)
    c.text("45° TILT", mx, my + mr + 34 * s, size=26, color="#C84B31", role="en_sans", bold=True, shadow=None, track_id="upa_45")


def scene_step3(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6EFDD")
    fy = c.h * 0.72
    c.line(c.w * 0.12, fy, c.w * 0.88, fy, color="#221F1D", width=3.5 * s)
    _draw_medallion(c, c.w * 0.18, c.h * 0.20, "3", "#D95D43")
    _draw_presenter_upa(c, c.w * 0.28, fy, c.w * 0.44, fy - 110 * s, lt)
    # Full lit lamp sweeping crisp warm flat polygon beam across desk
    on = eo(seg(lt, 0.25, 0.65))
    c.polygon([(c.w * 0.68, fy - 154 * s), (c.w * 0.88, fy), (c.w * 0.56, fy)], fill=(246, 206, 98, int(190 * on)))
    draw_offreg_poly(c, [(c.w * 0.52, fy), (c.w * 0.52, fy - 18 * s), (c.w * 0.66, fy - 18 * s), (c.w * 0.66, fy)], fill="#D95D43", width=3.5 * s, t=lt, seed=10)
    c.polyline([(c.w * 0.59, fy - 18 * s), (c.w * 0.54, fy - 135 * s), (c.w * 0.67, fy - 175 * s)], color="#221F1D", width=5.5 * s)
    draw_offreg_poly(c, [(c.w * 0.62, fy - 188 * s), (c.w * 0.73, fy - 166 * s), (c.w * 0.70, fy - 140 * s), (c.w * 0.59, fy - 162 * s)], fill="#F2B84B", width=3.5 * s, t=lt, seed=11)


film.scene("open", 4.5, scene_open)
film.scene("step1", 4.5, scene_step1)
film.scene("step2", 4.5, scene_step2)
film.scene("step3", 5.0, scene_step3)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
