"""Memphis Diorama — Canal Market Almanac (organic 12fps grainy viewport on #FFFCF6 paper, #25214A ink, purple halftone shadows, Wave + Cutaway)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.three_d_mini import draw_memphis_house, draw_memphis_viewport

STYLE = "memphis-diorama"

film = Film(
    title_hi="नहर बाज़ार · मेम्फिस मॉडल",
    title_en="CANAL MARKET ALMANAC · MEMPHIS",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "गर्म सफ़ेद काग़ज़ पर दानेदार फ़्रेम खुलता है — मेम्फिस रंगों में नहर बाज़ार जागता है।", "An organic grainy frame opens on #FFFCF6 paper: boats glide past terrazzo stalls.")
film.cue(4.8, 9.2, "मुख्य घंटाघर झुककर उछलता है — और नीली बारिश की लहर पूरे चौक का रंग बदलती है।", "Clock tower squats and springs — a circular wave sweeps summer awnings over the quay.")
film.cue(9.6, 13.8, "नहर की ज़मीन खुलती है — नीचे की पाइपें और शाम की पीली खिड़कियाँ जगमगाती हैं।", "Section cutaway drops into canal sluice pipes as dusk #FFD36E shop lamps ignite.")
film.cue(14.2, 18.2, "शांत शाम में नावें तैरती रहती हैं — और दानेदार फ़्रेम धीरे-धीरे बीच में बंद हो जाता है।", "Harbour lights glow along the canal before the organic grainy frame draws shut.")

# Continuous F-major warm acoustic-electric score (piano + marimba + celesta window tings)
_f_chord = [65, 69, 72, 77, 76, 72, 69, 65]
for i in range(44):
    t0 = i * 0.42
    p = _f_chord[i % len(_f_chord)]
    film.note(t0, "piano", p, dur=0.36, vel=0.40)
    if i % 2 == 0:
        film.note(t0, "marimba", p - 12, dur=0.25, vel=0.36, pan=-0.16)
    if t0 >= 9.6 and i % 3 == 0:
        film.note(t0 + 0.14, "celesta", p + 12, dur=0.24, vel=0.42, pan=0.2)

# Clock-tower squash thump + spring boing + celesta window tings
film.hit("thump", at=5.0, f=75.0, gain=0.48)
film.hit("spring_boing", at=5.35, f0=190.0, gain=0.44)
film.hit("bell_tick", at=10.2, gain=0.36)
film.hit("bell_tick", at=11.0, gain=0.36)


def _draw_canal_world(c, t: float, wave_r: float = 0.0, dusk_u: float = 0.0, cutaway_u: float = 0.0) -> None:
    s = c.scale
    ink = "#25214A"
    # Field / plaza color swaps cleanly via wave_r (NO grey desaturation!)
    plaza_col = "#FFF3D2" if dusk_u < 0.5 else "#634E88"
    canal_col = "#5CC8FF" if dusk_u < 0.5 else "#4760A4"
    c.rect(0, 0, c.w, c.h, fill=plaza_col)
    if wave_r > 0.05:
        c.circle(c.w * 0.50, c.h * 0.34, wave_r * c.w, fill="#A6E3FB" if dusk_u < 0.3 else "#73589E")
    # Memphis diagonal terrace dots along back plaza
    for r in range(3):
        for col in range(10):
            c.circle(c.w * (0.14 + col * 0.08), c.h * (0.14 + r * 0.055), 3.0 * s, fill=parse_color(ink, 0.25))
    # Horizontal canal ribbon + foam zigzags
    cy = c.h * 0.44
    ch = 112 * s
    c.rect(0, cy, c.w, ch, fill=canal_col, stroke=ink, width=2.4 * s)
    for z in range(8):
        zx = ((z * 210 + t * 42) % (c.w + 160)) - 80
        c.line(zx, cy + 36 * s, zx + 36 * s, cy + 36 * s, color="#FFFFFF", width=2.8 * s)
    # Cutaway sluice section revealing striped underground pipes
    if cutaway_u > 0.05:
        sec_y = cy + ch + 8 * s
        c.rect(c.w * 0.28, sec_y, c.w * 0.44, 96 * s * cutaway_u, fill="#3D3164", stroke=ink, width=2.4 * s)
        c.rect(c.w * 0.31, sec_y + 28 * s * cutaway_u, c.w * 0.38, 22 * s, fill="#FF9C6B", stroke=ink, width=2 * s)
    # Row of colourful Memphis market houses along upper quay
    houses = [
        (0.24, "#FFD234", "#FF5A5F"),
        (0.37, "#FF7EB3", "#2F5BFF"),
        (0.63, "#5EDFB0", "#FF5A5F"),
        (0.76, "#B9A0FF", "#FFD234"),
    ]
    for hx, wc, rc in houses:
        draw_memphis_house(c, c.w * hx, cy - 10 * s, 96 * s, 72 * s, wc, rc, lamp_on=(dusk_u > 0.4))
    # Clock tower on center plaza (squashes down & springs before wave!)
    sq = 1.0 - 0.32 * math.exp(-((t - 5.2) ** 2) * 18.0) if 4.5 <= t <= 6.2 else 1.0
    tw, th = 58 * s / max(0.7, sq), 124 * s * sq
    tx = c.w * 0.50
    c.rect(tx - tw * 0.5, cy - 10 * s - th, tw, th, fill="#FF9C6B", stroke=ink, width=2.5 * s)
    c.circle(tx, cy - 10 * s - th * 0.72, 13 * s, fill="#FFFDF7", stroke=ink, width=2 * s)
    # Canal barge moving smoothly along current
    bx = c.w * (0.18 + ((t * 0.06) % 0.68))
    c.polygon([(bx - 44 * s, cy + 56 * s), (bx + 44 * s, cy + 56 * s), (bx + 32 * s, cy + 78 * s), (bx - 32 * s, cy + 78 * s)], fill="#FFD234", stroke=ink, width=2.2 * s)
    c.rect(bx - 16 * s, cy + 40 * s, 26 * s, 16 * s, fill="#FF5A5F", stroke=ink, width=1.8 * s)


def scene_open_grow(c, lt: float, sd: float) -> None:
    open_u = eo(seg(lt, 0.0, 0.9))
    draw_memphis_viewport(c, lt, open_u, lambda ic: _draw_canal_world(ic, lt, wave_r=0.0, dusk_u=0.0))
    ta = eo(seg(lt, 0.15, 0.55)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("नहर बाज़ार · मेम्फिस", c.w * 0.50, c.h * 0.14, size=38, color="#25214A", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="md_hi")
        c.text("CANAL MARKET ALMANAC", c.w * 0.50, c.h * 0.20, size=18, color="#2F5BFF", role="en_sans", bold=True, alpha=ta, shadow=None, track_id="md_en")


def scene_wave_market(c, lt: float, sd: float) -> None:
    wr = eo(seg(lt, 0.8, 2.8)) * 0.85
    draw_memphis_viewport(c, lt + 4.5, 1.0, lambda ic: _draw_canal_world(ic, lt + 4.5, wave_r=wr, dusk_u=0.15))


def scene_cutaway_dusk(c, lt: float, sd: float) -> None:
    cu = eo(seg(lt, 0.2, 1.5))
    du = 0.2 + 0.8 * eo(seg(lt, 0.4, 2.2))
    draw_memphis_viewport(c, lt + 9.0, 1.0, lambda ic: _draw_canal_world(ic, lt + 9.0, wave_r=0.65, dusk_u=du, cutaway_u=cu))


def scene_close_frame(c, lt: float, sd: float) -> None:
    close_u = 1.0 - eo(seg(lt, 3.6, 4.7))
    draw_memphis_viewport(c, lt + 13.5, close_u, lambda ic: _draw_canal_world(ic, lt + 13.5, wave_r=0.65, dusk_u=0.95, cutaway_u=0.0))


film.scene("open", 4.5, scene_open_grow)
film.scene("wave", 4.5, scene_wave_market)
film.scene("cutaway", 4.5, scene_cutaway_dusk)
film.scene("close", 5.0, scene_close_frame)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
