"""60s Spy Title Sequence (60s जासूसी टाइटल) — The Velvet Cipher: 4-ink cut-paper credit stairs & rooftop pursuit."""
from __future__ import annotations

from movipy import Film, eo, fx, lerp, seg

STYLE = "spy-titles"
DUR = 18.5
CREAM = "#F3ECD8"
ORANGE = "#E05224"
TEAL = "#1D5B66"
INK = "#111111"

film = Film(title_hi="मखमली कूट", title_en="The Velvet Cipher", style=STYLE, dur=DUR, still_t=8.6)

film.cue(0.5, 4.4, "चोरी हुई चाबी के पीछे एक एजेंट की सीधी दौड़।", "An agent dashes across credits carved straight into stairs.")
film.cue(5.0, 9.5, "छतों के ऊपर चार रंगों के काग़ज़ में तेज़ पीछा।", "Cut-paper silhouettes leap across burnt-orange rooftops.")
film.cue(9.9, 13.8, "तिजोरी के ताले में चाबी घूमती है — पीतल का धमाका!", "The brass key locks the safe — sharp horns strike the cut!")
film.cue(14.3, 18.0, "खुलता है असली शीर्षक — 'द वेलवेट साइफ़र'!", "Diagonal grids part around the key to lock the film title.")

for k, p in enumerate(("E2", "G2", "A2", "A#2", "B2", "E2")):
    film.note(0.4 + k * 0.65, "upright_bass", p, dur=0.55, vel=0.80, pan=-0.1)
    film.note(5.0 + k * 0.65, "brass", ("E3", "G3", "B3", "E4", "D4", "B3")[k], dur=0.45, vel=0.68, pan=0.2)
for k, p in enumerate(("E3", "B3", "E4", "G4")):
    film.note(14.3 + k * 0.55, "brass", p, dur=1.2, vel=0.75, pan=0.0)

film.hit("brass_stab", at=0.6, f0=196.0, gain=0.58)
film.hit("brass_stab", at=5.0, f0=220.0, gain=0.60)
film.hit("clack", at=9.9, pitch=1.2, gain=0.58)
film.hit("brass_stab", at=14.3, f0=246.9, d=0.75, gain=0.70)


def _draw_agent(c, x: float, y: float, stride: float, col: str = INK) -> None:
    s = c.scale
    c.polygon([(x - 16 * s, y - 92 * s), (x + 22 * s, y - 92 * s), (x + 12 * s, y - 106 * s), (x - 8 * s, y - 106 * s)], fill=col)
    c.circle(x, y - 82 * s, 11 * s, fill=col)
    c.polygon([(x - 14 * s, y - 70 * s), (x + 16 * s, y - 70 * s), (x + 26 * s, y - 18 * s), (x - 24 * s, y - 18 * s)], fill=col)
    leg_off = stride * 18 * s
    c.line(x - 6 * s, y - 18 * s, x - 14 * s - leg_off, y + 18 * s, color=col, width=7.5 * s)
    c.line(x + 6 * s, y - 18 * s, x + 18 * s + leg_off, y + 18 * s, color=col, width=7.5 * s)


def _draw_key(c, cx: float, cy: float, sc: float = 1.0, col: str = "#F2B81C") -> None:
    s = c.scale * sc
    c.circle(cx - 42 * s, cy, 24 * s, fill=col, stroke=INK, width=4.0 * s)
    c.circle(cx - 42 * s, cy, 10 * s, fill=CREAM)
    c.rect(cx - 20 * s, cy - 7 * s, 82 * s, 14 * s, fill=col, stroke=INK, width=3.5 * s)
    c.rect(cx + 36 * s, cy + 7 * s, 12 * s, 16 * s, fill=col)
    c.rect(cx + 52 * s, cy + 7 * s, 10 * s, 22 * s, fill=col)


def shot_credit_stairs(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=ORANGE)
    c.polygon([(0, 0), (c.w * 0.56, 0), (c.w * 0.36, c.h), (0, c.h)], fill=CREAM)
    credits_lines = ["A LEMOLAB CAPER", "STARRING THE AGENT", "MUSIC BY SAMPLER"]
    for i, txt in enumerate(credits_lines):
        sx = 180 * s + i * 240 * s
        sy = c.h * 0.62 - i * 90 * s
        c.rect(sx, sy, 360 * s, 68 * s, fill=INK)
        c.text(txt, sx + 180 * s, sy + 34 * s, size=20, color=CREAM, role="en_sans", bold=True, track_id=f"spy_cr_{i}", shadow=None)
    step_u = eo(seg(lt, 0.3, 3.8))
    _draw_agent(c, lerp(210 * s, 720 * s, step_u), lerp(c.h * 0.60, c.h * 0.42, step_u), stride=1.0 if int(lt * 6) % 2 == 0 else -1.0)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("मखमली कूट", c.w * 0.72, c.h * 0.24, size=52, color=INK, role="hi_sans", bold=True, alpha=ta, track_id="spy_hi", shadow=None)
    c.text("THE VELVET CIPHER", c.w * 0.72, c.h * 0.33, size=24, color=CREAM, role="en_sans", bold=True, alpha=ta, track_id="spy_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.32)


def shot_rooftop_pursuit(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=TEAL)
    c.polygon([(c.w * 0.15, 0), (c.w * 0.92, 0), (c.w * 0.72, c.h), (0, c.h)], fill=ORANGE)
    for i, (rx, rw, rh) in enumerate(((120, 260, 260), (440, 300, 320), (800, 320, 280))):
        c.rect(rx * s, c.h * 0.76 - rh * s, rw * s, rh * s, fill=INK)
        c.text("DIRECTED BY CODE" if i == 1 else "CUT PAPER 1964", (rx + rw * 0.5) * s, c.h * 0.76 - rh * s + 44 * s, size=18, color=CREAM, role="mono", bold=True, track_id=f"roof_{i}", shadow=None)
    u = seg(lt, 0.0, sd)
    courier_x = lerp(c.w * 0.48, c.w * 0.84, u)
    agent_x = lerp(c.w * 0.18, c.w * 0.58, u)
    _draw_agent(c, courier_x, c.h * 0.36, stride=1.0, col=CREAM)
    _draw_key(c, courier_x + 48 * s, c.h * 0.41, sc=0.65)
    _draw_agent(c, agent_x, c.h * 0.36, stride=-1.0, col=INK)
    fx.post_pass(c, "paper", t=4.9 + lt, grain=0.32)


def shot_vault_key(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=CREAM)
    c.polygon([(0, c.h * 0.12), (c.w, c.h * 0.28), (c.w, c.h), (0, c.h * 0.82)], fill=TEAL)
    cx, cy = c.w * 0.50, c.h * 0.44
    c.circle(cx, cy, 170 * s, fill=INK, stroke=ORANGE, width=10.0 * s)
    c.circle(cx, cy, 118 * s, stroke=CREAM, width=3.0 * s)
    key_x = lerp(c.w * 0.18, cx, eo(seg(lt, 0.2, 2.2)))
    _draw_key(c, key_x, cy, sc=1.25)
    if lt > 1.8:
        c.text("UNLOCKED", cx, cy + 198 * s, size=34, color=ORANGE, role="en_sans", bold=True, track_id="spy_unlk", shadow=None)
    fx.post_pass(c, "paper", t=9.7 + lt, grain=0.32)


def shot_diagonal_title(c, lt, sd):
    c.rect(0, 0, c.w, c.h, fill=INK)
    open_u = eo(seg(lt, 0.0, 0.9))
    c.polygon([(0, 0), (c.w * 0.5 * open_u, 0), (c.w * 0.3 * open_u, c.h), (0, c.h)], fill=ORANGE)
    c.polygon([(c.w, 0), (c.w * (1.0 - 0.5 * open_u), 0), (c.w * (1.0 - 0.3 * open_u), c.h), (c.w, c.h)], fill=TEAL)
    _draw_key(c, c.w * 0.50, c.h * 0.34, sc=1.35)
    c.text("THE VELVET CIPHER", c.w * 0.50, c.h * 0.56, size=48, color=CREAM, role="en_sans", bold=True, alpha=open_u, track_id="spy_final", shadow=None)
    fx.post_pass(c, "paper", t=14.2 + lt, grain=0.32)


film.scene("credit_stairs", 4.9, shot_credit_stairs)
film.scene("rooftop_pursuit", 4.8, shot_rooftop_pursuit)
film.scene("vault_key", 4.5, shot_vault_key)
film.scene("diagonal_title", 4.3, shot_diagonal_title)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
