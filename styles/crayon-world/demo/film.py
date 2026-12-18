"""Crayon World 3D — The Paper Boat's Creek (12fps scribbled wax hatching, #2C2F6B indigo outlines, #F4EFE3 stationary paper, POV boat -> bridge cut)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.three_d_mini import apply_crayon_paper_tooth, draw_crayon_hatch_poly

STYLE = "crayon-world"

film = Film(
    title_hi="काग़ज़ी नाव की नहर",
    title_en="THE PAPER BOAT'S CREEK",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "सूखी घास की मेड़ों के बीच एक छोटी लाल काग़ज़ी नाव लहरों के संग तैरती है।", "First-person boat POV: crayon banks slide past on twelve scribbled drawings a second.")
film.cue(4.8, 9.2, "किनारे के पेड़ों पर लटके रंगीन कपड़े और सफेद बादल क्रेयॉन से काग़ज़ पर बनते हैं।", "Passing, not pointing: crayon washing line & paper-white clouds glide overhead.")
film.cue(9.6, 13.8, "कट — लकड़ी के पुल पर खड़ा एक बच्चा नीचे तैरती लाल काग़ज़ी नाव को देखता है।", "Cut to the other's eyes: a boy on the bridge watches the small red boat drift by.")
film.cue(14.2, 18.2, "ऊपर आसमान का नीला रंग कोरे काग़ज़ में घुलता है — जहाँ अंतिम शब्द लिखे जाते हैं।", "Crayon color thins into blank cotton paper as the creek opens wide to the sea.")

# Small wooden/metal instruments (music box + nylon pluck + flute melody on resolution — NO grand piano/strings!)
_waltz = [62, 66, 69, 74, 71, 69]
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.65:
        continue  # Quiet breath before cut to boy's POV on bridge!
    p = _waltz[i % len(_waltz)]
    film.note(t0, "celesta", p, dur=0.35, vel=0.36)
    if t0 >= 9.6:
        film.note(t0, "flute", p + 12 if i % 2 == 0 else p, dur=0.42, vel=0.42, pan=0.15)

film.hit("rain_drop", at=1.2, f0=1120.0, gain=0.28)
film.hit("bell_chime", at=9.8, f0=587.3, gain=0.36)


def _draw_sky_and_banks(c, travel: float, t_step: int, sky_fade: float = 1.0) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F4EFE3")
    # Light-pressure sky hatching strip (open border — NEVER drawn along frame edges!)
    if sky_fade > 0.15:
        draw_crayon_hatch_poly(c, [(0, 0), (c.w, 0), (c.w, c.h * 0.34), (0, c.h * 0.34)], "#8CC3E8", line_col=None, hatch_gap=16.0, pressure=0.45 * sky_fade, t_step=t_step, anchor=(200, 100))
    # Left & right converging green creek banks (open outer edges, indigo stroke ONLY along creek waterlines & horizon!)
    vp_x = c.w * (0.50 + 0.04 * math.sin(travel * 0.9))
    vp_y = c.h * 0.35
    draw_crayon_hatch_poly(c, [(0, c.h * 0.34), (vp_x - 65 * s, vp_y), (vp_x - 190 * s, c.h), (0, c.h)], "#6CB24A", line_col=None, hatch_gap=12.0, pressure=0.72, t_step=t_step, anchor=(100, 300))
    draw_crayon_hatch_poly(c, [(c.w, c.h * 0.34), (vp_x + 65 * s, vp_y), (vp_x + 190 * s, c.h), (c.w, c.h)], "#8A8F3A", line_col=None, hatch_gap=12.0, pressure=0.72, t_step=t_step, anchor=(800, 300))
    # Flowing blue creek water ribbon center
    draw_crayon_hatch_poly(c, [(vp_x - 65 * s, vp_y), (vp_x + 65 * s, vp_y), (vp_x + 190 * s, c.h), (vp_x - 190 * s, c.h)], "#8CC3E8", line_col=None, hatch_gap=13.0, tilt_rad=0.1, pressure=0.65, t_step=t_step, anchor=(450, 400))
    # Hand-drawn indigo horizon & creek shoreline strokes only (no picture frame box!)
    c.line(0, c.h * 0.34, vp_x - 65 * s, vp_y, color="#2C2F6B", width=2.8 * s)
    c.line(vp_x + 65 * s, vp_y, c.w, c.h * 0.34, color="#2C2F6B", width=2.8 * s)
    c.line(vp_x - 65 * s, vp_y, vp_x - 190 * s, c.h, color="#2C2F6B", width=2.8 * s)
    c.line(vp_x + 65 * s, vp_y, vp_x + 190 * s, c.h, color="#2C2F6B", width=2.8 * s)


def _draw_crayon_tree(c, x: float, y: float, scale_t: float, t_step: int) -> None:
    s = c.scale * scale_t
    draw_crayon_hatch_poly(c, [(x - 9 * s, y), (x + 9 * s, y), (x + 7 * s, y - 62 * s), (x - 7 * s, y - 62 * s)], "#8A5A35", line_col="#2C2F6B", hatch_gap=8.0, t_step=t_step, anchor=(x, y))
    crown = [(x + math.cos(a) * 46 * s, y - 88 * s + math.sin(a) * 34 * s) for a in [k * math.tau / 7 for k in range(7)]]
    draw_crayon_hatch_poly(c, crown, "#6CB24A", line_col="#2C2F6B", hatch_gap=9.5, t_step=t_step, anchor=(x, y - 88 * s))


def scene_creek_pov(c, lt: float, sd: float) -> None:
    t12 = math.floor(lt * 12.0)
    _draw_sky_and_banks(c, lt, t12)
    s = c.scale
    # Passing crayon trees along banks
    for k in range(3):
        depth = (k * 0.34 + lt * 0.16) % 1.0
        sc = 0.35 + depth * 1.15
        side = -1 if k % 2 == 0 else 1
        _draw_crayon_tree(c, c.w * (0.50 + side * (0.14 + depth * 0.28)), c.h * (0.37 + depth * 0.42), sc, t12)
    # Red origami prow tip in bottom foreground (telling us WHO the camera is!)
    bob = math.sin(lt * 4.5) * 6 * s
    draw_crayon_hatch_poly(c, [(c.w * 0.38, c.h * 0.85 + bob), (c.w * 0.50, c.h * 0.68 + bob), (c.w * 0.62, c.h * 0.85 + bob)], "#C8452F", line_col="#2C2F6B", hatch_gap=8.0, pressure=0.9, t_step=t12, anchor=(500, 700))
    apply_crayon_paper_tooth(c)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("काग़ज़ी नाव की नहर", c.w * 0.50, c.h * 0.12, size=44, color="#2C2F6B", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="cw_hi")
        c.text("THE PAPER BOAT'S CREEK", c.w * 0.50, c.h * 0.19, size=20, color="#494D8A", role="en_sans", bold=True, alpha=ta, shadow=None, track_id="cw_en")


def scene_passing_line(c, lt: float, sd: float) -> None:
    t12 = math.floor((lt + 4.5) * 12.0)
    _draw_sky_and_banks(c, lt + 4.5, t12)
    s = c.scale
    # Uncoloured paper-white clouds (outline only!) + washing line strung between bank cottages
    draw_crayon_hatch_poly(c, [(c.w * 0.16, c.h * 0.12), (c.w * 0.32, c.h * 0.10), (c.w * 0.35, c.h * 0.17), (c.w * 0.14, c.h * 0.18)], "#F4EFE3", line_col="#2C2F6B", hatch_gap=18.0, pressure=0.05, t_step=t12, anchor=(200, 80))
    c.line(c.w * 0.18, c.h * 0.38, c.w * 0.82, c.h * 0.36, color="#2C2F6B", width=2.2 * s)
    for w_i, col in enumerate(("#EC8A9A", "#F2D43A", "#8CC3E8")):
        wx = c.w * (0.28 + w_i * 0.20)
        draw_crayon_hatch_poly(c, [(wx - 18 * s, c.h * 0.37), (wx + 18 * s, c.h * 0.37), (wx + 14 * s, c.h * 0.44), (wx - 14 * s, c.h * 0.44)], col, line_col="#2C2F6B", hatch_gap=8.0, t_step=t12, anchor=(wx, 300))
    draw_crayon_hatch_poly(c, [(c.w * 0.38, c.h * 0.85), (c.w * 0.50, c.h * 0.68), (c.w * 0.62, c.h * 0.85)], "#C8452F", line_col="#2C2F6B", hatch_gap=8.0, pressure=0.9, t_step=t12, anchor=(500, 700))
    apply_crayon_paper_tooth(c)


def scene_boy_eyes(c, lt: float, sd: float) -> None:
    t12 = math.floor((lt + 9.0) * 12.0)
    _draw_sky_and_banks(c, 9.0, t12)
    s = c.scale
    # Cut to wooden footbridge spanning banks with timber posts & railing
    draw_crayon_hatch_poly(c, [(c.w * 0.10, c.h * 0.60), (c.w * 0.90, c.h * 0.60), (c.w * 0.90, c.h * 0.65), (c.w * 0.10, c.h * 0.65)], "#D9932F", line_col="#2C2F6B", hatch_gap=8.0, t_step=t12, anchor=(400, 400))
    for rx in (0.16, 0.36, 0.58, 0.84):
        c.line(c.w * rx, c.h * 0.60, c.w * rx, c.h * 0.51, color="#2C2F6B", width=3.5 * s)
    c.line(c.w * 0.12, c.h * 0.51, c.w * 0.88, c.h * 0.51, color="#8A5A35", width=5.5 * s)
    # Crisp red origami paper boat floating toward horizon
    bx = c.w * (0.48 + (lt / sd) * 0.04)
    by = c.h * (0.48 - (lt / sd) * 0.06)
    draw_crayon_hatch_poly(c, [(bx - 48 * s, by - 4 * s), (bx + 48 * s, by - 4 * s), (bx + 32 * s, by + 12 * s), (bx - 32 * s, by + 12 * s)], "#C8452F", line_col="#2C2F6B", hatch_gap=6.0, pressure=0.95, t_step=t12, anchor=(bx, by))
    draw_crayon_hatch_poly(c, [(bx - 22 * s, by - 4 * s), (bx + 22 * s, by - 4 * s), (bx, by - 36 * s)], "#E05A40", line_col="#2C2F6B", hatch_gap=6.0, pressure=0.95, t_step=t12, anchor=(bx, by - 20))
    # Boy standing on right side of bridge looking down at boat (connected legs, coat, neck, round head + dot eyes!)
    bx_boy = c.w * 0.74
    c.line(bx_boy - 10 * s, c.h * 0.56, bx_boy - 10 * s, c.h * 0.60, color="#2C2F6B", width=4.0 * s)
    c.line(bx_boy + 10 * s, c.h * 0.56, bx_boy + 10 * s, c.h * 0.60, color="#2C2F6B", width=4.0 * s)
    draw_crayon_hatch_poly(c, [(bx_boy - 24 * s, c.h * 0.43), (bx_boy + 24 * s, c.h * 0.43), (bx_boy + 28 * s, c.h * 0.57), (bx_boy - 28 * s, c.h * 0.57)], "#F2D43A", line_col="#2C2F6B", hatch_gap=7.0, t_step=t12, anchor=(720, 400))
    c.rect(bx_boy - 7 * s, c.h * 0.40, 14 * s, 10 * s, fill="#F4C49A", stroke="#2C2F6B", width=2.0 * s)
    c.circle(bx_boy, c.h * 0.38, 19 * s, fill="#F4C49A", stroke="#2C2F6B", width=2.6 * s)
    c.circle(bx_boy - 7 * s, c.h * 0.38, 2.4 * s, fill="#2C2F6B")
    c.circle(bx_boy + 3 * s, c.h * 0.38, 2.4 * s, fill="#2C2F6B")
    apply_crayon_paper_tooth(c)


def scene_blank_words(c, lt: float, sd: float) -> None:
    t12 = math.floor((lt + 13.5) * 12.0)
    fade = 1.0 - eo(seg(lt, 0.4, 2.2))
    _draw_sky_and_banks(c, 13.5, t12, sky_fade=fade)
    s = c.scale
    # Boat dissolves into tiny two-dab red doodle over wide blank paper sky
    bx, by = c.w * 0.50, c.h * 0.42
    c.line(bx - 14 * s, by, bx + 14 * s, by, color="#C8452F", width=3.5 * s)
    c.line(bx - 6 * s, by, bx + 2 * s, by - 12 * s, color="#2C2F6B", width=2.8 * s)
    apply_crayon_paper_tooth(c)


film.scene("pov", 4.5, scene_creek_pov)
film.scene("line", 4.5, scene_passing_line)
film.scene("bridge", 4.5, scene_boy_eyes)
film.scene("blank", 5.0, scene_blank_words)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
