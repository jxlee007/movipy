"""Exploded Teardown — Pocket Synth M-21 (dark anodized hardware layers, wave keystroke, leader callouts & dimension ticks)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_iso_prism, draw_leader_callout

STYLE = "teardown"

film = Film(
    title_hi="पॉकेट सिंथ M-21 · विच्छेद",
    title_en="POCKET SYNTH · TEARDOWN",
    style=STYLE,
    dur=18.5,
    still_t=9.6,
)

film.cue(0.4, 4.4, "मैक्रो दृश्य में पॉकेट सिंथ की एक चाबी दबती है — अंदर से क्या है?", "One crisp macro keystroke opens the anodized pocket synthesizer.")
film.cue(4.8, 9.2, "शीर्ष केस, मैट पीसीबी और कॉपर कॉन्टैक्ट परत-दर-परत ऊपर उठते हैं।", "CNC shell, brushed keyplate, and green PCB lift into exploded elevation.")
film.cue(9.6, 13.8, "हर हिस्से से सीधी लीडर रेखा चिप और मिलीमीटर माप दिखाती है।", "Leader pins lock onto the DAC silicon and 14.2 mm stack thickness.")
film.cue(14.2, 18.2, "सभी छह परतें वापस बैठती हैं — साफ़ इंजीनियरिंग संतुलन।", "All six hardware planes seat flush back into the machined aluminum tray.")

_synth = [60, 67, 72, 74, 72, 67, 64, 60]
for i in range(44):
    t0 = i * 0.42
    p = _synth[i % len(_synth)]
    film.note(t0, "pulse", p, dur=0.16, vel=0.35, pan=0.2)
    if i % 4 == 0:
        film.note(t0, "sub", p - 24, dur=0.50, vel=0.48)

film.hit("key_clack", at=1.6, gain=0.68)
film.hit("whoosh", at=5.0, gain=0.46)
film.hit("hud_lock", at=9.8, gain=0.48)
film.hit("key_clack", at=15.4, gain=0.65)


def _draw_synth_stack(c, explode: float, key_press: float, labels: bool) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#111318")
    for rad, a in ((620, 10), (500, 11), (390, 12), (280, 13), (180, 14)):
        c.circle(c.w * 0.50, c.h * 0.44, rad * s, fill=(38, 46, 64, a))
    cx = c.w * 0.50
    base_y = c.h * 0.54
    # Layer 1 (Bottom): Anodized dark aluminum unibody tray
    y1 = base_y + 72 * s * explode
    draw_iso_prism(c, cx, y1, 240 * s, 145 * s, 28 * s, top_col="#2E333E", left_col="#20242C", right_col="#161920", stroke="#4C5566", width=1.6 * s)
    # Layer 2 (Middle): Matte emerald PCB + copper DAC chip
    y2 = base_y + 0 * explode
    draw_iso_prism(c, cx, y2, 232 * s, 138 * s, 10 * s, top_col="#1F6A4A", left_col="#154D35", right_col="#0E3826", stroke="#4ADE80", width=1.4 * s)
    draw_iso_prism(c, cx - 64 * s, y2 - 10 * s, 38 * s, 28 * s, 10 * s, top_col="#23252A", left_col="#121417", right_col="#D89A4B")
    # Layer 3 (Top): Brushed top deck + 4 tactile mechanical keycaps
    y3 = base_y - 96 * s * explode - 14 * s
    draw_iso_prism(c, cx, y3, 240 * s, 145 * s, 16 * s, top_col="#B8C0CC", left_col="#8892A0", right_col="#667080", stroke="#E5EAF2", width=1.5 * s)
    for k in range(4):
        kx = cx - 96 * s + k * 64 * s
        ky = y3 - 10 * s + (key_press * 8 * s if k == 1 else 0.0)
        col_top = "#E65C3A" if k == 0 else "#F3F5F8"
        draw_iso_prism(c, kx, ky, 22 * s, 18 * s, 14 * s, top_col=col_top, left_col="#A8B0BC", right_col="#7C8594")
    if labels:
        draw_leader_callout(c, cx + 100 * s, y3 - 4 * s, c.w * 0.72, y3 - 26 * s, c.w * 0.88, "ANODIZED DECK", color="#E5EAF2", dot_col="#E65C3A")
        draw_leader_callout(c, cx - 64 * s, y2 - 12 * s, c.w * 0.25, y2 - 36 * s, c.w * 0.11, "24-BIT DAC PCB", color="#7EF2B2", dot_col="#D89A4B")
        draw_leader_callout(c, cx + 135 * s, y1 + 8 * s, c.w * 0.72, y1 + 28 * s, c.w * 0.88, "CNC TRAY · 14.2 MM", color="#A8D4FF", dot_col="#4DA6FF")


def scene_touch(c, lt: float, sd: float) -> None:
    s = c.scale
    press = math.sin(seg(lt, 1.4, 2.2) * math.pi)
    _draw_synth_stack(c, explode=0.05, key_press=press, labels=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.06, c.h * 0.08, c.w * 0.44, 114 * s, fill=(18, 21, 28, int(235 * ta)), stroke=(216, 154, 75, int(245 * ta)), width=2.2 * s)
    c.text("पॉकेट सिंथ M-21", c.w * 0.28, c.h * 0.122, size=38, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="td_hi")
    c.text("POCKET SYNTH · TEARDOWN", c.w * 0.28, c.h * 0.172, size=19, color="#D89A4B", role="mono", bold=True, alpha=ta, shadow=None, track_id="td_en")


def scene_explode(c, lt: float, sd: float) -> None:
    _draw_synth_stack(c, explode=eo(seg(lt, 0.1, 1.6)), key_press=0.0, labels=(lt > 1.8))


def scene_leaders(c, lt: float, sd: float) -> None:
    _draw_synth_stack(c, explode=1.0, key_press=0.0, labels=True)


def scene_seat(c, lt: float, sd: float) -> None:
    u = 1.0 - eo(seg(lt, 0.3, 1.9))
    _draw_synth_stack(c, explode=u, key_press=0.0, labels=(u > 0.4))


film.scene("touch", 4.5, scene_touch)
film.scene("explode", 4.5, scene_explode)
film.scene("leaders", 4.5, scene_leaders)
film.scene("seat", 5.0, scene_seat)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
