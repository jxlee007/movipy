"""Sci-Fi Sitcom Toon — Portal Toast Run (boiling purple-black 7px outlines, swirling lime portal, deadpan reaction)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.cartoons_games import draw_boiling_poly

STYLE = "scifi-toon"

film = Film(
    title_hi="पोर्टल टोस्ट मिशन",
    title_en="PORTAL TOAST RUN",
    style=STYLE,
    dur=18.5,
    still_t=7.4,
)

film.cue(0.4, 4.4, "नाश्ते की मेज़ खाली है — टोस्टर बग़ावत पर उतर आया।", "Empty breakfast plate — the toaster has zero regrets.")
film.cue(4.8, 9.2, "हरा पोर्टल खुलता है, वैज्ञानिक बेफिक्र होकर छलांग लगाते हैं।", "An emerald portal rips open — off into Floating Donut World.")
film.cue(9.6, 13.8, "तैरते डोनट्स के बीच शांत चेहरा — कुछ भी सामान्य नहीं।", "Inside gravity-free donut space, reactions remain deadpan.")
film.cue(14.2, 18.2, "दो सेकंड का सन्नाटा — फिर जला हुआ टोस्ट वापस आ गया।", "Two seconds of pure deadpan silence — burnt toast returns.")

# Quirky quirky synth-plucked comedy bass + laser portal chime
_notes = [45, 48, 51, 52, 45, 48, 55, 52]
for i in range(40):
    t0 = i * 0.40
    if 14.0 <= t0 <= 15.8:
        continue  # authentic 1.8s deadpan sitcom silence!
    p = _notes[i % len(_notes)]
    film.note(t0, "sub", p - 12, dur=0.22, vel=0.50)
    if i % 2 == 1:
        film.note(t0, "chip", p + 24, dur=0.14, vel=0.38, pan=0.28)

film.hit("laser_zap", at=4.7, gain=0.65)
film.hit("spring_boing", at=6.2, gain=0.45)
film.hit("pop", at=16.0, gain=0.55)


def _draw_duo(c, x_sci: float, x_bot: float, fy: float, t: float, shock: bool = False) -> None:
    s = c.scale
    ink = "#160F24"
    w = max(3.5, 6.8 * s)
    # Eccentric scientist (original emerald coat + mustard crest, purple-black boiling line)
    coat = [(x_sci - 44 * s, fy - 12 * s), (x_sci - 36 * s, fy - 148 * s), (x_sci + 36 * s, fy - 148 * s), (x_sci + 46 * s, fy - 12 * s)]
    draw_boiling_poly(c, coat, fill="#388E8E", stroke=ink, width=w, t=t, seed=11)
    head = [(x_sci - 34 * s, fy - 152 * s), (x_sci - 30 * s, fy - 224 * s), (x_sci + 30 * s, fy - 224 * s), (x_sci + 34 * s, fy - 152 * s)]
    draw_boiling_poly(c, head, fill="#EED1B4", stroke=ink, width=w, t=t, seed=12)
    crest = [(x_sci - 32 * s, fy - 224 * s), (x_sci - 16 * s, fy - 268 * s), (x_sci + 6 * s, fy - 242 * s), (x_sci + 28 * s, fy - 270 * s), (x_sci + 34 * s, fy - 222 * s)]
    draw_boiling_poly(c, crest, fill="#F4B942", stroke=ink, width=w, t=t, seed=13)
    # Thick asymmetric goggles
    c.circle(x_sci - 13 * s, fy - 190 * s, 14 * s, fill="#FFFFFF", stroke=ink, width=w * 0.7)
    c.circle(x_sci + 15 * s, fy - 190 * s, 12 * s, fill="#FFFFFF", stroke=ink, width=w * 0.7)
    c.circle(x_sci - 11 * s, fy - 190 * s, 4 * s, fill=ink)
    c.circle(x_sci + 16 * s, fy - 190 * s, 4 * s, fill=ink)
    # Deadpan cube-toaster sidekick
    bot = [(x_bot - 38 * s, fy - 12 * s), (x_bot - 38 * s, fy - 102 * s), (x_bot + 38 * s, fy - 102 * s), (x_bot + 38 * s, fy - 12 * s)]
    draw_boiling_poly(c, bot, fill="#9BA6B8", stroke=ink, width=w, t=t, seed=21)
    c.rect(x_bot - 22 * s, fy - 80 * s, 44 * s, 16 * s, fill="#24193B", stroke=ink, width=3.5 * s)
    if shock:
        c.circle(x_bot - 12 * s, fy - 52 * s, 6 * s, fill="#FFFFFF", stroke=ink, width=2.5 * s)
        c.circle(x_bot + 12 * s, fy - 52 * s, 6 * s, fill="#FFFFFF", stroke=ink, width=2.5 * s)
    else:
        c.line(x_bot - 18 * s, fy - 52 * s, x_bot - 6 * s, fy - 52 * s, color=ink, width=4.0 * s)
        c.line(x_bot + 6 * s, fy - 52 * s, x_bot + 18 * s, fy - 52 * s, color=ink, width=4.0 * s)


def _draw_portal(c, cx: float, cy: float, rx: float, ry: float, t: float) -> None:
    s = c.scale
    ink = "#160F24"
    c.ellipse(cx, cy, rx * 1.08, ry * 1.08, fill="#1E7D34", stroke=ink, width=6 * s)
    c.ellipse(cx, cy, rx * 0.85, ry * 0.85, fill="#5EE848")
    c.ellipse(cx, cy, rx * 0.56, ry * 0.56, fill="#D4FF6E")
    # Swirling lime globs
    for k in range(8):
        ang = t * 3.8 + k * (math.tau / 8)
        gx = cx + math.cos(ang) * rx * 0.62
        gy = cy + math.sin(ang) * ry * 0.62
        c.circle(gx, gy, (10 + 4 * math.sin(t * 5 + k)) * s, fill="#B9FF5E", stroke=ink, width=3 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#E9DEC4")
    fy = c.h * 0.74
    c.rect(0, fy, c.w, c.h - fy, fill="#B99F80")
    c.line(0, fy, c.w, fy, color="#160F24", width=6 * s)
    _draw_duo(c, c.w * 0.34, c.w * 0.58, fy, lt, shock=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.22, c.h * 0.11, c.w * 0.56, 128 * s, fill=(36, 25, 59, int(240 * ta)), stroke=(125, 249, 68, int(255 * ta)), width=4 * s, radius=10 * s)
    c.text("पोर्टल टोस्ट मिशन", c.w * 0.5, c.h * 0.155, size=50, color="#F6FFE0", role="hi_sans", bold=True, alpha=ta, track_id="sf_t_hi")
    c.text("PORTAL TOAST RUN", c.w * 0.5, c.h * 0.218, size=25, color="#87FF65", role="en_sans", bold=True, alpha=ta, track_id="sf_t_en")


def scene_portal(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#E4D7BE")
    fy = c.h * 0.74
    c.rect(0, fy, c.w, c.h - fy, fill="#B99F80")
    c.line(0, fy, c.w, fy, color="#160F24", width=6 * s)
    u = eo(seg(lt, 0.1, 0.85))
    _draw_portal(c, c.w * 0.68, fy - 140 * s, 118 * s * u, 168 * s * u, lt)
    _draw_duo(c, c.w * 0.28, c.w * 0.44, fy, lt + 4.5, shock=True)


def scene_donut_world(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F3B8CE")  # one distinct palette per dimension
    fy = c.h * 0.75
    c.rect(0, fy, c.w, c.h - fy, fill="#C77DA1")
    c.line(0, fy, c.w, fy, color="#160F24", width=6 * s)
    for k in range(5):
        dx = c.w * (0.15 + k * 0.18)
        dy = c.h * 0.24 + math.sin(lt * 2.5 + k * 1.4) * 32 * s
        c.circle(dx, dy, 46 * s, fill="#FFE6A7", stroke="#160F24", width=5 * s)
        c.circle(dx, dy, 16 * s, fill="#F3B8CE", stroke="#160F24", width=4 * s)
    _draw_duo(c, c.w * 0.36, c.w * 0.60, fy, lt + 9.0, shock=False)


def scene_home(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#E9DEC4")
    fy = c.h * 0.74
    c.rect(0, fy, c.w, c.h - fy, fill="#B99F80")
    c.line(0, fy, c.w, fy, color="#160F24", width=6 * s)
    _draw_duo(c, c.w * 0.34, c.w * 0.56, fy, lt + 13.5, shock=False)
    # Burnt black toast resting triumphantly on plate
    c.ellipse(c.w * 0.74, fy - 12 * s, 54 * s, 16 * s, fill="#FFFFFF", stroke="#160F24", width=4.5 * s)
    c.rect(c.w * 0.715, fy - 58 * s, 48 * s, 48 * s, fill="#241C18", stroke="#160F24", width=4.5 * s, radius=6 * s)


film.scene("open", 4.5, scene_open)
film.scene("portal", 4.5, scene_portal)
film.scene("donut_world", 4.5, scene_donut_world)
film.scene("home", 5.0, scene_home)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
