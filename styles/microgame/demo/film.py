"""Microgame Frenzy — Five-Second Chef Bot (home stage hearts + fuse timer, rapid visual-medium switches, SPEED UP reel!)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.cartoons_games import draw_candy_set

STYLE = "microgame"

film = Film(
    title_hi="पाँच-सेकंड शेफ़ बॉट",
    title_en="FIVE-SECOND CHEF",
    style=STYLE,
    dur=18.5,
    still_t=9.6,
)

film.cue(0.4, 4.4, "स्टेज 01: तीन दिल बचे हैं — क्रेयॉन चाकू से गाजर काटें: SLICE!", "Stage 01 · 3 Hearts: Crayon Kitchen microgame — SLICE!")
film.cue(4.8, 9.2, "स्टेज 02: 16-बिट पिक्सेल पैनकेक हवा में पलटें: FLIP!", "Stage 02: Instant switch to 16-bit pixel medium — FLIP!")
film.cue(9.6, 13.8, "रफ़्तार बढ़ी! ब्लूप्रिंट वाल्व घुमाने में चूक — एक दिल कम हुआ!", "SPEED UP! Blueprint microgame mistimed — down to 2 hearts!")
film.cue(14.2, 18.2, "बॉस स्टेज! सभी माध्यम एक साथ जुड़कर परफेक्ट डिश सजाते हैं।", "BOSS MIX! Crayon, Pixel & Blueprint merge to plate the victory!")

# High-energy 150 BPM arcade microgame jingles with speed-up pitch bump
_prog = [60, 64, 67, 72, 62, 65, 69, 74]
for i in range(44):
    t0 = i * 0.40
    bump = 2 if t0 >= 9.6 else 0
    p = _prog[i % len(_prog)] + bump
    film.note(t0, "pulse", p, dur=0.16, vel=0.45)
    if i % 2 == 0:
        film.note(t0, "bass", p - 24, dur=0.20, vel=0.52)

film.hit("sword_slash", at=2.2, gain=0.58)
film.hit("coin_pickup", at=6.8, gain=0.58)
film.hit("buzzer", at=12.4, gain=0.60)
film.hit("crowd_cheer", at=15.8, gain=0.48)


def _draw_hud_bar(c, lives: int, stage: str, fuse_pct: float) -> None:
    s = c.scale
    # Top home-stage lives bar (hearts + stage pill + fuse bomb timer bar)
    c.rect(c.w * 0.04, c.h * 0.04, c.w * 0.92, 68 * s, fill="#1E1436", stroke="#111111", width=4 * s, radius=12 * s)
    for idx in range(3):
        hx = c.w * 0.10 + idx * 54 * s
        hy = c.h * 0.072
        col = "#FF3B5C" if idx < lives else "#4A3E68"
        c.circle(hx - 7 * s, hy - 4 * s, 10 * s, fill=col)
        c.circle(hx + 7 * s, hy - 4 * s, 10 * s, fill=col)
        c.polygon([(hx - 17 * s, hy - 1 * s), (hx + 17 * s, hy - 1 * s), (hx, hy + 16 * s)], fill=col)
    c.text(stage, c.w * 0.50, c.h * 0.072, size=28, color="#FFDA00", role="en_sans", bold=True, pass_check=True)
    # Countdown fuse bar on right
    c.rect(c.w * 0.70, c.h * 0.058, c.w * 0.22, 26 * s, fill="#382A58", stroke="#FFFFFF", width=2.5 * s, radius=8 * s)
    c.rect(c.w * 0.70 + 3 * s, c.h * 0.058 + 3 * s, max(10 * s, (c.w * 0.22 - 6 * s) * (1.0 - fuse_pct)), 20 * s, fill="#45E86A" if fuse_pct < 0.7 else "#FF3B5C", radius=6 * s)


def scene_mg1_crayon(c, lt: float, sd: float) -> None:
    s = c.scale
    # Microgame 1: Crayon paper kitchen medium
    c.rect(0, 0, c.w, c.h, fill="#FAF3E2")
    for k in range(18):
        c.line(0, k * 62 * s, c.w, k * 62 * s, color=(218, 206, 184, 70), width=1.5 * s)
    # Giant orange crayon carrot split cleanly on beat!
    split = eo(seg(lt, 1.5, 2.3)) * 56 * s
    c.polygon([(c.w * 0.34 - split, c.h * 0.52), (c.w * 0.50 - split, c.h * 0.44), (c.w * 0.50 - split, c.h * 0.60)], fill="#E86A28", stroke="#2C1D14", width=5 * s)
    c.polygon([(c.w * 0.50 + split, c.h * 0.44), (c.w * 0.68 + split, c.h * 0.52), (c.w * 0.50 + split, c.h * 0.60)], fill="#E86A28", stroke="#2C1D14", width=5 * s)
    # Bold command word shout
    c.text("SLICE!", c.w * 0.50, c.h * 0.26, size=82, color="#D62828", role="en_sans", bold=True, pass_check=True)
    _draw_hud_bar(c, lives=3, stage="STAGE 01 · CRAYON", fuse_pct=lt / sd)


def scene_mg2_pixel(c, lt: float, sd: float) -> None:
    s = c.scale
    # Microgame 2: 16-bit dark arcade pixel medium
    c.rect(0, 0, c.w, c.h, fill="#162040")
    ps = 14 * s
    pan_y = c.h * 0.58 + math.sin(lt * 10) * 18 * s
    c.rect(c.w * 0.32, pan_y, c.w * 0.36, 3 * ps, fill="#8D9BB8", stroke="#0B0E1A", width=3 * s)
    pancake_y = pan_y - 38 * s - abs(math.sin(lt * 4.5)) * 165 * s
    c.rect(c.w * 0.42, pancake_y, c.w * 0.16, 2.2 * ps, fill="#F4B942", stroke="#5C3210", width=3 * s)
    c.text("FLIP!", c.w * 0.50, c.h * 0.26, size=82, color="#56F0FF", role="mono", bold=True, pass_check=True)
    _draw_hud_bar(c, lives=3, stage="STAGE 02 · 16-BIT", fuse_pct=lt / sd)


def scene_speedup_blueprint(c, lt: float, sd: float) -> None:
    s = c.scale
    # Quick SPEED UP sunburst home stage flash -> Blueprint microgame fail (-1 heart!)
    if lt < 1.35:
        draw_candy_set(c, "#2A124C", "#5E1E88", pattern="sunburst", t=lt * 2.5, floor_col="#160A28")
        c.rect(c.w * 0.22 + 10 * s, c.h * 0.34 + 10 * s, c.w * 0.56, 170 * s, fill="#111111", radius=16 * s)
        c.rect(c.w * 0.22, c.h * 0.34, c.w * 0.56, 170 * s, fill="#FFDA00", stroke="#111111", width=6 * s, radius=16 * s)
        c.text("SPEED UP!", c.w * 0.50, c.h * 0.42, size=76, color="#E62429", role="en_sans", bold=True, pass_check=True)
        _draw_hud_bar(c, lives=3, stage="SPEED x1.5", fuse_pct=0.2)
    else:
        c.rect(0, 0, c.w, c.h, fill="#0D2C54")
        for gx in range(16):
            c.line(gx * c.w / 15.0, 0, gx * c.w / 15.0, c.h, color=(120, 195, 255, 55), width=1.2 * s)
        # Blueprint ice valve spin -> buzzer X
        cx, cy = c.w * 0.50, c.h * 0.52
        c.circle(cx, cy, 98 * s, stroke="#88E0FF", width=4 * s)
        c.line(cx - 88 * s, cy, cx + 88 * s, cy, color="#88E0FF", width=5 * s)
        c.line(cx, cy - 88 * s, cx, cy + 88 * s, color="#88E0FF", width=5 * s)
        c.text("VALVE!", c.w * 0.50, c.h * 0.25, size=74, color="#FFFFFF", role="mono", bold=True, pass_check=True)
        lives = 3 if lt < 2.9 else 2
        _draw_hud_bar(c, lives=lives, stage="STAGE 03 · BLUEPRINT", fuse_pct=(lt - 1.35) / (sd - 1.35))


def scene_boss_mix(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_candy_set(c, "#183B78", "#2B56A4", pattern="stripes", t=lt * 1.8, floor_col="#111C38")
    # Boss plate mixes Crayon carrot + Pixel pancake + Blueprint garnish!
    cx, cy = c.w * 0.50, c.h * 0.56
    c.ellipse(cx + 8 * s, cy + 8 * s, 210 * s, 72 * s, fill="#111111")
    c.ellipse(cx, cy, 210 * s, 72 * s, fill="#FFFFFF", stroke="#111111", width=6 * s)
    c.rect(cx - 75 * s, cy - 42 * s, 150 * s, 32 * s, fill="#F4B942", stroke="#5C3210", width=3 * s)
    c.polygon([(cx - 50 * s, cy - 50 * s), (cx, cy - 72 * s), (cx + 42 * s, cy - 46 * s)], fill="#E86A28", stroke="#111111", width=4 * s)
    c.text("SERVED!", c.w * 0.50, c.h * 0.28, size=82, color="#FFDA00", role="en_sans", bold=True, pass_check=True)
    _draw_hud_bar(c, lives=2, stage="BOSS MIX · CLEAR!", fuse_pct=1.0)


film.scene("mg1_crayon", 4.5, scene_mg1_crayon)
film.scene("mg2_pixel", 4.5, scene_mg2_pixel)
film.scene("speedup_blueprint", 4.5, scene_speedup_blueprint)
film.scene("boss_mix", 5.0, scene_boss_mix)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
