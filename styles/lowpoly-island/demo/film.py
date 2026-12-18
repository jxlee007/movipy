"""Low-poly Isometric Island — Observatory Atoll (pointy-top hex columns, flat-shaded sea, event-driven pentatonic growth, telescope beam)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.three_d_mini import draw_hex_tile, draw_ortho_sea

STYLE = "lowpoly-island"

film = Film(
    title_hi="वेधशाला द्वीप · लो-पॉली",
    title_en="OBSERVATORY ATOLL · LOW-POLY",
    style=STYLE,
    dur=18.5,
    still_t=11.0,
)

film.cue(0.4, 4.4, "चौकोर नीले समंदर में एक नन्हा षट्कोणीय टापू उगता है — हर ईंट एक सुर बजाती है।", "Flat-shaded orthographic sea: first pastel hex tiles pop up with a pentatonic note.")
film.cue(4.8, 9.2, "पहाड़ी, चीड़ के शंकु पेड़ और पत्थर की दीवारें टर्नटेबल पर गोल घूमकर बनती हैं।", "Terraced grass hills and cone pines bounce in as turntable azimuth sweeps.")
film.cue(9.6, 13.8, "साँझ ढलते ही पीली खिड़कियाँ जलती हैं — और चोटी पर वेधशाला का गुंबद खुलता है।", "Dusk warms into violet night — emissive amber windows ignite below the observatory.")
film.cue(14.2, 18.2, "तारों भरे आकाश में दूरबीन की सुनहरी किरण घूमती है — पूरा द्वीप नन्हा रत्न बन जाता है।", "Golden telescope beam sweeps starry dusk before a pure orthographic zoom-out.")

# STRICTLY event-driven D-pentatonic marimba/kalimba + marimba bass ostinato (NO piano, NO strings per STYLE.md §7!)
_d_pent = [62, 64, 66, 69, 71, 74, 76, 78, 81]
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.65:
        continue  # Quiet dusk transition beat
    note = _d_pent[(i * 3) % len(_d_pent)]
    film.note(t0, "marimba", note, dur=0.28, vel=0.45, pan=-0.15 if i % 2 == 0 else 0.15)
    if i % 4 == 0:
        film.note(t0, "sub", 50, dur=0.80, vel=0.35)

# Rising tile splashes & observatory dome lock
for tr in (0.6, 1.4, 2.2, 5.1, 5.9, 6.7, 9.8):
    film.hit("pop", at=tr, gain=0.44)
film.hit("bell_chime", at=10.2, f0=587.3, gain=0.52)
film.hit("bell_chime", at=14.6, f0=739.9, gain=0.46)


_HEX_CLUSTER = [
    (-1, -1, "#F3DFAB", "#E2C68E", 32),   # 0: rear left sand
    (0, -1, "#B4B8BD", "#8F949C", 88),    # 1: rear center cliff
    (1, -1, "#93C96C", "#719E53", 48),    # 2: rear right hill (pine)
    (-2, 0, "#F3DFAB", "#E2C68E", 26),    # 3: mid left beach
    (0, 0, "#B4B8BD", "#8F949C", 118),    # 4: center observatory peak
    (2, 0, "#F3DFAB", "#E2C68E", 28),     # 5: mid right beach
    (-1, 1, "#93C96C", "#719E53", 52),    # 6: front left hill (pine)
    (0, 1, "#7FBD62", "#5D8E47", 64),     # 7: front center terrace (house)
    (1, 1, "#7FBD62", "#5D8E47", 68),     # 8: front right terrace (house)
]


def _draw_atoll(c, lt: float, t_rise: float, zoom: float, night_u: float, beam_ang: float | None = None) -> None:
    s = c.scale * zoom
    # Lerp day vs night sky/sea cleanly
    zen = "#12163A" if night_u > 0.6 else ("#6F6FA8" if night_u > 0.2 else "#88C8E8")
    hor = "#4A4478" if night_u > 0.6 else ("#FFA888" if night_u > 0.2 else "#EAF5F2")
    deep = "#23264A" if night_u > 0.6 else ("#5A6A9E" if night_u > 0.2 else "#38A5BC")
    shal = "#363A66" if night_u > 0.6 else ("#B08AA6" if night_u > 0.2 else "#86E2D4")
    draw_ortho_sea(c, lt, zen, hor, deep, shal, stars=max(0.0, (night_u - 0.35) / 0.65))
    cx0, cy0 = c.w * 0.50, c.h * 0.58
    r_hex = 64.0 * zoom
    for idx, (q, r, tcol, scol, h) in enumerate(_HEX_CLUSTER):
        u = eo(seg(t_rise, idx * 0.22, idx * 0.22 + 0.55))
        if u <= 0.01:
            continue
        px = cx0 + math.sqrt(3) * (q + r * 0.5) * r_hex * 0.92 * c.scale
        py = cy0 + 1.5 * r * r_hex * 0.50 * c.scale
        top_x, top_y = draw_hex_tile(c, px, py, r_hex, h, tcol, scol, rise_u=u)
        # Cute flat-shaded cone pine or lit window house on specific hex tops
        if idx in (2, 6) and u > 0.9:
            c.polygon([(top_x - 16 * s, top_y), (top_x + 16 * s, top_y), (top_x, top_y - 44 * s)], fill="#3F8A5A")
        if idx in (7, 8) and u > 0.9:
            w_col = "#FFC676" if night_u > 0.3 else "#D9644A"
            c.rect(top_x - 16 * s, top_y - 26 * s, 32 * s, 26 * s, fill="#FBF3E6")
            c.polygon([(top_x - 20 * s, top_y - 26 * s), (top_x + 20 * s, top_y - 26 * s), (top_x, top_y - 44 * s)], fill="#D9644A")
            c.rect(top_x - 5 * s, top_y - 16 * s, 10 * s, 10 * s, fill=w_col)
        if idx == 4 and u > 0.9:
            # Observatory dome on peak
            c.rect(top_x - 26 * s, top_y - 36 * s, 52 * s, 36 * s, fill="#F6F2EA")
            c.circle(top_x, top_y - 36 * s, 26 * s, fill="#4F7FB8")
            if night_u > 0.3:
                c.circle(top_x, top_y - 40 * s, 8 * s, fill="#FFE288")
            if beam_ang is not None:
                bx1 = top_x + math.cos(beam_ang) * 420 * c.scale
                by1 = top_y - 38 * s + math.sin(beam_ang) * 140 * c.scale
                c.polygon([(top_x, top_y - 38 * s), (bx1 - 24 * s, by1 - 28 * s), (bx1 + 24 * s, by1 + 28 * s)], fill=(255, 226, 136, 75))


def scene_rise(c, lt: float, sd: float) -> None:
    _draw_atoll(c, lt, lt + 0.4, zoom=1.1, night_u=0.0)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("वेधशाला द्वीप", c.w * 0.50, c.h * 0.15, size=44, color="#12163A", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="lp_hi")
        c.text("OBSERVATORY ATOLL · LOW-POLY", c.w * 0.50, c.h * 0.22, size=19, color="#2D4A68", role="en_sans", bold=True, alpha=ta, shadow=None, track_id="lp_en")


def scene_turntable(c, lt: float, sd: float) -> None:
    _draw_atoll(c, lt + 4.5, 4.5 + lt, zoom=1.02 - 0.06 * (lt / sd), night_u=0.22 * (lt / sd))


def scene_dusk_beam(c, lt: float, sd: float) -> None:
    nu = 0.25 + 0.72 * eo(seg(lt, 0.2, 2.5))
    _draw_atoll(c, lt + 9.0, 9.0 + lt, zoom=1.0, night_u=nu, beam_ang=-0.4 + lt * 0.75)


def scene_zoom_out(c, lt: float, sd: float) -> None:
    zm = 1.0 - 0.58 * eo(seg(lt, 0.2, 4.0))
    _draw_atoll(c, lt + 13.5, 14.0, zoom=zm, night_u=0.98, beam_ang=2.8 + lt * 0.75)


film.scene("rise", 4.5, scene_rise)
film.scene("turntable", 4.5, scene_turntable)
film.scene("beam", 4.5, scene_dusk_beam)
film.scene("zoom", 5.0, scene_zoom_out)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
