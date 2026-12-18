"""Rhythm Game Show — Beat Bakery 120 BPM (flat vector, 8px ink lines, hard offset shadows, candy sets, mascot hops, PERFECT burst)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.cartoons_games import draw_candy_set, draw_toy_mascot

STYLE = "game-show"

film = Film(
    title_hi="बीट बेकरी · 120 BPM",
    title_en="BEAT BAKERY · RHYTHM SHOW",
    style=STYLE,
    dur=18.5,
    still_t=11.4,
)

film.cue(0.4, 4.4, "120 BPM ताल पर बेकरी के तीनों खिलौना-पात्र एक साथ कूदते हैं!", "1-2-3-4! Three flat-vector mascots bounce strictly on the 120 BPM grid!")
film.cue(4.8, 9.2, "राउंड 1 — कॉल-एंड-रिस्पॉन्स: पहले लीडर बजाए, फिर सब दोहराएँ!", "Round 1 — Call-and-Response: lead mascot stamps dough, chorus answers!")
film.cue(9.6, 13.8, "ताल सटीक बैठी — सुनहरा 'PERFECT!' तारा मंच पर चमक उठा!", "Locked on the downbeat — giant starburst 'PERFECT!' hits on beat!")
film.cue(14.2, 18.2, "रीमिक्स फिनाले में स्कोरबोर्ड पार और अंडे से नया स्टार निकला।", "Remix finale scores 980 pts as an encore baby mascot hatches!")

# Strict 120 BPM (0.5s per beat) funky variety show brass + synth-keys + bass grid
_beat_notes = [48, 55, 60, 55, 53, 60, 65, 60]
for b in range(36):
    t0 = b * 0.50
    p = _beat_notes[b % len(_beat_notes)]
    film.note(t0, "bass", p - 12, dur=0.28, vel=0.58)
    film.note(t0, "keys", p + 12, dur=0.22, vel=0.42, pan=-0.25 if b % 2 == 0 else 0.25)
    if b % 4 == 0:
        film.note(t0, "brass", p + 19, dur=0.32, vel=0.48)

for b_hit in (0.5, 1.0, 1.5, 2.0, 5.0, 6.0, 7.0, 8.0):
    film.hit("woodblock", at=b_hit, gain=0.55)
film.hit("brass_stab", at=10.5, gain=0.62)
film.hit("crowd_cheer", at=11.0, gain=0.50)
film.hit("coin_pickup", at=15.0, gain=0.58)


def _draw_hard_card(c, cx: float, cy: float, pw: float, ph: float, bg: str, hi: str, en: str, ta: float = 1.0) -> None:
    s = c.scale
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 11 * s, y0 + 11 * s, pw, ph, fill=(22, 20, 26, int(255 * ta)), radius=14 * s)
    c.rect(x0, y0, pw, ph, fill=parse_color(bg, ta), stroke=parse_color("#16141A", ta), width=max(3.5, 7 * s), radius=14 * s)
    c.text(hi, cx, cy - 22 * s, size=44, color="#16141A", role="hi_sans", bold=True, alpha=ta, pass_check=True)
    c.text(en, cx, cy + 28 * s, size=24, color="#FF3B5C", role="en_sans", bold=True, alpha=ta, pass_check=True)


def _draw_perfect_burst(c, cx: float, cy: float, r: float) -> None:
    s = c.scale
    pts = []
    for k in range(16):
        ang = (k / 16.0) * math.tau
        rad = r * (1.05 if k % 2 == 0 else 0.72)
        pts.append((cx + math.cos(ang) * rad * 1.45, cy + math.sin(ang) * rad * 1.05))
    c.polygon([(x + 10 * s, y + 10 * s) for x, y in pts], fill="#16141A")
    c.polygon(pts, fill="#FFE135", stroke="#16141A", width=max(3.5, 7 * s))
    c.text("PERFECT!", cx, cy, size=48, color="#FF2E54", role="en_sans", bold=True, shadow=None, pass_check=True)


def scene_title_count(c, lt: float, sd: float) -> None:
    s = c.scale
    fy = draw_candy_set(c, "#2AC7B8", "#4CD9CC", pattern="stripes", t=lt, floor_col="#1D3E4A")
    beat_phase = (lt * 2.0) % 1.0  # 120 BPM bounce
    jump = math.sin(beat_phase * math.pi) * 48 * s
    sq = 1.0 - math.sin(beat_phase * math.pi)
    draw_toy_mascot(c, c.w * 0.28, fy, 74 * s, "#FF5E7E", "#FFD6DF", "crown", jump, sq, arms_up=(lt > 1.5))
    draw_toy_mascot(c, c.w * 0.50, fy, 84 * s, "#FFD11A", "#FFF4B2", "chef", jump, sq, arms_up=(lt > 1.5))
    draw_toy_mascot(c, c.w * 0.72, fy, 74 * s, "#4AA8FF", "#CDE8FF", "antenna", jump, sq, arms_up=(lt > 1.5))
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    _draw_hard_card(c, c.w * 0.50, c.h * 0.20, c.w * 0.56, 134 * s, "#FFF8E8", "बीट बेकरी शो", "BEAT BAKERY · 120 BPM", ta)


def scene_call_response(c, lt: float, sd: float) -> None:
    s = c.scale
    fy = draw_candy_set(c, "#FF7A38", "#FF9A66", pattern="dots", t=lt, floor_col="#471C14")
    bar = int(lt * 2.0)
    lead_jump = (math.sin((lt * 2.0 % 1.0) * math.pi) * 56 * s) if bar % 4 < 2 else 0.0
    chorus_jump = (math.sin((lt * 2.0 % 1.0) * math.pi) * 56 * s) if bar % 4 >= 2 else 0.0
    draw_toy_mascot(c, c.w * 0.28, fy, 80 * s, "#FFD11A", "#FFF4B2", "chef", lead_jump, 0.15 if lead_jump == 0 else 0.0, arms_up=(lead_jump > 10))
    draw_toy_mascot(c, c.w * 0.56, fy, 74 * s, "#FF5E7E", "#FFD6DF", "crown", chorus_jump, 0.15 if chorus_jump == 0 else 0.0, arms_up=(chorus_jump > 10))
    draw_toy_mascot(c, c.w * 0.76, fy, 74 * s, "#4AA8FF", "#CDE8FF", "antenna", chorus_jump, 0.15 if chorus_jump == 0 else 0.0, arms_up=(chorus_jump > 10))
    prompt = "CUE!" if bar % 4 < 2 else "ANSWER!"
    c.rect(c.w * 0.36 + 8 * s, c.h * 0.14 + 8 * s, c.w * 0.28, 76 * s, fill="#16141A", radius=12 * s)
    c.rect(c.w * 0.36, c.h * 0.14, c.w * 0.28, 76 * s, fill="#FFF8E8", stroke="#16141A", width=6 * s, radius=12 * s)
    c.text(prompt, c.w * 0.50, c.h * 0.175, size=36, color="#FF3B5C", role="en_sans", bold=True, pass_check=True)


def scene_perfect(c, lt: float, sd: float) -> None:
    s = c.scale
    fy = draw_candy_set(c, "#8F3CF7", "#AA64FF", pattern="sunburst", t=lt, floor_col="#2B144E")
    beat_phase = (lt * 2.0) % 1.0
    jump = math.sin(beat_phase * math.pi) * 62 * s
    draw_toy_mascot(c, c.w * 0.26, fy, 76 * s, "#FF5E7E", "#FFD6DF", "crown", jump, 0.0, arms_up=True)
    draw_toy_mascot(c, c.w * 0.50, fy, 86 * s, "#FFD11A", "#FFF4B2", "chef", jump, 0.0, arms_up=True)
    draw_toy_mascot(c, c.w * 0.74, fy, 76 * s, "#4AA8FF", "#CDE8FF", "antenna", jump, 0.0, arms_up=True)
    _draw_perfect_burst(c, c.w * 0.50, c.h * 0.25, 146 * s)


def scene_finale(c, lt: float, sd: float) -> None:
    s = c.scale
    fy = draw_candy_set(c, "#22B573", "#4FD095", pattern="stripes", t=lt, floor_col="#123C29")
    # Vector score podium + hatched gold egg mascot!
    _draw_hard_card(c, c.w * 0.30, c.h * 0.36, c.w * 0.34, 152 * s, "#FFF8E8", "स्कोर: 980", "ENCORE CLEAR!", 1.0)
    jump = abs(math.sin(lt * 5.0)) * 42 * s
    draw_toy_mascot(c, c.w * 0.68, fy, 82 * s, "#FF9F1C", "#FFE4B5", "chef", jump, 0.0, arms_up=True)


film.scene("title_count", 4.5, scene_title_count)
film.scene("call_response", 4.5, scene_call_response)
film.scene("perfect", 4.5, scene_perfect)
film.scene("finale", 5.0, scene_finale)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
