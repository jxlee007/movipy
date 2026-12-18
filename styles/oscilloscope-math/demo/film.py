"""Oscilloscope Math — Lissajous 3:4 Harmony (P31 green beam #4DFF88, white-hot head #E6FFEC, STOP amber cursors #FFB547)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.film_light import draw_scope_graticule

STYLE = "oscilloscope-math"

film = Film(
    title_hi="लिसाजू लय · 3:4 अनुपात",
    title_en="LISSAJOUS 3:4 · P31 SCOPE",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "फॉस्फर स्क्रीन पर इलेक्ट्रॉन किरण एक शुद्ध साइन तरंग खींचती है।", "Electron beam writes a pure harmonic sine across P31 green graticule.")
film.cue(4.8, 9.2, "दूसरी लंबवत आवृत्ति जुड़ते ही 3:4 लिसाजू आकृति घूमने लगती है।", "Vertical 4:3 phase locks in — spinning parametric beam with afterglow.")
film.cue(9.6, 13.8, "STOP मोड पर संकेत जमता है और एम्बर कर्सर शिखर वोल्टेज नापते हैं।", "STOP freezes signal: amber measurement cursors verify ΔV = 1.62 V.")
film.cue(14.2, 18.2, "पॉवर-ऑफ़ होते ही पूरा वक्र बीच में एक चमकते बिंदु में सिमट जाता है।", "Power-off collapses trace cleanly to horizontal line and phosphor dot.")

# Pure harmonic synth tones tracking beam harmonic + STOP silence + zap off
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.75:
        continue  # STOP dead silence moment
    p = [57, 64, 69, 72, 76, 72, 69, 64][i % 8]
    film.note(t0, "bell", p, dur=0.22, vel=0.35, pan=-0.18 if i % 2 == 0 else 0.18)
    if i % 4 == 0:
        film.note(t0, "sub", 45, dur=0.68, vel=0.45)

film.hit("relay_click", at=4.8, gain=0.58)
film.hit("relay_click", at=9.5, gain=0.62)
film.hit("hud_lock", at=10.2, gain=0.48)
film.hit("scope_zap", at=17.4, gain=0.65)


def _draw_lissajous(c, rx_f: float, ry_f: float, phase: float, frozen: bool, amp_v: float = 1.0) -> tuple[float, float]:
    s = c.scale
    cx, cy = c.w * 0.50, c.h * 0.46
    rx, ry = c.w * 0.28 * amp_v, c.h * 0.28 * amp_v
    steps = 220
    pts = []
    for k in range(steps + 1):
        u = (k / steps) * math.tau
        px = cx + math.sin(rx_f * u + phase) * rx
        py = cy + math.sin(ry_f * u) * ry
        pts.append((px, py))
    # Afterglow soft layers + beam trace + white-hot tip
    c.polyline(pts, color=parse_color("#4DFF88", 0.22), width=10.0 * s)
    c.polyline(pts, color="#4DFF88", width=3.0 * s)
    head = pts[int((phase * 35) % len(pts))]
    c.circle(head[0], head[1], 14 * s, fill=(77, 255, 136, 48))
    c.circle(head[0], head[1], 5 * s, fill="#E6FFEC")
    return head


def _draw_readouts(c, ratio_txt: str, phase_val: float, run_state: str = "RUN") -> None:
    c.text(f"CH1: 500 mV/DIV   MODE: {run_state}", c.w * 0.20, c.h * 0.08, size=18, color="#8DFFB0", role="mono", bold=True, shadow=None, pass_check=True)
    c.text(f"RATIO = {ratio_txt}   PHI = {phase_val:.2f} rad", c.w * 0.78, c.h * 0.08, size=18, color="#8DFFB0", role="mono", bold=True, shadow=None, pass_check=True)


def scene_sine(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_scope_graticule(c)
    pts = [(c.w * (0.14 + 0.72 * (k / 140)), c.h * 0.46 - math.sin((k / 140) * math.tau * 2 + lt * 3.0) * c.h * 0.20) for k in range(141)]
    c.polyline(pts, color=parse_color("#4DFF88", 0.22), width=10 * s)
    c.polyline(pts, color="#4DFF88", width=3.0 * s)
    c.circle(pts[-1][0], pts[-1][1], 5 * s, fill="#E6FFEC")
    _draw_readouts(c, "1:1", lt * 1.2, "RUN")
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("लिसाजू लय · 3:4 अनुपात", c.w * 0.50, c.h * 0.18, size=40, color="#E6FFEC", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="om_hi")
        c.text("LISSAJOUS 3:4 · P31 PHOSPHOR", c.w * 0.50, c.h * 0.24, size=20, color="#4DFF88", role="mono", bold=True, alpha=ta, shadow=None, track_id="om_en")


def scene_lissajous(c, lt: float, sd: float) -> None:
    draw_scope_graticule(c, fine_alpha=0.65)
    _draw_lissajous(c, 3.0, 4.0, lt * 1.8, frozen=False)
    _draw_readouts(c, "3:4", lt * 1.8, "RUN")


def scene_stop_measure(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_scope_graticule(c, fine_alpha=0.80)
    _draw_lissajous(c, 3.0, 4.0, 1.57, frozen=True)
    _draw_readouts(c, "3:4", 1.57, "STOP")
    # CH2 Amber measurement cursors (#FFB547)
    y_top, y_bot = c.h * 0.18, c.h * 0.74
    c.line(c.w * 0.16, y_top, c.w * 0.84, y_top, color="#FFB547", width=2.0 * s)
    c.line(c.w * 0.16, y_bot, c.w * 0.84, y_bot, color="#FFB547", width=2.0 * s)
    c.arrow(c.w * 0.82, y_bot, c.w * 0.82, y_top, color="#FFB547", width=2.4 * s)
    c.text("ΔV = 1.62 V (PEAK)", c.w * 0.74, y_top - 22 * s, size=19, color="#FFB547", role="mono", bold=True, shadow=None, pass_check=True)


def scene_poweroff(c, lt: float, sd: float) -> None:
    draw_scope_graticule(c, fine_alpha=max(0.0, 1.0 - seg(lt, 2.8, 3.8)))
    s = c.scale
    if lt < 3.4:
        _draw_lissajous(c, 3.0, 4.0, 1.57 + lt * 0.9, frozen=False)
    elif lt < 4.2:
        u = 1.0 - eo(seg(lt, 3.4, 4.2))
        c.line(c.w * (0.5 - 0.35 * u), c.h * 0.46, c.w * (0.5 + 0.35 * u), c.h * 0.46, color="#E6FFEC", width=3.5 * s)
    else:
        c.circle(c.w * 0.50, c.h * 0.46, 16 * s * (1.0 - seg(lt, 4.2, 4.9)), fill="#E6FFEC")


film.scene("sine", 4.5, scene_sine)
film.scene("lissajous", 4.5, scene_lissajous)
film.scene("stop_measure", 4.5, scene_stop_measure)
film.scene("poweroff", 5.0, scene_poweroff)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
