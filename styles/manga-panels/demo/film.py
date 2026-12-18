"""Manga Panels — Crimson Origami Crane (only #F3F0E8 paper, #121212 G-pen ink, Ben-Day screentone & one #D62828 vermilion spot)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.cartoons_games import draw_manga_screentone, draw_speedlines_radial

STYLE = "manga-panels"

film = Film(
    title_hi="एक सिंदूरी सारस",
    title_en="CRIMSON CRANE · KOMA",
    style=STYLE,
    dur=18.5,
    still_t=11.2,
)

film.cue(0.4, 4.4, "ट्रेन के दरवाज़े खुलने से पहले — कागज़ का एक लाल सारस उड़ता है।", "Before train doors shut, one vermilion paper crane takes flight.")
film.cue(4.8, 9.2, "दाएँ से बाएँ पैनल खुलते हैं — तेज़ रफ़्तार और स्क्रीनटोन की गूँज!", "Panels snap open right-to-left — Ben-Day dots and speedlines rush.")
film.cue(9.6, 13.8, "नज़र केंद्र में टिकती है — सारा शोर थमकर सिंदूरी लक्ष्य पर जुड़ता है।", "Focus lines lock onto the single crimson crane in mid-air.")
film.cue(14.2, 18.2, "दोहरे पन्ने का अंत — हथेली में सुरक्षित कागज़ी पंख।", "Double-page manga spread — the vermilion crane caught gently in hand.")

# 150 BPM tense percussive shamisen/synth-snare pulse
_koto = [57, 60, 64, 67, 69, 67, 64, 60]
for i in range(44):
    t0 = i * 0.40
    if 12.6 <= t0 <= 13.9:
        continue  # sharp heartbeat silence before catch
    p = _koto[i % len(_koto)]
    film.note(t0, "koto", p, dur=0.18, vel=0.52, pan=-0.2 if i % 2 == 0 else 0.2)
    if i % 4 == 0:
        film.note(t0, "sub", p - 24, dur=0.28, vel=0.58)

for t_p in (4.8, 5.7, 6.6, 9.6, 14.3):
    film.hit("clack", at=t_p, gain=0.60)
film.hit("sword_slash", at=10.4, gain=0.68)
film.hit("pop", at=14.6, gain=0.58)


def _draw_crane(c, cx: float, cy: float, sc: float, wing_flap: float = 0.0) -> None:
    s = c.scale * sc
    red = "#D62828"
    ink = "#121212"
    wy = math.sin(wing_flap) * 18 * s
    c.polygon([(cx - 46 * s, cy - 12 * s - wy), (cx - 4 * s, cy - 4 * s), (cx - 12 * s, cy + 16 * s)], fill=red, stroke=ink, width=3.0 * s)
    c.polygon([(cx + 46 * s, cy - 16 * s - wy), (cx + 8 * s, cy - 4 * s), (cx + 12 * s, cy + 16 * s)], fill=red, stroke=ink, width=3.0 * s)
    c.polygon([(cx - 18 * s, cy + 8 * s), (cx, cy - 26 * s), (cx + 22 * s, cy + 10 * s), (cx, cy + 24 * s)], fill="#EC3B3B", stroke=ink, width=3.2 * s)
    c.polygon([(cx + 16 * s, cy - 10 * s), (cx + 44 * s, cy - 30 * s), (cx + 28 * s, cy - 4 * s)], fill=red, stroke=ink, width=2.8 * s)


def _draw_panel(c, x: float, y: float, w: float, h: float, tone: bool = True) -> None:
    s = c.scale
    c.rect(x, y, w, h, fill="#F3F0E8", stroke="#121212", width=4.5 * s)
    if tone:
        draw_manga_screentone(c, x + 4 * s, y + 4 * s, x + w - 4 * s, y + h - 4 * s, spacing=13.0, radius=2.7, ink="#121212", alpha=0.22)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F3F0E8")
    # Big dramatic vertical opening panel on right, narrow title panel on left
    _draw_panel(c, c.w * 0.44, c.h * 0.08, c.w * 0.46, c.h * 0.68, tone=True)
    # Station silhouettes in black G-pen ink
    c.rect(c.w * 0.46, c.h * 0.56, c.w * 0.42, c.h * 0.18, fill="#121212")
    _draw_crane(c, c.w * 0.67, c.h * 0.34 + math.sin(lt * 4) * 14 * s, 1.35, lt * 6)
    _draw_panel(c, c.w * 0.10, c.h * 0.14, c.w * 0.30, c.h * 0.48, tone=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("एक सिंदूरी सारस", c.w * 0.25, c.h * 0.32, size=40, color="#121212", role="hi_sans", bold=True, alpha=ta, track_id="mg_t_hi")
    c.text("CRIMSON CRANE", c.w * 0.25, c.h * 0.40, size=24, color="#D62828", role="en_sans", bold=True, alpha=ta, track_id="mg_t_en")


def scene_koma_rush(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F3F0E8")
    # 3 right-to-left dynamic panels opening on beat
    panels = [
        (c.w * 0.64, c.h * 0.09, c.w * 0.27, c.h * 0.66, 0.0),
        (c.w * 0.36, c.h * 0.09, c.w * 0.25, c.h * 0.34, 0.9),
        (c.w * 0.10, c.h * 0.14, c.w * 0.23, c.h * 0.58, 1.8),
    ]
    for idx, (px, py, pw, ph, t_start) in enumerate(panels):
        if lt >= t_start:
            _draw_panel(c, px, py, pw, ph, tone=(idx != 1))
            if idx == 0:
                draw_speedlines_radial(c, px + pw * 0.5, py + ph * 0.45, 40 * s, ph * 0.6, count=24, t=lt, color="#121212", alpha=0.8)
                _draw_crane(c, px + pw * 0.5, py + ph * 0.45, 1.1, lt * 8)
            elif idx == 1:
                c.text("SNAP!", px + pw * 0.5, py + ph * 0.5, size=48, color="#121212", role="en_sans", bold=True, pass_check=True)
            else:
                # Sharp eyes silhouette in G-pen ink
                c.polygon([(px + 24 * s, py + ph * 0.48), (px + pw - 24 * s, py + ph * 0.36), (px + pw - 20 * s, py + ph * 0.56)], fill="#121212")
                c.circle(px + pw * 0.52, py + ph * 0.48, 10 * s, fill="#F3F0E8")


def scene_focus_lock(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F3F0E8")
    # 4-panel explosive manga spread centered on focus-line lock
    _draw_panel(c, c.w * 0.10, c.h * 0.08, c.w * 0.80, c.h * 0.68, tone=True)
    cx, cy = c.w * 0.52, c.h * 0.42
    draw_speedlines_radial(c, cx, cy, 92 * s, c.w * 0.52, count=64, t=lt, color="#121212", alpha=0.92)
    c.circle(cx, cy, 118 * s, fill="#F3F0E8", stroke="#121212", width=4.5 * s)
    _draw_crane(c, cx, cy, 1.65, lt * 7)
    # G-pen target bracket + SFX hand-lettering callout
    c.rect(cx - 86 * s, cy - 86 * s, 172 * s, 172 * s, stroke="#D62828", width=4.5 * s)
    c.rect(c.w * 0.14, c.h * 0.165, 196 * s, 84 * s, fill="#F3F0E8", stroke="#121212", width=4.0 * s)
    c.text("LOCK!", c.w * 0.14 + 98 * s, c.h * 0.165 + 42 * s, size=52, color="#D62828", role="en_sans", bold=True, shadow=None, pass_check=True)


def scene_spread(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F3F0E8")
    # Two-page spread gutter
    _draw_panel(c, c.w * 0.08, c.h * 0.08, c.w * 0.40, c.h * 0.68, tone=True)
    _draw_panel(c, c.w * 0.52, c.h * 0.08, c.w * 0.40, c.h * 0.68, tone=False)
    # Left spread: clean cupped G-pen hand silhouette + calm vermilion crane resting safely
    hx, hy = c.w * 0.28, c.h * 0.52
    c.polygon([(hx - 95 * s, hy + 28 * s), (hx - 40 * s, hy + 8 * s), (hx + 55 * s, hy + 16 * s), (hx + 95 * s, hy + 38 * s), (hx + 30 * s, hy + 68 * s)], fill="#121212")
    _draw_crane(c, hx, hy - 26 * s, 1.35, 0.2)
    # Right spread: bold title lockup
    c.text("KOMA", c.w * 0.72, c.h * 0.34, size=66, color="#121212", role="en_sans", bold=True, track_id="mg_end_k")
    c.text("FINAL FRAME", c.w * 0.72, c.h * 0.45, size=26, color="#D62828", role="en_sans", bold=True, track_id="mg_end_sub")


film.scene("open", 4.5, scene_open)
film.scene("koma_rush", 4.5, scene_koma_rush)
film.scene("focus_lock", 4.5, scene_focus_lock)
film.scene("spread", 5.0, scene_spread)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
