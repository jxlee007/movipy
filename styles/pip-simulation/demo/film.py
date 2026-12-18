"""Blob Simulation — Pip Speed Trait Evolution (warm paper #ECE6DA board, mochi flocked Pips in cobalt->butter ramp, mint #4FBF8F food, chart bars)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_mochi_pip, draw_pip_board
from movipy.math import lerp

STYLE = "pip-simulation"

film = Film(
    title_hi="पिप विकास प्रयोग",
    title_en="PIP TRAIT · GEN 01 TO 04",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "कागज के लैब बोर्ड पर नीले और पीले पिप जीव हरे दाने इकट्ठा करने दौड़ते हैं।", "Flocked Pips hop across the paper grid racing toward fresh mint food.")
film.cue(4.8, 9.2, "सुस्त नीला पिप भोजन से चूककर थकान में स्लेटी रंग का पड़ने लगता है।", "Slower cobalt Pip drains energy mid-run and fades toward spent grey.")
film.cue(9.6, 13.8, "चौथी पीढ़ी में तेज़ सुनहरे पिप की संख्या 3 से बढ़कर 11 हो जाती है।", "Generation 4 wave: fast butter-yellow Pips surge from 3 to 11 individuals.")
film.cue(14.2, 18.2, "अंतिम परिणाम में हर पिप खुद बोर्ड पर छपे बार चार्ट की स्लॉट में खड़ा होता है।", "Pips march into printed board bars — population distribution crystal clear.")

# Warm mallets only (marimba, vibraphone, glockenspiel — no piano/drums)
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "marimba", [60, 64, 67, 72][i % 4], dur=0.22, vel=0.38, pan=-0.16 if i % 2 == 0 else 0.16)
    if i % 4 == 2:
        film.note(t0, "glockenspiel", [76, 79, 84, 88][i % 4], dur=0.26, vel=0.34, pan=0.22)

film.hit("pop", at=0.45, gain=0.55)
film.hit("step", at=5.0, gain=0.50)
film.hit("coin_pickup", at=9.9, f0=880.0, gain=0.58)
film.hit("bell_chime", at=15.0, f0=659.25, gain=0.56)

_TEAM_COLS = ["#4A6FE3", "#8B67D6", "#E0607E", "#F2604A", "#F6BE45"]


def _draw_top_stat(c, gen_txt: str, big_num: str, sub_txt: str) -> None:
    s = c.scale
    c.text(gen_txt, c.w * 0.18, 48 * s, size=16, color="#262A3B", role="mono", bold=True, shadow=None, pass_check=True)
    c.text(big_num, c.w * 0.50, 48 * s, size=48, color="#262A3B", role="en_sans", bold=True, shadow=None, pass_check=True)
    c.text(sub_txt, c.w * 0.80, 48 * s, size=16, color="#4FBF8F", role="mono", bold=True, shadow=None, pass_check=True)


def scene_bean_rain(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_pip_board(c)
    for k, (bx, by) in enumerate(((0.32, 0.34), (0.48, 0.44), (0.64, 0.32), (0.58, 0.56), (0.38, 0.58))):
        c.circle(c.w * bx, c.h * by, 10 * s, fill="#4FBF8F", stroke="#262A3B", width=1.8 * s)
    for k in range(6):
        ang = lt * 1.4 + k * 1.1
        px = c.w * (0.24 + k * 0.10) + math.cos(ang) * 28 * s
        py = c.h * (0.38 + (k % 2) * 0.16)
        draw_mochi_pip(c, px, py, 28, _TEAM_COLS[k % 5], hop_u=lt * 2.2 + k * 0.3, mood="happy")
    _draw_top_stat(c, "GEN 01 · FORAGING", "18 PIPS", "SEED 42 · LIVE")


def scene_running_dry(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_pip_board(c)
    # Slow cobalt Pip vs fast butter Pip racing to mint bean at 0.72
    c.circle(c.w * 0.72, c.h * 0.44, 14 * s, fill="#4FBF8F", stroke="#262A3B", width=2.2 * s)
    u = eo(seg(lt, 0.2, 2.5))
    draw_mochi_pip(c, lerp(c.w * 0.24, c.w * 0.70, u), c.h * 0.34, 34, "#F6BE45", hop_u=lt * 3.0, mood="happy")
    # Cobalt Pip stops & drains to spent grey
    draw_mochi_pip(c, lerp(c.w * 0.24, c.w * 0.46, min(1.0, u * 1.3)), c.h * 0.54, 34, "#B9B2A6" if u > 0.6 else "#4A6FE3", hop_u=0.0 if u > 0.6 else lt * 1.6, mood="sleepy" if u > 0.6 else "happy")
    _draw_top_stat(c, "TRAIT · SPEED", "0.42", "ENERGY DEPLETED")


def scene_gen4_wave(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_pip_board(c)
    for idx in range(11):
        col = "#F6BE45" if idx < 8 else "#F2604A"
        px = c.w * (0.18 + (idx % 6) * 0.12)
        py = c.h * (0.32 + (idx // 6) * 0.22)
        draw_mochi_pip(c, px, py, 30, col, hop_u=lt * 2.5 + idx * 0.2, mood="happy")
    c.circle(c.w * 0.74, c.h * 0.52, 12 * s, fill="#4FBF8F", stroke="#262A3B", width=2.0 * s)
    _draw_top_stat(c, "GEN 04 · VERDICT", "11 FAST", "+267% SHARE")


def scene_pips_in_chart(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_pip_board(c)
    # 5 printed bar columns on board with Pips standing inside their own counts
    counts = [1, 2, 3, 5, 8]
    for b_idx, cnt in enumerate(counts):
        bx = c.w * (0.20 + b_idx * 0.15)
        bw = 94 * s
        c.rect(bx - bw * 0.5, c.h * 0.66, bw, 28 * s, fill="#E0D7C7", stroke="#262A3B", width=1.6 * s)
        for p_idx in range(min(cnt, 4)):
            draw_mochi_pip(c, bx, c.h * (0.60 - p_idx * 0.09), 22, _TEAM_COLS[b_idx], hop_u=0.0, mood="happy")
        c.text(f"{cnt}", bx, c.h * 0.71, size=18, color="#262A3B", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_top_stat(c, "DISTRIBUTION · GEN 04", "8 BUTTER", "PIPS AS DATA")


film.scene("rain", 4.5, scene_bean_rain)
film.scene("dry", 4.5, scene_running_dry)
film.scene("wave", 4.5, scene_gen4_wave)
film.scene("chart", 5.0, scene_pips_in_chart)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
