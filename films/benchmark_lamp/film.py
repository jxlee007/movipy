"""Pass 2 Benchmark Short (36s, silent --tts none): Blueprint of a Broken Clock / टूटी घड़ी का नक्शा.

Uses the dedicated `blueprint` style (`woodwind` sound role), recurring `StoryMotif`
parameters, causal Therefore/But scene transitions matching `shot_graph.json`,
and equal-power J-cuts (`audio_lead_sec`).
"""
from __future__ import annotations

import math

from movipy import Film, gl3d

film = Film(
    title_hi="टूटी घड़ी का नक्शा",
    title_en="Blueprint of a Broken Clock",
    style="blueprint",
    dur=36.0,
)

film.motif("gear_alignment", start=0.15, end=1.0, description="Concentric tooth alignment to meridian")
film.motif("ink_tension", start=0.25, end=0.85, description="Crosshair vibration and line glow")

INK = "#f4f7fb"
CYAN = "#67d7ff"
GOLD = "#f2c15f"
RED = "#ff6b6b"
GRID = "#1c4b82"
BG = "#0c2544"


def _blueprint_grid(c, t: float, pulse: float = 0.0) -> None:
    c.clear(BG)
    step = int(max(24, c.w // 24))
    for x in range(0, c.w, step):
        c.line(x, 0, x, c.h, stroke=GRID, width=1.0)
    for y in range(0, c.h, step):
        c.line(0, y, c.w, y, stroke=GRID, width=1.0)
    # Border drafting frame & ticks
    m = 28 * c.scale
    c.rect(m, m, c.w - 2 * m, c.h - 2 * m, stroke=INK, width=2.0 * c.scale)
    cx, cy = c.w * 0.5, c.h * 0.48
    c.line(m, cy, c.w - m, cy, stroke=CYAN, width=1.0 * c.scale)
    c.line(cx, m, cx, c.h - m, stroke=CYAN, width=1.0 * c.scale)
    if pulse > 0.0:
        r = (140 + 28 * math.sin(t * 6.0) * pulse) * c.scale
        c.circle(cx, cy, r, stroke=GOLD, width=1.4 * c.scale)


def _gear(c, cx: float, cy: float, r: float, teeth: int, angle: float, col: str = INK, missing_idx: int | None = None) -> None:
    c.circle(cx, cy, r, stroke=col, width=2.4 * c.scale)
    c.circle(cx, cy, r * 0.72, stroke=CYAN, width=1.4 * c.scale)
    for i in range(teeth):
        if missing_idx is not None and i == missing_idx:
            continue
        a = angle + (i / teeth) * math.tau
        x0, y0 = cx + math.cos(a) * r, cy + math.sin(a) * r
        x1, y1 = cx + math.cos(a) * (r + 16 * c.scale), cy + math.sin(a) * (r + 16 * c.scale)
        c.line(x0, y0, x1, y1, stroke=col, width=4.0 * c.scale)


def _draw_s01(c, lt: float, dur: float) -> None:
    u = lt / max(1e-4, dur)
    _blueprint_grid(c, lt, pulse=0.2)
    cx, cy = c.w * 0.5, c.h * 0.48
    slip = -0.18 * (u ** 2)
    _gear(c, cx, cy, 125 * c.scale, 16, slip, col=INK, missing_idx=3)
    gl3d.draw_cube_3d(c, center=(-2.2, 0.0, 0.0), size=0.9, yaw=0.45 + slip, pitch=0.32, color="#23578f", wire=CYAN)
    # Hands frozen near 11:59
    c.line(cx, cy, cx - 8 * c.scale, cy - 95 * c.scale, stroke=GOLD, width=4.0 * c.scale)
    c.line(cx, cy, cx - 22 * c.scale, cy - 72 * c.scale, stroke=INK, width=5.5 * c.scale)


def _draw_s02(c, lt: float, dur: float) -> None:
    u = lt / max(1e-4, dur)
    _blueprint_grid(c, lt, pulse=0.65)
    cx, cy = c.w * 0.5, c.h * 0.48
    zoom = 1.0 + 0.45 * u
    _gear(c, cx, cy, 145 * c.scale * zoom, 16, -0.18, col=CYAN, missing_idx=3)
    # Highlight snapped pin site
    px, py = cx + 108 * c.scale * zoom, cy - 92 * c.scale * zoom
    c.circle(px, py, (28 + 8 * math.sin(lt * 8.0)) * c.scale, stroke=RED, width=3.0 * c.scale)
    c.line(px - 22 * c.scale, py - 22 * c.scale, px + 22 * c.scale, py + 22 * c.scale, stroke=RED, width=2.4 * c.scale)


def _draw_s03(c, lt: float, dur: float) -> None:
    u = lt / max(1e-4, dur)
    _blueprint_grid(c, lt, pulse=0.95)
    cx, cy = c.w * 0.5, c.h * 0.48
    pts = []
    turns = 5.5 + 2.0 * u
    for i in range(90):
        f = i / 89.0
        ang = f * turns * math.tau + lt * (2.0 + 4.0 * u)
        rad = (18 + f * 120) * c.scale
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    for i in range(len(pts) - 1):
        col = RED if u > 0.65 and i % 3 == 0 else GOLD
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], stroke=col, width=2.6 * c.scale)


def _draw_s04(c, lt: float, dur: float) -> None:
    u = lt / max(1e-4, dur)
    ease = 1.0 - (1.0 - min(1.0, u)) ** 3
    _blueprint_grid(c, lt, pulse=0.55 * (1.0 - ease * 0.5))
    cx, cy = c.w * 0.5, c.h * 0.48
    _gear(c, cx - 108 * c.scale, cy, 98 * c.scale, 12, 0.0, col=INK)
    _gear(c, cx + 108 * c.scale, cy, 98 * c.scale, 12, 0.26, col=INK)
    shim_y = cy - (180 * (1.0 - ease)) * c.scale
    c.rect(cx - 18 * c.scale, shim_y - 36 * c.scale, 36 * c.scale, 72 * c.scale, fill="#d9ecff", stroke=GOLD, width=2.4 * c.scale)


def _draw_s05(c, lt: float, dur: float) -> None:
    u = lt / max(1e-4, dur)
    _blueprint_grid(c, lt, pulse=0.35)
    cx, cy = c.w * 0.5, c.h * 0.48
    ang = lt * (1.2 + 0.6 * u)
    _gear(c, cx - 110 * c.scale, cy, 100 * c.scale, 12, ang, col=CYAN)
    _gear(c, cx + 110 * c.scale, cy, 100 * c.scale, 12, -ang + 0.26, col=GOLD)
    gl3d.draw_cube_3d(c, center=(0.0, 0.0, 0.0), size=1.05, yaw=ang, pitch=0.38, color="#2e72b5", wire=INK)


def _draw_s06(c, lt: float, dur: float) -> None:
    u = lt / max(1e-4, dur)
    _blueprint_grid(c, lt, pulse=0.12 * (1.0 - u))
    cx, cy = c.w * 0.5, c.h * 0.48
    _gear(c, cx, cy, 138 * c.scale, 16, lt * 0.55, col=INK)
    _gear(c, cx, cy, 86 * c.scale, 12, -lt * 0.9, col=CYAN)
    # Midnight alignment
    c.line(cx, cy, cx, cy - 112 * c.scale, stroke=GOLD, width=4.6 * c.scale)
    c.line(cx, cy, cx, cy - 78 * c.scale, stroke=INK, width=5.6 * c.scale)


film.scene(
    "silence",
    6.0,
    draw=_draw_s01,
    shot_id="s01_silence",
    shot_size="WS",
    incoming_state="clock tower halted at 11:59",
    visual_turn="But the escapement wheel suddenly slips back one tooth.",
    outgoing_state="drift begins inside main housing",
    hi="रात ग्यारह उनसठ पर, पूरी मीनार की धड़कन थम गई।",
    en="At 11:59 PM, the heartbeat of the entire tower froze.",
    audio_lead_sec=0.0,
    seed=1001,
    score=[(0.0, "woodwind", "D4", 2.4, 0.55, -0.2), (2.8, "bass", "D2", 2.8, 0.6, 0.0)],
)
film.scene(
    "fracture",
    6.0,
    draw=_draw_s02,
    shot_id="s02_fracture",
    shot_size="CU",
    incoming_state="drift begins inside main housing",
    visual_turn="Therefore the blueprint zoom exposes a snapped brass pin.",
    outgoing_state="broken pin isolated on crosshair",
    hi="इसीलिए नक्शे की रेखाओं ने एक टूटी पीतल की कील खोज निकाली।",
    en="Therefore the drafting lines isolated one snapped brass pin.",
    audio_lead_sec=0.6,
    seed=1002,
    score=[(0.0, "woodwind", "F4", 2.0, 0.62, 0.15), (2.2, "woodwind", "E4", 2.2, 0.58, -0.15)],
)
film.scene(
    "overload",
    6.0,
    draw=_draw_s03,
    shot_id="s03_overload",
    shot_size="MS",
    incoming_state="broken pin isolated on crosshair",
    visual_turn="But the mainspring coil keeps storing unspent torque.",
    outgoing_state="overloaded spring threatens frame",
    hi="लेकिन मुख्य कमानी अब भी रुकी हुई ऊर्जा से तनती रही।",
    en="But the mainspring kept coiling with unspent torque.",
    audio_lead_sec=0.5,
    seed=1003,
    score=[(0.0, "bass", "A1", 2.5, 0.72, 0.0), (1.8, "woodwind", "Bb4", 2.4, 0.68, 0.2)],
)
film.scene(
    "bridge",
    6.0,
    draw=_draw_s04,
    shot_id="s04_bridge",
    shot_size="ECU",
    incoming_state="overloaded spring threatens frame",
    visual_turn="Therefore a silver shim drops cleanly into the fractured slot.",
    outgoing_state="bridge locks adjacent gears",
    hi="इसलिए एक पतला चाँदी का टुकड़ा टूटी दरार में उतरता है।",
    en="Therefore a silver shim drops cleanly into the fractured slot.",
    audio_lead_sec=0.6,
    seed=1004,
    score=[(0.0, "woodwind", "A4", 1.8, 0.65, -0.1), (2.6, "bell", "D5", 2.2, 0.7, 0.15)],
)
film.scene(
    "sync",
    6.0,
    draw=_draw_s05,
    shot_id="s05_sync",
    shot_size="WS",
    incoming_state="bridge locks adjacent gears",
    visual_turn="इसलिए सभी दांत एक साथ धड़कते हुए सही अक्ष पर लौटते हैं।",
    outgoing_state="all rings synchronized on meridian",
    hi="अब हर पहिया एक ही लय और अक्ष में घूमने लगा।",
    en="Every ring now turns along one shared meridian.",
    audio_lead_sec=0.4,
    seed=1005,
    score=[(0.0, "woodwind", "F#4", 2.4, 0.66, -0.2), (2.4, "woodwind", "A4", 2.6, 0.68, 0.2)],
)
film.scene(
    "midnight",
    6.0,
    draw=_draw_s06,
    shot_id="s06_midnight",
    shot_size="EWS",
    incoming_state="all rings synchronized on meridian",
    visual_turn="Therefore midnight strikes and the blueprint settles into calm blue.",
    outgoing_state="tower ticking smoothly past 12:00",
    hi="बारह बजे की गूँज के साथ, नक्शा फिर से शांत नीले रंग में ढल गया।",
    en="Therefore midnight strikes, and the blueprint settles into calm blue.",
    audio_lead_sec=0.5,
    seed=1006,
    score=[(0.0, "bell", "D4", 3.8, 0.78, 0.0), (1.2, "woodwind", "D5", 4.0, 0.56, 0.0)],
)

film.cue(0.4, 5.4, "रात ग्यारह उनसठ पर, पूरी मीनार की धड़कन थम गई।", "At 11:59 PM, the heartbeat of the entire tower froze.")
film.cue(6.4, 11.4, "इसीलिए नक्शे की रेखाओं ने एक टूटी पीतल की कील खोज निकाली।", "Therefore the drafting lines isolated one snapped brass pin.")
film.cue(12.4, 17.4, "लेकिन मुख्य कमानी अब भी रुकी हुई ऊर्जा से तनती रही।", "But the mainspring kept coiling with unspent torque.")
film.cue(18.4, 23.4, "इसलिए एक पतला चाँदी का टुकड़ा टूटी दरार में उतरता है।", "Therefore a silver shim drops cleanly into the fractured slot.")
film.cue(24.4, 29.4, "अब हर पहिया एक ही लय और अक्ष में घूमने लगा।", "Every ring now turns along one shared meridian.")
film.cue(30.4, 35.2, "बारह बजे की गूँज के साथ, नक्शा शांत नीले रंग में ढल गया।", "Therefore midnight strikes, and the blueprint settles calm.")

if __name__ == "__main__":
    film.cli("out/benchmark_lamp.mp4")
