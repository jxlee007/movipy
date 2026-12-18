"""Security X-Ray — Check-In Barometer Case (dual-energy transmission orange/green/metal-blue, operator box zoom, CT orbit, CLEARED stamp)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_xray_console
from movipy.math import lerp

STYLE = "security-xray"

film = Film(
    title_hi="एक्स-रे जांच कंसोल",
    title_en="BAGGAGE SCAN · BAROMETER",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "बेल्ट से बैग गुज़रते ही एक्स-रे रेखा स्लेटी छवि को रंगीन पदार्थ में बदलती है।", "Baggage passes the curtain — grey preview shifts to Z-eff transmission.")
film.cue(4.8, 9.2, "ऑपरेटर संदिग्ध धातु के गोले पर बॉक्स खींचकर ज़ूम और नियम जाँच करता है।", "Operator drags review box around dense brass casing and copper coil.")
film.cue(9.6, 13.8, "मटेरियल फ़िल्टर और 3D सीटी रोटेशन भीतर की घड़ी जैसा यांत्रिक ढांचा दिखाता है।", "3D CT slice isolates metal springs inside — sealed aneroid barometer.")
film.cue(14.2, 18.2, "हरी मुहर CLEARED लगते ही बेल्ट आगे बढ़ता है और कंसोल अगले बैग पर जाता है।", "No lithium cell or blade detected — operator clears bag #0419.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "pizz", [57, 60, 64, 67][i % 4], dur=0.18, vel=0.38)
    if i % 2 == 0:
        film.note(t0, "vibraphone", 72 if i % 8 < 4 else 74, dur=0.28, vel=0.34, pan=0.2)

film.hit("xray_hum", at=0.3, d=3.2, gain=0.45)
film.hit("key_clack", at=4.9, gain=0.62)
film.hit("hud_lock", at=9.8, f0=920.0, gain=0.64)
film.hit("ding", at=15.0, gain=0.60)


def _draw_xray_bag(c, cx: float, cy: float, w: float, h: float, curtain_x: float, spin: float = 0.0) -> None:
    s = c.scale
    ws, hs = w * s, h * s
    x0, y0 = cx - ws * 0.5, cy - hs * 0.5
    # Bag perimeter
    c.rect(x0, y0, ws, hs, fill="#111C2E", stroke="#38537A", width=3.0 * s, radius=16 * s)
    # Organic clothing mass (orange) vs grey if ahead of curtain
    in_scan = (cx <= curtain_x)
    org_col = "#FF851A" if in_scan else "#7C8592"
    mix_col = "#73EB33" if in_scan else "#646D78"
    met_col = "#2E7AFF" if in_scan else "#4A525C"
    c.rect(x0 + 28 * s, y0 + 28 * s, ws * 0.42, hs - 56 * s, fill=org_col, radius=12 * s)
    # Mixed glass bottle
    c.rect(x0 + ws * 0.52, y0 + 44 * s, ws * 0.14, hs - 88 * s, fill=mix_col, radius=10 * s)
    # Metal aneroid barometer coil & dial
    rx = max(24 * s, abs(math.cos(spin)) * 68 * s)
    c.ellipse(cx + ws * 0.24, cy, rx, 68 * s, fill=met_col, stroke="#9CC4FF", width=3.0 * s)
    c.ellipse(cx + ws * 0.24, cy, rx * 0.55, 38 * s, fill="#0D1626", stroke="#73EB33", width=2.4 * s)


def scene_scan_curtain(c, lt: float, sd: float) -> None:
    s = c.scale
    bx, by, bw, bh = draw_xray_console(c, "BAG #0419", "02:14:08", "SCANNING", "#5AB9EA")
    curtain_x = bx + bw * 0.62
    bag_x = lerp(bx + bw * 0.80, bx + bw * 0.45, eo(seg(lt, 0.1, 2.2)))
    _draw_xray_bag(c, bag_x, by + bh * 0.5, 420, 240, curtain_x)
    c.line(curtain_x, by, curtain_x, by + bh, color="#8ED9FF", width=3.0 * s)


def scene_operator_zoom(c, lt: float, sd: float) -> None:
    s = c.scale
    bx, by, bw, bh = draw_xray_console(c, "BAG #0419", "02:14:12", "REVIEW", "#FFB23A")
    _draw_xray_bag(c, bx + bw * 0.46, by + bh * 0.5, 500, 280, bx + bw)
    # Operator dragged box around brass barometer
    u = eo(seg(lt, 0.2, 0.8))
    ox, oy = bx + bw * 0.56, by + bh * 0.24
    c.rect(ox, oy, 185 * s * u, 195 * s * u, stroke="#FFB23A", width=3.0 * s)
    c.text("DIAM 138 MM · BRASS", ox + 92 * s, oy - 16 * s, size=14, color="#FFB23A", role="mono", bold=True, shadow=None, pass_check=True)


def scene_ct_orbit(c, lt: float, sd: float) -> None:
    s = c.scale
    bx, by, bw, bh = draw_xray_console(c, "BAG #0419 · CT", "02:14:17", "CT VOLUME", "#5AB9EA")
    _draw_xray_bag(c, bx + bw * 0.48, by + bh * 0.5, 520, 290, bx + bw, spin=lt * 1.4)
    c.rect(bx + 20 * s, by + 20 * s, 320 * s, 68 * s, fill=(10, 18, 32, 220), stroke="#5AB9EA", width=1.6 * s)
    c.text("NO LI-ION CELL FOUND", bx + 180 * s, by + 54 * s, size=15, color="#9BD7F7", role="mono", bold=True, shadow=None, pass_check=True)


def scene_cleared_stamp(c, lt: float, sd: float) -> None:
    s = c.scale
    bx, by, bw, bh = draw_xray_console(c, "BAG #0419", "02:14:21", "CLEARED", "#60E88C")
    _draw_xray_bag(c, bx + bw * 0.42 - lt * 18.0, by + bh * 0.5, 440, 250, bx + bw)
    c.rect(bx + bw * 0.34, by + bh * 0.36, 260 * s, 72 * s, fill=(12, 36, 22, 230), stroke="#60E88C", width=3.5 * s, radius=6 * s)
    c.text("CLEARED · PASS", bx + bw * 0.34 + 130 * s, by + bh * 0.36 + 36 * s, size=24, color="#60E88C", role="mono", bold=True, shadow=None, pass_check=True)


film.scene("curtain", 4.5, scene_scan_curtain)
film.scene("zoom", 4.5, scene_operator_zoom)
film.scene("ct", 4.5, scene_ct_orbit)
film.scene("clear", 5.0, scene_cleared_stamp)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
