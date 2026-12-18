"""Tabletop App Flythrough (desktop-flythrough) — Cloud Mail Relay (sunlit desk mat, paper UI cards, cobalt route, voxel helper)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_iso_prism

STYLE = "desktop-flythrough"

film = Film(
    title_hi="डेस्क कार्ड नेटवर्क",
    title_en="APP FLYTHROUGH · DESK TOUR",
    style=STYLE,
    dur=18.5,
    still_t=9.8,
)

film.cue(0.4, 4.4, "धूप वाली लकड़ी की मेज़ पर ऐप स्क्रीन कागज़ के कार्ड बनकर बिछे हैं।", "Sunlit dot-grid desk mat — software windows lie like thick printed cards.")
film.cue(4.8, 9.2, "संदेश सीधी रेखा में नहीं जाता — नीली डॉटेड लाइन राउटर से होकर गुज़रती है।", "Cobalt route winds from Phone A through Router Card to Server Block.")
film.cue(9.6, 13.8, "छोटा वॉक्सेल दूत पैकेट लेकर राउटर से गुजरता है और हरे रंग से जुड़ता है।", "Voxel cube helper carries the packet cube across each paper station.")
film.cue(14.2, 18.2, "अंतिम कार्ड पर घंटी बजती है — पूरी डेस्क यात्रा एक साथ चमकती है।", "Final inbox card lights up with a crisp ding across the whole desk.")

_marimba = [60, 64, 67, 72, 67, 64, 65, 69]
for i in range(44):
    t0 = i * 0.42
    p = _marimba[i % len(_marimba)]
    film.note(t0, "kalimba", p, dur=0.26, vel=0.40, pan=-0.2 if i % 2 == 0 else 0.2)
    if i % 4 == 0:
        film.note(t0, "upright_bass", p - 24, dur=0.48, vel=0.44)

for th in (5.0, 9.6, 14.6):
    film.hit("pop", at=th, gain=0.52)
film.hit("ding", at=15.6, gain=0.55)


def _draw_desk_world(c, packet_u: float, t: float) -> None:
    s = c.scale
    # Warm sunlit oak desk + matte off-white dot-grid paper mat
    c.rect(0, 0, c.w, c.h, fill="#D8B88C")
    mx, my, mw, mh = c.w * 0.08, c.h * 0.10, c.w * 0.84, c.h * 0.68
    c.rect(mx + 6 * s, my + 8 * s, mw, mh, fill=(104, 76, 48, 85), radius=14 * s)
    c.rect(mx, my, mw, mh, fill="#F7F4EC", stroke="#C4BA9F", width=2.5 * s, radius=14 * s)
    # 3 Thick rounded paper UI cards laid across desk mat
    cards = [
        (c.w * 0.14, c.h * 0.28, 220 * s, 165 * s, "01 SEND", "#3568D4"),
        (c.w * 0.42, c.h * 0.42, 240 * s, 170 * s, "02 ROUTER", "#E68A2E"),
        (c.w * 0.70, c.h * 0.24, 220 * s, 165 * s, "03 INBOX", "#2FA87A"),
    ]
    # Cobalt dotted wire connecting centers
    pts = [(cx + cw * 0.5, cy + ch * 0.5) for cx, cy, cw, ch, _, _ in cards]
    for a, b in ((pts[0], pts[1]), (pts[1], pts[2])):
        for step in range(10):
            u0 = step / 10.0
            u1 = (step + 0.5) / 10.0
            c.line(a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0, a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1, color="#2D5BD0", width=5 * s)
    for cx, cy, cw, ch, lbl, accent in cards:
        c.rect(cx + 6 * s, cy + 8 * s, cw, ch, fill=(32, 34, 42, 65), radius=12 * s)
        c.rect(cx, cy, cw, ch, fill="#FFFFFF", stroke="#2C3240", width=2.4 * s, radius=12 * s)
        c.rect(cx, cy, cw, 38 * s, fill=accent, radius=10 * s)
        c.text(lbl, cx + cw * 0.5, cy + 19 * s, size=18, color="#FFFFFF", role="mono", bold=True, shadow=None, pass_check=True)
    # Voxel cube helper carrying yellow packet
    if packet_u <= 0.5:
        k = packet_u * 2.0
        vx = pts[0][0] + (pts[1][0] - pts[0][0]) * k
        vy = pts[0][1] + (pts[1][1] - pts[0][1]) * k
    else:
        k = (packet_u - 0.5) * 2.0
        vx = pts[1][0] + (pts[2][0] - pts[1][0]) * k
        vy = pts[1][1] + (pts[2][1] - pts[1][1]) * k
    hop = abs(math.sin(t * 7.0)) * 18 * s
    draw_iso_prism(c, vx, vy - 18 * s - hop, 34 * s, 30 * s, 30 * s, top_col="#FFD166", left_col="#E8A938", right_col="#C68218", stroke="#2C3240", width=2.0 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_desk_world(c, 0.08, lt)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.30, c.h * 0.14, c.w * 0.40, 108 * s, fill=(20, 23, 32, int(238 * ta)), stroke=(132, 210, 255, int(235 * ta)), width=2 * s, radius=12 * s)
    c.text("डेस्क कार्ड नेटवर्क", c.w * 0.50, c.h * 0.18, size=36, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="df_hi")
    c.text("TABLETOP APP FLYTHROUGH", c.w * 0.50, c.h * 0.228, size=18, color="#FFD166", role="mono", bold=True, alpha=ta, shadow=None, track_id="df_en")


def scene_route(c, lt: float, sd: float) -> None:
    _draw_desk_world(c, 0.1 + 0.42 * eo(lt / sd), lt + 4.5)


def scene_hop(c, lt: float, sd: float) -> None:
    _draw_desk_world(c, 0.52 + 0.42 * eo(lt / sd), lt + 9.0)


def scene_ding(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_desk_world(c, 0.98, lt + 13.5)
    c.circle(c.w * 0.78, c.h * 0.24, 34 * s, fill="#2FA87A", stroke="#FFFFFF", width=3 * s)
    c.text("DING!", c.w * 0.78, c.h * 0.24, size=18, color="#FFFFFF", role="en_sans", bold=True, shadow=None, pass_check=True)


film.scene("open", 4.5, scene_open)
film.scene("route", 4.5, scene_route)
film.scene("hop", 4.5, scene_hop)
film.scene("ding", 5.0, scene_ding)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
