"""Halftone Dossier (हाफ़टोन डोसियर) — Case #404: The Biscuit Bandit: archival manila dossier, halftone mugshot, verdict."""
from __future__ import annotations

from movipy import Film, eo, fx, lerp, seg
from movipy.canvas import parse_color
from movipy.engines.print_type import draw_halftone_dots, draw_paper_stock

STYLE = "halftone-dossier"
DUR = 18.5
MANILA = "#EAE1CB"
INK = "#1B1917"
RED = "#C82824"
ORANGE = "#D96A2B"

film = Film(title_hi="बिस्कुट चोर", title_en="Case #404: The Biscuit Bandit", style=STYLE, dur=DUR, still_t=15.4)

film.cue(0.5, 4.4, "केस #404: रसोई के डिब्बे से हर शाम बिस्कुट गायब!", "Case #404: Three butter biscuits vanished every dusk.")
film.cue(5.1, 9.5, "साक्ष्य 01: ऊँचाई नाप में संदिग्ध — मात्र दो बित्ता लंबा।", "Count 01: Suspect weighs 5.8 kg, height two biscuit tins.")
film.cue(9.9, 14.0, "साक्ष्य 02: आवर्धक लेंस में मिले ताज़े पंजे के निशान।", "Count 02: Halftone magnifier matches flour pawprints.")
film.cue(14.4, 18.0, "फ़ैसला: 'दोशी' — मगर बेहद मासूम होने पर ज़मानत!", "Verdict: GUILTY — released on account of tiny paws.")

for k, p in enumerate(("E2", "G2", "B2", "E2", "C3", "B2", "A2", "E2")):
    film.note(0.4 + k * 0.6, "upright_bass", p, dur=0.55, vel=0.72, pan=-0.1)
    film.note(5.2 + k * 0.6, "clarinet", ("B3", "E4", "G4", "F#4", "E4", "D4", "B3", "E4")[k], dur=0.5, vel=0.60, pan=0.2)
for k, p in enumerate(("E3", "G3", "B3", "E4")):
    film.note(14.6 + k * 0.45, "brass", p, dur=0.9, vel=0.72, pan=0.0)

film.hit("typewriter", at=0.6, pitch=1.0, gain=0.55)
film.hit("camera_shutter", at=1.1, gain=0.65)
film.hit("press_stamp", at=5.1, gain=0.58)
film.hit("typewriter", at=9.9, pitch=0.92, gain=0.55)
film.hit("press_stamp", at=14.7, gain=0.78)
film.hit("brass_stab", at=15.1, f0=220.0, gain=0.50)


def _draw_hud(c, label: str) -> None:
    s = c.scale
    c.rect(42 * s, 32 * s, 290 * s, 44 * s, fill=INK)
    c.text("CASE FILE // 404-C", 187 * s, 54 * s, size=18, color=MANILA, role="mono", bold=True, track_id="case_hud", shadow=None)
    c.rect(c.w - 310 * s, 32 * s, 268 * s, 44 * s, fill=RED)
    c.text(label, c.w - 176 * s, 54 * s, size=18, color="#FFFFFF", role="mono", bold=True, track_id="chap_hud", shadow=None)


def _draw_cat_mugshot(c, cx: float, cy: float, sc: float = 1.0) -> None:
    s = c.scale * sc
    for i in range(6):
        ry = cy + 120 * s - i * 48 * s
        c.line(cx - 170 * s, ry, cx + 170 * s, ry, color=parse_color(INK, 0.32), width=1.6 * s)
        c.text(f"{i * 10} cm", cx - 195 * s, ry, size=16, color=INK, role="mono", track_id=f"ruler_{i}", shadow=None)
    draw_halftone_dots(c, cx - 120 * s, cy - 135 * s, 240 * s, 260 * s, spacing=13, dot_r=3.2, color=ORANGE, alpha=0.55)
    c.polygon([(cx - 72 * s, cy - 58 * s), (cx - 92 * s, cy - 134 * s), (cx - 24 * s, cy - 82 * s)], fill=ORANGE, stroke=INK, width=4.0 * s)
    c.polygon([(cx + 72 * s, cy - 58 * s), (cx + 92 * s, cy - 134 * s), (cx + 24 * s, cy - 82 * s)], fill=ORANGE, stroke=INK, width=4.0 * s)
    c.ellipse(cx, cy - 14 * s, 96 * s, 82 * s, fill=ORANGE, stroke=INK, width=4.2 * s)
    for ox in (-24 * s, 0.0, 24 * s):
        c.line(cx + ox, cy - 90 * s, cx + ox * 0.6, cy - 62 * s, color=INK, width=4.0 * s)
    for ex in (cx - 34 * s, cx + 34 * s):
        c.circle(ex, cy - 22 * s, 16 * s, fill="#FFF6D6", stroke=INK, width=3.0 * s)
        c.circle(ex, cy - 22 * s, 7 * s, fill=INK)
    c.polygon([(cx - 10 * s, cy + 2 * s), (cx + 10 * s, cy + 2 * s), (cx, cy + 12 * s)], fill=RED)
    c.rect(cx - 132 * s, cy + 52 * s, 264 * s, 60 * s, fill="#191919", stroke="#FFFFFF", width=2.5 * s)
    c.text("NO. 404 · GINGER", cx, cy + 82 * s, size=18, color="#FFFFFF", role="mono", bold=True, track_id="mug_id", shadow=None)


def shot_mugshot_open(c, lt, sd):
    draw_paper_stock(c, MANILA, "#BFB398", seed=31)
    draw_halftone_dots(c, 0, 0, c.w, c.h * 0.35, spacing=20, dot_r=2.5, color=INK, alpha=0.14)
    _draw_hud(c, "SUSPECT PROFILE")
    slide = eo(seg(lt, 0.2, 1.0))
    _draw_cat_mugshot(c, lerp(c.w * 0.5, c.w * 0.30, eo(seg(lt, 1.4, 2.5))), c.h * 0.50, sc=0.92 * slide)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("बिस्कुट चोर", c.w * 0.68, c.h * 0.34, size=54, color=INK, role="hi_sans", bold=True, alpha=ta, track_id="dos_hi", shadow=None)
    c.text("THE BISCUIT BANDIT", c.w * 0.68, c.h * 0.43, size=26, color=RED, role="mono", bold=True, alpha=ta, track_id="dos_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.4)


def shot_count_one(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, MANILA, "#BFB398", seed=32)
    _draw_hud(c, "COUNT 01 · SHELF")
    c.rect(110 * s, 140 * s, 440 * s, 430 * s, fill="#F7F2E6", stroke=INK, width=3.5 * s)
    c.rect(160 * s, 210 * s, 180 * s, 240 * s, fill=ORANGE, stroke=INK, width=3.5 * s)
    draw_halftone_dots(c, 160 * s, 210 * s, 180 * s, 240 * s, spacing=14, dot_r=3.0, color=INK, alpha=0.35)
    c.text("BUTTER TIN", 250 * s, 320 * s, size=22, color="#FFFFFF", role="mono", bold=True, track_id="tin_lbl", shadow=None)
    u = eo(seg(lt, 0.4, 2.2))
    c.line(340 * s, 240 * s, lerp(340 * s, c.w * 0.66, u), lerp(240 * s, c.h * 0.44, u), color=RED, width=4.0 * s)
    c.circle(340 * s, 240 * s, 10 * s, fill=RED, stroke=INK, width=2.0 * s)
    if u > 0.35:
        _draw_cat_mugshot(c, c.w * 0.68, c.h * 0.47, sc=0.78)
    fx.post_pass(c, "paper", t=5.0 + lt, grain=0.4)


def shot_count_two(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, MANILA, "#BFB398", seed=33)
    _draw_hud(c, "COUNT 02 · PRINTS")
    px, py = c.w * 0.50, c.h * 0.46
    draw_halftone_dots(c, px - 220 * s, py - 180 * s, 440 * s, 360 * s, spacing=12, dot_r=3.5, color=INK, alpha=0.32)
    c.ellipse(px, py + 45 * s, 68 * s, 54 * s, fill=INK)
    for tx, ty in ((-76, -34), (-28, -68), (28, -68), (76, -34)):
        c.ellipse(px + tx * s, py + ty * s, 26 * s, 34 * s, fill=INK)
    mx = lerp(c.w * 0.28, c.w * 0.54, eo(seg(lt, 0.2, 2.6)))
    my = py - 24 * s
    c.circle(mx, my, 125 * s, fill=parse_color(ORANGE, 0.20), stroke=INK, width=7.0 * s)
    c.line(mx + 88 * s, my + 88 * s, mx + 185 * s, my + 185 * s, color=INK, width=14.0 * s)
    c.text("MATCH: 99.4%", c.w * 0.78, c.h * 0.34, size=28, color=RED, role="mono", bold=True, track_id="match_pct", shadow=None)
    fx.post_pass(c, "paper", t=9.8 + lt, grain=0.4)


def shot_verdict_stamp(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, MANILA, "#BFB398", seed=34)
    _draw_hud(c, "CASE CLOSED")
    _draw_cat_mugshot(c, c.w * 0.34, c.h * 0.45, sc=1.22)
    stamp = eo(seg(lt, 0.35, 0.62))
    if stamp > 0.05:
        sx, sy = c.w * 0.68, c.h * 0.43
        c.rect(sx - 235 * s, sy - 66 * s, 470 * s, 132 * s, fill=parse_color("#F7F2E6", 0.96), stroke=RED, width=6.5 * s)
        c.rect(sx - 224 * s, sy - 55 * s, 448 * s, 110 * s, stroke=RED, width=2.2 * s)
        c.text("GUILTY OF CUTE", sx, sy, size=40, color=RED, role="mono", bold=True, alpha=stamp, track_id="verdict_txt", shadow=None)
    fx.post_pass(c, "paper", t=14.3 + lt, grain=0.4)


film.scene("mugshot_open", 5.0, shot_mugshot_open)
film.scene("count_one", 4.8, shot_count_one)
film.scene("count_two", 4.5, shot_count_two)
film.scene("verdict_stamp", 4.2, shot_verdict_stamp)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
