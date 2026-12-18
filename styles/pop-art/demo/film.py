"""Pop Art (पॉप आर्ट) — The Cloned Banana: 4-plate Ben-Day dot screen prints, clone grid, blight, color flip."""
from __future__ import annotations

from movipy import Film, eo, fx, lerp, seg
from movipy.engines.print_type import draw_halftone_dots

STYLE = "pop-art"
DUR = 18.5
RED = "#E62429"
YELLOW = "#FFDA00"
BLUE = "#007CC3"
BLACK = "#111111"
WHITE = "#FAF7EE"

film = Film(title_hi="वही केला", title_en="The Same Banana", style=STYLE, dur=DUR, still_t=15.6)

film.cue(0.5, 4.4, "एक ही केला — लाखों दुकानों में बिल्कुल एक जैसा प्रिंट।", "The same banana — printed over and over across the shelf.")
film.cue(5.0, 9.4, "एक पौधे से हज़ारों नक़ल: रंग बदलो, आकार वही रहता है।", "One clone wall: change the ink plate, the fruit stays identical.")
film.cue(9.8, 13.7, "पर जब काले बिंदु बढ़ते हैं, पूरी कतार एक साथ ढहती है।", "When dot blight arrives, every identical copy falls together.")
film.cue(14.1, 18.0, "एक टाइल रंग बदलती है — विविधता से नया मोज़ेक बनता है!", "One tile flips colour — a thousand kinds rebuild the frame!")

for k, p in enumerate(("A2", "C3", "D3", "E3", "G3", "A3")):
    film.note(0.5 + k * 0.68, "bass", p, dur=0.5, vel=0.78, pan=-0.1)
    film.note(5.0 + k * 0.68, "retro", ("A4", "C5", "D5", "E5", "G5", "A5")[k], dur=0.42, vel=0.62, pan=0.2)
for k, p in enumerate(("A4", "C5", "E5", "A5")):
    film.note(14.1 + k * 0.62, "brass", p, dur=0.95, vel=0.72, pan=0.0)

film.hit("press_stamp", at=0.5, gain=0.55)
film.hit("press_stamp", at=5.1, gain=0.58)
film.hit("thump", at=10.0, f=68.0, gain=0.55)
film.hit("pop", at=14.1, gain=0.60)
film.hit("brass_stab", at=14.4, f0=220.0, gain=0.50)


def _draw_banana(c, cx: float, cy: float, sc: float, bg_col: str, body_col: str, shadow_col: str, blight: float = 0.0) -> None:
    s = c.scale * sc
    w, h = 240 * s, 210 * s
    c.rect(cx - w * 0.5, cy - h * 0.5, w, h, fill=bg_col, stroke=BLACK, width=max(2.0, 5.0 * s))
    draw_halftone_dots(c, cx - w * 0.45, cy - h * 0.45, w * 0.90, h * 0.90, spacing=18 * sc, dot_r=3.4 * sc, color=shadow_col, alpha=0.42)
    pts = [(cx - 70 * s, cy + 44 * s), (cx - 10 * s, cy + 56 * s), (cx + 68 * s, cy - 18 * s), (cx + 62 * s, cy - 68 * s), (cx + 34 * s, cy - 48 * s), (cx - 22 * s, cy + 10 * s)]
    c.polygon(pts, fill=body_col, stroke=BLACK, width=max(2.5, 5.5 * s))
    c.polyline([(cx - 48 * s, cy + 32 * s), (cx + 12 * s, cy + 28 * s), (cx + 50 * s, cy - 30 * s)], color=BLACK, width=max(1.5, 3.0 * s))
    if blight > 0.05:
        draw_halftone_dots(c, cx - w * 0.48, cy + h * (0.5 - blight), w * 0.96, h * blight, spacing=14 * sc, dot_r=5.2 * sc, color=BLACK, alpha=0.88)


def shot_hero_pullback(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=WHITE)
    draw_halftone_dots(c, 0, 0, c.w, c.h, spacing=26, dot_r=4.2, color=BLUE, alpha=0.25)
    sc = lerp(1.55, 1.05, eo(seg(lt, 0.2, 2.2)))
    _draw_banana(c, c.w * 0.34, c.h * 0.48, sc, bg_col=BLUE, body_col=YELLOW, shadow_col=RED)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.56, c.h * 0.26, 460 * s, 190 * s, fill=BLACK)
    c.rect(c.w * 0.55, c.h * 0.25, 460 * s, 190 * s, fill=YELLOW, stroke=BLACK, width=4.5 * s)
    c.text("वही केला", c.w * 0.55 + 230 * s, c.h * 0.25 + 68 * s, size=50, color=BLACK, role="hi_sans", bold=True, alpha=ta, track_id="pop_hi", shadow=None)
    c.text("THE SAME BANANA", c.w * 0.55 + 230 * s, c.h * 0.25 + 136 * s, size=24, color=RED, role="en_sans", bold=True, alpha=ta, track_id="pop_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.25)


def shot_clone_wall(c, lt, sd):
    c.rect(0, 0, c.w, c.h, fill=BLACK)
    pal = [(BLUE, YELLOW, RED), (RED, YELLOW, BLUE), (YELLOW, RED, BLACK), (BLUE, WHITE, RED)]
    n_show = int(lerp(1, 9, eo(seg(lt, 0.0, 2.8))))
    idx = 0
    for r in range(2):
        for col in range(4):
            cx = c.w * 0.17 + col * c.w * 0.22
            cy = c.h * 0.25 + r * c.h * 0.27
            bg, bd, sh = pal[idx % len(pal)]
            if idx < n_show:
                _draw_banana(c, cx, cy, 1.28, bg, bd, sh)
            idx += 1
    fx.post_pass(c, "paper", t=4.9 + lt, grain=0.25)


def shot_dot_blight(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=BLACK)
    blight = eo(seg(lt, 0.2, 3.2))
    for r in range(2):
        for col in range(4):
            _draw_banana(c, c.w * 0.17 + col * c.w * 0.22, c.h * 0.25 + r * c.h * 0.27, 1.28, BLUE, YELLOW, RED, blight=blight)
    c.rect(c.w * 0.50 - 200 * s, c.h * 0.42 - 36 * s, 400 * s, 72 * s, fill=RED, stroke=BLACK, width=4.0 * s)
    c.text("CLONE MONOCULTURE RISK", c.w * 0.50, c.h * 0.42, size=24, color=WHITE, role="en_sans", bold=True, track_id="risk_banner", shadow=None)
    fx.post_pass(c, "paper", t=9.7 + lt, grain=0.25)


def shot_diversity_flip(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=WHITE)
    wave = eo(seg(lt, 0.1, 2.4))
    colors = [(RED, YELLOW, BLUE), (YELLOW, BLUE, RED), (BLUE, YELLOW, BLACK), ("#E6689A", WHITE, BLUE), ("#1E8A5B", YELLOW, RED), ("#FF8400", BLUE, BLACK), (BLUE, "#FF99C8", BLACK), (RED, WHITE, BLUE)]
    idx = 0
    for r in range(2):
        for col in range(4):
            bg, bd, sh = colors[idx] if wave * 8 > idx else (BLUE, YELLOW, RED)
            _draw_banana(c, c.w * 0.17 + col * c.w * 0.22, c.h * 0.25 + r * c.h * 0.27, 1.28, bg, bd, sh)
            idx += 1
    c.rect(c.w * 0.50 - 220 * s, c.h * 0.70 - 34 * s, 440 * s, 68 * s, fill=BLACK)
    c.text("1,000+ KINDS · BIODIVERSITY", c.w * 0.50, c.h * 0.70, size=22, color=YELLOW, role="mono", bold=True, track_id="pop_end_tag", shadow=None)
    fx.post_pass(c, "paper", t=14.0 + lt, grain=0.25)


film.scene("hero_pullback", 4.9, shot_hero_pullback)
film.scene("clone_wall", 4.8, shot_clone_wall)
film.scene("dot_blight", 4.3, shot_dot_blight)
film.scene("diversity_flip", 4.5, shot_diversity_flip)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
