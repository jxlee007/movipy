"""Broadcast News Package — Solar Grid Parity (brand plate sting -> corner bug, rundown list, split-flap price board, threshold chart, flying docs + stamp)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.edit_doc import draw_brand_plate

STYLE = "news-package"

film = Film(
    title_hi="सौर ग्रिड मानक · समाचार",
    title_en="SOLAR PARITY · EVENING DESK",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "चमकती पीली पट्टी मुख्य न्यूज़ बग बनकर शाम की तीन बड़ी ख़बरें दिखाती है।", "Brand sting locks top-right corner bug — evening rundown opens three items.")
film.cue(4.8, 9.2, "स्प्लिट-फ़्लैप बोर्ड पर सौर बिजली की दर ₹6.40 से घटकर ₹2.15 पहुँचती है।", "Split-flap market board flips generation cost from Rs 6.40 down to Rs 2.15.")
film.cue(9.6, 13.8, "नक़्शे और चार्ट में कोयले की सीमा टूटती है — शहर से नीति दस्तावेज़ उड़ते हैं।", "Grid line crosses coal parity threshold as policy briefs arc off the map.")
film.cue(14.2, 18.2, "अंतिम प्रमाणित मुहर लगने के बाद बुलेटिन सूची पर तीनों विषय टिक हो जाते हैं।", "Verified -8 deg desk stamp seals the bulletin — rundown items ticked off.")

# 120 BPM minor newsroom string eighths + pizzicato bass + 1-beat break before threshold cross (9.1..9.6)
_news = [62, 69, 74, 69, 65, 69, 72, 69]
for i in range(44):
    t0 = i * 0.42
    if 9.1 <= t0 <= 9.65:
        continue
    film.note(t0, "strings", _news[i % len(_news)], dur=0.22, vel=0.40, pan=-0.16 if i % 2 else 0.16)
    if i % 2 == 0:
        film.note(t0, "sub", 38 if i % 8 < 4 else 41, dur=0.32, vel=0.44)
    if i % 4 == 0:
        film.note(t0, "horn", 57, dur=0.40, vel=0.32)

film.hit("brass_stab", at=0.18, f0=220.0, gain=0.72)
film.hit("key_clack", at=5.2, gain=0.52)
film.hit("key_clack", at=5.6, gain=0.52)
film.hit("brass_stab", at=9.8, f0=293.6, gain=0.74)
film.hit("press_stamp", at=14.6, gain=0.70)


def _draw_top_bug(c) -> None:
    s = c.scale
    draw_brand_plate(c, c.w - 130 * s, 48 * s, sc_plate=0.45)
    c.rect(58 * s, 30 * s, 290 * s, 36 * s, fill="#1B1E23", stroke="#D4B064", width=1.2 * s)
    c.text("SCHEMATIC · DESK LOG", 203 * s, 48 * s, size=13, color="#D4B064", role="mono", bold=True, shadow=None, pass_check=True)


def _draw_wipe(c, prog: float) -> None:
    s = c.scale
    if 0.0 < prog < 1.0:
        wx = prog * (c.w + 180 * s) - 90 * s
        c.rect(wx - 42 * s, 0, 84 * s, c.h, fill="#F2CF1D")
        c.rect(wx - 47 * s, 0, 5 * s, c.h, fill="#121417")
        c.rect(wx + 42 * s, 0, 14 * s, c.h, fill="#D4B064")


def scene_sting_rundown(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#121417")
    # 0..1.4s brand plate sting slams center then flies to top-right bug
    if lt < 1.4:
        fly = eo(seg(lt, 0.85, 1.4))
        cx = c.w * 0.5 + (c.w - 130 * s - c.w * 0.5) * fly
        cy = c.h * 0.44 + (48 * s - c.h * 0.44) * fly
        sc = 1.0 - 0.55 * fly
        draw_brand_plate(c, cx, cy, sc_plate=sc)
        return
    _draw_top_bug(c)
    # Rundown: big left date card + 3 right bulletin rows
    c.rect(68 * s, 118 * s, 210 * s, 240 * s, fill="#1B1E23", stroke="#F2CF1D", width=2.0 * s)
    c.text("18", 173 * s, 210 * s, size=82, color="#F2CF1D", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("DEC · 2026", 173 * s, 290 * s, size=20, color="#F4F1E8", role="mono", bold=True, shadow=None, pass_check=True)
    items = [("01", "SOLAR TARIFF DROP"), ("02", "COAL PARITY LINE"), ("03", "GRID POLICY BRIEF")]
    for idx, (num, title) in enumerate(items):
        ry = 118 * s + idx * 88 * s
        c.rect(310 * s, ry, c.w * 0.58, 70 * s, fill="#1B1E23", stroke="#2B3038", width=1.4 * s)
        c.rect(310 * s, ry, 76 * s, 70 * s, fill="#F2CF1D")
        c.text(num, 348 * s, ry + 35 * s, size=26, color="#121417", role="mono", bold=True, shadow=None, pass_check=True)
        c.text(title, 540 * s, ry + 35 * s, size=24, color="#F4F1E8", role="en_sans", bold=True, shadow=None, pass_check=True)


def scene_splitflap(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#121417")
    _draw_top_bug(c)
    c.text("UNIT COST · INR / kWh", c.w * 0.5, 118 * s, size=22, color="#D4B064", role="mono", bold=True, shadow=None, pass_check=True)
    # Two big split-flap boards (2016 OLD vs 2026 NEW)
    cards = [(c.w * 0.30, "2016 COAL", "6.40", "#F4F1E8"), (c.w * 0.68, "2026 SOLAR", "2.15", "#F2CF1D")]
    for bx, tag, val, col in cards:
        c.rect(bx - 130 * s, 165 * s, 260 * s, 175 * s, fill="#1B1E23", stroke="#383E48", width=2.0 * s)
        c.line(bx - 130 * s, 252 * s, bx + 130 * s, 252 * s, color="#121417", width=3.0 * s)
        c.text(tag, bx, 195 * s, size=18, color="#D4B064", role="mono", bold=True, shadow=None, pass_check=True)
        c.text(val, bx, 275 * s, size=64, color=col, role="mono", bold=True, shadow=None, pass_check=True)
    c.text("-66%", c.w * 0.88, 255 * s, size=40, color="#F2CF1D", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_wipe(c, lt / 0.32 if lt < 0.32 else 0.0)


def scene_threshold_map(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#121417")
    _draw_top_bug(c)
    # Left threshold chart crossing dashed #D4B064 parity line
    gx, gy, gw, gh = 68 * s, 128 * s, c.w * 0.44, c.h * 0.56
    c.rect(gx, gy, gw, gh, fill="#1B1E23", stroke="#2E343D", width=1.6 * s)
    par_y = gy + gh * 0.55
    for d in range(10):
        c.line(gx + d * (gw / 10.0), par_y, gx + (d + 0.6) * (gw / 10.0), par_y, color="#D4B064", width=2.0 * s)
    u = eo(seg(lt, 0.2, 2.2))
    pts = [(gx + (k / 8.0) * gw * u, gy + gh * (0.20 + 0.62 * (k / 8.0))) for k in range(9)]
    c.polyline(pts, color="#F2CF1D", width=4.0 * s)
    # Right schematic grid map (region polygons lit) + flying paper policy document
    mx, my, mw, mh = c.w * 0.55, 128 * s, c.w * 0.39, c.h * 0.56
    c.rect(mx, my, mw, mh, fill="#1B1E23", stroke="#2E343D", width=1.6 * s)
    c.polygon([(mx + 42 * s, my + 84 * s), (mx + 148 * s, my + 48 * s), (mx + 225 * s, my + 120 * s), (mx + 160 * s, my + 240 * s), (mx + 64 * s, my + 210 * s)], fill="#22262C", stroke="#D4B064", width=1.8 * s)
    c.circle(mx + mw * 0.40, my + mh * 0.54, 9 * s, fill="#F2CF1D")
    du = eo(seg(lt, 1.0, 1.8))
    if du > 0.1:
        dx = mx + mw * 0.40 + du * 116 * s
        dy = my + mh * 0.54 - du * 64 * s
        c.rect(dx - 70 * s * du, dy - 72 * s * du, 140 * s * du, 144 * s * du, fill="#F4F1E8", stroke="#121417", width=2.2 * s)
        if du > 0.8:
            c.rect(dx - 52 * s, dy - 52 * s, 104 * s, 18 * s, fill="#121417")
            c.text("GRID ACT", dx, dy, size=14, color="#121417", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_wipe(c, lt / 0.32 if lt < 0.32 else 0.0)


def scene_stamp_recap(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#121417")
    _draw_top_bug(c)
    for idx, title in enumerate(("01 SOLAR TARIFF DROP", "02 COAL PARITY LINE", "03 GRID POLICY BRIEF")):
        ry = 124 * s + idx * 84 * s
        c.rect(96 * s, ry, c.w * 0.52, 64 * s, fill="#1B1E23", stroke="#F2CF1D", width=1.6 * s)
        c.text(title, 310 * s, ry + 32 * s, size=22, color="#F4F1E8", role="en_sans", bold=True, shadow=None, pass_check=True)
        if lt > 0.5 + idx * 0.4:
            c.polyline([(560 * s, ry + 32 * s), (572 * s, ry + 44 * s), (594 * s, ry + 18 * s)], color="#F2CF1D", width=4.0 * s)
    # Angled VERIFIED stamp slamming onto right panel
    st_u = eo(seg(lt, 1.1, 1.45))
    if st_u > 0.1:
        ang = math.radians(-8.0)
        cx, cy = c.w * 0.78, c.h * 0.42
        bw, bh = 250 * s, 94 * s
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in [(-bw * 0.5, -bh * 0.5), (bw * 0.5, -bh * 0.5), (bw * 0.5, bh * 0.5), (-bw * 0.5, bh * 0.5)]]
        c.polygon(pts, fill="#F2CF1D", stroke="#121417", width=3.4 * s)
        c.text("VERIFIED", cx, cy, size=34, color="#121417", role="en_sans", bold=True, shadow=None, track_id="np_ver")
    _draw_wipe(c, lt / 0.32 if lt < 0.32 else 0.0)


film.scene("sting", 4.5, scene_sting_rundown)
film.scene("splitflap", 4.5, scene_splitflap)
film.scene("threshold", 4.5, scene_threshold_map)
film.scene("recap", 5.0, scene_stamp_recap)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
