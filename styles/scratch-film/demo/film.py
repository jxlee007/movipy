"""Scratch Film — Monsoon Seed (warm black emulsion #050403, 15 draws/s boiling needle cuts #FFF4DC, teal & green dye)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.film_light import draw_scratch_emulsion_cut

STYLE = "scratch-film"

film = Film(
    title_hi="बारिश का बीज",
    title_en="MONSOON SEED · DIRECT CUT",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "काली फिल्म इमल्शन पर सुई की एक चमकती रेखा धरती का क्षितिज काटती है।", "A hot needle scratches the horizon straight across warm black emulsion.")
film.cue(4.8, 9.2, "तेज़ नीली-हरी स्याही के साथ बीज से जड़ें नीचे गहराई में फैलती हैं।", "Teal and emerald dye fills glowing root veins scratched at 15 draws/sec.")
film.cue(9.6, 13.8, "तिरछी हैचिंग से सूरज और बारिश की बूंदें बरसती हैं — अंकुर खिल उठता है!", "Hatched sun rays meet diagonal scratched raindrops as the sprout blooms!")
film.cue(14.2, 18.2, "अंतिम क्षितिज रेखा फिर से चमकती है — केवल एक बीज बिंदु शेष रहता है।", "Horizon line cuts back across black emulsion — one bright seed glows.")

_vibe = [50, 57, 62, 65, 62, 57, 52, 50]
for i in range(44):
    t0 = i * 0.42
    p = _vibe[i % len(_vibe)]
    film.note(t0, "bell", p + 12, dur=0.35, vel=0.36, pan=-0.2 if i % 2 == 0 else 0.2)
    if i % 4 == 0:
        film.note(t0, "upright_bass", p - 12, dur=0.45, vel=0.42)

for tc in (0.6, 5.0, 9.6, 14.5):
    film.hit("needle_scrape", at=tc, gain=0.48)
film.hit("bell_chime", at=12.4, gain=0.42)


def _draw_emulsion_bg(c, t: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#050403")
    # Subtle warm/cool emulsion blotches
    c.circle(c.w * 0.24, c.h * 0.30, 260 * s, fill=(28, 16, 10, 14))
    c.circle(c.w * 0.78, c.h * 0.42, 240 * s, fill=(10, 18, 28, 14))
    # Depth ruler left margin
    rx = c.w * 0.08
    draw_scratch_emulsion_cut(c, [(rx, c.h * 0.22), (rx, c.h * 0.72)], t, width=2.0, hot_point=False)
    for k in range(5):
        ry = c.h * (0.25 + k * 0.11)
        c.line(rx - 8 * s, ry, rx + 8 * s, ry, color="#FFF4DC", width=1.8 * s)


def scene_horizon(c, lt: float, sd: float) -> None:
    _draw_emulsion_bg(c, lt)
    u = eo(seg(lt, 0.2, 2.2))
    hy = c.h * 0.56
    draw_scratch_emulsion_cut(c, [(c.w * 0.12, hy), (c.w * (0.12 + 0.76 * u), hy)], lt, width=3.4)
    if u > 0.6:
        draw_scratch_emulsion_cut(c, [(c.w * 0.50, hy - 120 * c.scale), (c.w * 0.50, hy)], lt, width=3.0, dye_color="#1FB39A")
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("बारिश का बीज", c.w * 0.50, c.h * 0.22, size=50, color="#FFF4DC", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="sf2_hi")
        c.text("MONSOON SEED · SCRATCH FILM", c.w * 0.50, c.h * 0.30, size=22, color="#1FB39A", role="mono", bold=True, alpha=ta, shadow=None, track_id="sf2_en")


def scene_roots(c, lt: float, sd: float) -> None:
    _draw_emulsion_bg(c, lt + 4.5)
    s = c.scale
    hy = c.h * 0.50
    draw_scratch_emulsion_cut(c, [(c.w * 0.12, hy), (c.w * 0.88, hy)], lt + 4.5, width=2.8, hot_point=False)
    u = eo(seg(lt, 0.1, 2.8))
    cx = c.w * 0.50
    # Scratching glowing teal & green roots downward
    draw_scratch_emulsion_cut(c, [(cx, hy), (cx, hy + 160 * s * u)], lt + 4.5, width=3.6, dye_color="#1FB39A")
    draw_scratch_emulsion_cut(c, [(cx, hy + 55 * s), (cx - 110 * s * u, hy + 125 * s * u)], lt + 4.5, width=2.8, dye_color="#46D65A")
    draw_scratch_emulsion_cut(c, [(cx, hy + 75 * s), (cx + 125 * s * u, hy + 145 * s * u)], lt + 4.5, width=2.8, dye_color="#46D65A")


def scene_bloom(c, lt: float, sd: float) -> None:
    _draw_emulsion_bg(c, lt + 9.0)
    s = c.scale
    hy = c.h * 0.62
    draw_scratch_emulsion_cut(c, [(c.w * 0.12, hy), (c.w * 0.88, hy)], lt + 9.0, width=2.8, hot_point=False)
    # Hatched sun in yellow dye top-right
    sx, sy = c.w * 0.78, c.h * 0.22
    for k in range(7):
        dx = (k - 3) * 14 * s
        draw_scratch_emulsion_cut(c, [(sx + dx, sy - 42 * s), (sx + dx + 14 * s, sy + 42 * s)], lt + 9.0, width=2.2, dye_color="#FFC81C", hot_point=False)
    # Diagonal scratched raindrops
    for d in range(14):
        rx = c.w * (0.16 + ((d * 0.06 + lt * 0.15) % 0.72))
        ry = c.h * (0.14 + ((lt * 0.9 + d * 0.19) % 0.48))
        c.line(rx, ry, rx - 16 * s, ry + 34 * s, color=parse_color("#2F86FF", 0.75), width=2.2 * s)
    # Sprouting sapling + petals in teal & green dye
    cx = c.w * 0.50
    draw_scratch_emulsion_cut(c, [(cx, hy), (cx, hy - 185 * s)], lt + 9.0, width=4.0, dye_color="#1FB39A")
    draw_scratch_emulsion_cut(c, [(cx, hy - 110 * s), (cx - 86 * s, hy - 155 * s), (cx - 45 * s, hy - 95 * s)], lt + 9.0, width=3.0, dye_color="#46D65A", hot_point=False)
    draw_scratch_emulsion_cut(c, [(cx, hy - 135 * s), (cx + 88 * s, hy - 180 * s), (cx + 46 * s, hy - 115 * s)], lt + 9.0, width=3.0, dye_color="#46D65A")


def scene_fade(c, lt: float, sd: float) -> None:
    _draw_emulsion_bg(c, lt + 13.5)
    hy = c.h * 0.56
    draw_scratch_emulsion_cut(c, [(c.w * 0.12, hy), (c.w * 0.88, hy)], lt + 13.5, width=2.8, hot_point=False)
    pulse = 0.75 + 0.25 * math.sin(lt * 5.0)
    c.circle(c.w * 0.50, hy - 18 * c.scale, 14 * c.scale * pulse, fill=(255, 244, 220, 48))
    c.circle(c.w * 0.50, hy - 18 * c.scale, 6 * c.scale * pulse, fill="#FFF4DC")


film.scene("horizon", 4.5, scene_horizon)
film.scene("roots", 4.5, scene_roots)
film.scene("bloom", 4.5, scene_bloom)
film.scene("fade", 5.0, scene_fade)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
