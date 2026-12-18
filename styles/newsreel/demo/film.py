"""1920s Newsreel — Sky Mail 1929 (1.37:1 warm silver projected gate, wire globe & searchlight ident, spinning paper, map spread)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.edit_doc import draw_newsreel_gate, draw_wire_globe

STYLE = "newsreel"

film = Film(
    title_hi="डाक विमान · १९२९",
    title_en="SKY MAIL GAZETTE · 1929",
    style=STYLE,
    dur=18.5,
    still_t=6.8,
)

film.cue(0.4, 4.4, "सर्चलाइट और घूमते ग्लोब के साथ उन्नीस सौ उन्तीस की हवाई डाक न्यूज़रील।", "Searchlight ident: wire globe turns inside the warm silver projected gate.")
film.cue(4.8, 9.2, "सुर्ख़ियाँ घूमती हुई कैमरे तक आती हैं — पहाड़ों के ऊपर पहली डाक उड़ान सफल।", "Spinning front page slams forward — first mountain mail plane clears the pass.")
film.cue(9.6, 13.8, "नक़्शे पर टेलीग्राफ़ की बिंदुओं वाली रेखा कालका से शिमला की घाटी पार करती है।", "Map spread dots trace the telegraph route across four ridge stations.")
film.cue(14.2, 18.2, "बैंड एक पल थमता है — और फिर तेज़ हॉर्न पर न्यूज़रील का अंतिम सलाम।", "Hot dance band stops dead on the punchline — then final Charleston button.")

# 190 BPM Charleston hot dance band (banjo + upright bass + muted trumpet + snare) + dead stop at 15.2s
for i in range(56):
    t0 = i * 0.315
    if 14.8 <= t0 <= 15.45:
        continue
    film.note(t0, "banjo", [62, 65, 69, 65][i % 4], dur=0.16, vel=0.52, pan=-0.18 if i % 2 == 0 else 0.18)
    if i % 2 == 0:
        film.note(t0, "bass", 38 if i % 4 == 0 else 45, dur=0.25, vel=0.45)
    if i % 4 == 0:
        film.note(t0, "trumpet", [74, 77, 79, 81][(i // 4) % 4], dur=0.26, vel=0.44, pan=0.14)

film.hit("brass_stab", at=0.2, f0=220.0, gain=0.68)
film.hit("projector_purr", at=0.0, d=4.2, gain=0.22)
film.hit("paper_crease", at=5.3, gain=0.62)
film.hit("press_stamp", at=5.5, gain=0.65)
for kt in (9.8, 10.5, 11.2, 11.9):
    film.hit("telegraph_dit", at=kt, gain=0.48)
film.hit("brass_stab", at=15.6, f0=293.6, gain=0.72)


def _draw_place_card(c, gx: float, gy: float, place_en: str, place_hi: str) -> None:
    s = c.scale
    c.rect(gx + 34 * s, gy + 28 * s, 260 * s, 72 * s, fill=(12, 11, 10, 225), stroke="#D6CFC0", width=2.0 * s)
    c.text(place_en, gx + 164 * s, gy + 48 * s, size=18, color="#F3EEE4", role="en_sans", bold=True, shadow=None, pass_check=True)
    c.text(place_hi, gx + 164 * s, gy + 76 * s, size=20, color="#D6CFC0", role="hi_sans", bold=True, shadow=None, pass_check=True)


def scene_ident(c, lt: float, sd: float) -> None:
    s = c.scale
    def inner(gx: float, gy: float, gw: float, gh: float) -> None:
        c.rect(gx, gy, gw, gh, fill="#191713")
        cx, cy = gx + gw * 0.5, gy + gh * 0.44
        # Sweeping Art Deco searchlights
        a1 = -1.2 + math.sin(lt * 1.4) * 0.35
        a2 = -1.9 + math.cos(lt * 1.4) * 0.35
        c.polygon([(gx + gw * 0.2, gy + gh * 0.8), (cx + math.cos(a1) * 480 * s, cy + math.sin(a1) * 320 * s), (cx + math.cos(a1 + 0.14) * 480 * s, cy + math.sin(a1 + 0.14) * 320 * s)], fill=(239, 231, 214, 48))
        c.polygon([(gx + gw * 0.8, gy + gh * 0.8), (cx + math.cos(a2) * 480 * s, cy + math.sin(a2) * 320 * s), (cx + math.cos(a2 - 0.14) * 480 * s, cy + math.sin(a2 - 0.14) * 320 * s)], fill=(239, 231, 214, 48))
        draw_wire_globe(c, cx, cy, 128, lt * 0.45, "#ECE7DC")
        c.rect(cx - 210 * s, cy - 38 * s, 420 * s, 76 * s, fill=(14, 13, 11, 230), stroke="#ECE7DC", width=2.4 * s)
        c.text("SKY MAIL · 1929", cx, cy, size=34, color="#ECE7DC", role="en_serif", bold=True, shadow=None, track_id="nr_ident")
    draw_newsreel_gate(c, lt, inner)


def scene_spin_paper(c, lt: float, sd: float) -> None:
    s = c.scale
    def inner(gx: float, gy: float, gw: float, gh: float) -> None:
        c.rect(gx, gy, gw, gh, fill="#C5BCAA")
        u = eo(seg(lt, 0.15, 0.95))
        sc = 0.22 + 0.78 * (u ** 1.8)
        ang = (1.0 - u) * 5.2
        cx, cy = gx + gw * 0.5, gy + gh * 0.46
        pw, ph = 390 * s * sc, 290 * s * sc
        ca, sa = math.cos(ang), math.sin(ang)
        corners = [(-pw * 0.5, -ph * 0.5), (pw * 0.5, -ph * 0.5), (pw * 0.5, ph * 0.5), (-pw * 0.5, ph * 0.5)]
        pts = [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in corners]
        c.polygon(pts, fill="#EDE4D2", stroke="#181613", width=2.8 * s)
        if u > 0.85:
            c.text("AIR MAIL CROSSES PASS", cx, cy - 68 * s, size=24, color="#141210", role="en_serif", bold=True, shadow=None, track_id="nr_head")
            c.rect(cx - 140 * s, cy - 30 * s, 280 * s, 110 * s, fill="#4E4A42", stroke="#141210", width=2.0 * s)
            # Biplane silhouette inside newspaper photo cut
            c.polygon([(cx - 80 * s, cy + 20 * s), (cx + 80 * s, cy + 12 * s), (cx + 68 * s, cy + 32 * s), (cx - 72 * s, cy + 34 * s)], fill="#ECE7DC")
            c.line(cx - 120 * s, cy + 102 * s, cx + 120 * s, cy + 102 * s, color="#141210", width=4.0 * s)
        _draw_place_card(c, gx, gy, "KALKA · NOV 1929", "कालका हवाई पट्टी")
    draw_newsreel_gate(c, lt + 4.5, inner)


def scene_map_spread(c, lt: float, sd: float) -> None:
    s = c.scale
    def inner(gx: float, gy: float, gw: float, gh: float) -> None:
        c.rect(gx, gy, gw, gh, fill="#D5CCB8")
        # Mountain contour ridge lines
        for m_i in range(4):
            my = gy + (180 + m_i * 75) * s
            pts = [(gx + 40 * s + k * 70 * s, my - (k % 2) * 32 * s) for k in range(10)]
            c.polyline(pts, color="#736B5E", width=2.0 * s)
        # Dotted telegraph line from Kalka -> Solan -> Shimla Ridge
        route = [(gx + gw * 0.22, gy + gh * 0.62), (gx + gw * 0.44, gy + gh * 0.50), (gx + gw * 0.62, gy + gh * 0.40), (gx + gw * 0.78, gy + gh * 0.28)]
        u = eo(seg(lt, 0.2, 3.0))
        n_lit = max(1, int(u * 4))
        for idx in range(min(3, n_lit)):
            c.line(route[idx][0], route[idx][1], route[idx + 1][0], route[idx + 1][1], color="#141210", width=3.5 * s)
        for idx in range(n_lit):
            c.circle(route[idx][0], route[idx][1], 9 * s, fill="#141210", stroke="#F3EEE4", width=2.4 * s)
        _draw_place_card(c, gx, gy, "SHIMLA RIDGE", "डाक मार्ग प्रसार")
    draw_newsreel_gate(c, lt + 9.0, inner)


def scene_button(c, lt: float, sd: float) -> None:
    s = c.scale
    def inner(gx: float, gy: float, gw: float, gh: float) -> None:
        c.rect(gx, gy, gw, gh, fill="#181613")
        # Iris close on final button frame
        r_iris = max(0.0, (1.0 - eo(seg(lt, 2.2, 4.2))) * 460 * s)
        if r_iris > 4 * s:
            c.circle(gx + gw * 0.5, gy + gh * 0.45, r_iris, fill="#C5BCAA", stroke="#F3EEE4", width=3.0 * s)
            c.text("THE END · समाप्त", gx + gw * 0.5, gy + gh * 0.45, size=36, color="#141210", role="hi_serif", bold=True, shadow=None, track_id="nr_end")
    draw_newsreel_gate(c, lt + 13.5, inner)


film.scene("ident", 4.5, scene_ident)
film.scene("spin", 4.5, scene_spin_paper)
film.scene("map", 4.5, scene_map_spread)
film.scene("button", 5.0, scene_button)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
