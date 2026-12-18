"""Isometric Infographic — City Water Loop (flat true 30deg 3-tone isometric diorama, no outlines, tracked ring & Isotype icons)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_iso_prism

STYLE = "iso-infographic"

film = Film(
    title_hi="शहर का जल चक्र",
    title_en="CITY WATER LOOP",
    style=STYLE,
    dur=18.5,
    still_t=10.2,
)

film.cue(0.4, 4.4, "तैरते आइसोमेट्रिक बोर्ड पर तीन रंगों से शहर का जल सिस्टम बसा है।", "Flat three-tone isometric diorama — zero perspective, pure geometric planes.")
film.cue(4.8, 9.2, "पहाड़ी जलाशय से पंप स्टेशन तक डैश रेखा पानी की राह दिखाती है।", "A tracked dashed route carries water from hillside reservoir to pump tower.")
film.cue(9.6, 13.8, "यहाँ एक आइकन दस हज़ार लीटर का प्रतीक है — आइसोटाइप संख्याएँ खुलती हैं।", "Isotype icons multiply quantity visually — each drop equals 10k liters.")
film.cue(14.2, 18.2, "शुद्ध होकर पानी हर ऊँची इमारत से वापस प्रकृति में लौटता है।", "Filtered loops complete the circuit back through the green bio-basin.")

_marimba = [60, 64, 67, 71, 72, 71, 67, 64]
for i in range(44):
    t0 = i * 0.42
    p = _marimba[i % len(_marimba)]
    film.note(t0, "kalimba", p, dur=0.28, vel=0.42, pan=-0.2 if i % 2 == 0 else 0.2)
    if i % 4 == 0:
        film.note(t0, "sub", p - 24, dur=0.60, vel=0.44)

film.hit("pop", at=5.0, gain=0.48)
film.hit("hud_lock", at=9.6, gain=0.45)
film.hit("bell_chime", at=14.6, gain=0.42)


def _draw_water_board(c, tracker_u: float, show_isotype: bool = False) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#EAF0F6")
    # Floating Monument-Valley-style plinth with soil strata (zero outlines!)
    cx, cy = c.w * 0.50, c.h * 0.50
    draw_iso_prism(c, cx, cy, 420 * s, 420 * s, 46 * s, top_col="#C6E2B5", left_col="#8B6F52", right_col="#6F5740", stroke=None)
    # Station 1 (Left): Reservoir tank
    p1 = (cx - 190 * s, cy - 10 * s)
    draw_iso_prism(c, p1[0], p1[1] - 42 * s, 82 * s, 82 * s, 42 * s, top_col="#4DA8E8", left_col="#2F80B8", right_col="#1F5F8E")
    # Station 2 (Center-back): Pump tower
    p2 = (cx, cy - 92 * s)
    draw_iso_prism(c, p2[0], p2[1] - 84 * s, 64 * s, 64 * s, 84 * s, top_col="#F7D06B", left_col="#D8A73A", right_col="#B88622")
    # Station 3 (Right): Twin residential blocks
    p3 = (cx + 185 * s, cy - 6 * s)
    draw_iso_prism(c, p3[0] - 28 * s, p3[1] - 110 * s, 52 * s, 52 * s, 110 * s, top_col="#F2F4F8", left_col="#CBD4E0", right_col="#9BA8BA")
    draw_iso_prism(c, p3[0] + 44 * s, p3[1] - 72 * s, 44 * s, 44 * s, 72 * s, top_col="#F2F4F8", left_col="#CBD4E0", right_col="#9BA8BA")
    # Isometric dashed route connecting p1 -> p2 -> p3
    pts = [p1, p2, p3]
    for a, b in ((p1, p2), (p2, p3)):
        for step in range(9):
            u0 = step / 9.0
            u1 = (step + 0.5) / 9.0
            c.line(a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0, a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1, color="#1D56B8", width=4.0 * s)
    # Tracked beacon ring sliding along Z-route
    if tracker_u <= 0.5:
        k = tracker_u * 2.0
        tx = pts[0][0] + (pts[1][0] - pts[0][0]) * k
        ty = pts[0][1] + (pts[1][1] - pts[0][1]) * k
    else:
        k = (tracker_u - 0.5) * 2.0
        tx = pts[1][0] + (pts[2][0] - pts[1][0]) * k
        ty = pts[1][1] + (pts[2][1] - pts[1][1]) * k
    c.ellipse(tx, ty, 32 * s, 17 * s, stroke="#FF4A5C", width=4.2 * s)
    c.circle(tx, ty - 16 * s, 11 * s, fill="#FF4A5C")
    # Isotype icon bar at top-right when active
    if show_isotype:
        bx, by = c.w * 0.68, c.h * 0.14
        bw = c.w * 0.26
        c.rect(bx, by, bw, 126 * s, fill="#122442", radius=12 * s)
        c.text("40,000 L / DAY", bx + bw * 0.5, by + 30 * s, size=20, color="#FFE066", role="mono", bold=True, shadow=None, pass_check=True)
        for d in range(4):
            dx = bx + bw * (0.17 + d * 0.22)
            dy = by + 84 * s
            c.circle(dx, dy + 6 * s, 15 * s, fill="#58C8FF")
            c.polygon([(dx, dy - 20 * s), (dx + 14 * s, dy + 3 * s), (dx - 14 * s, dy + 3 * s)], fill="#58C8FF")


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_water_board(c, 0.08, show_isotype=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.07, c.h * 0.10, c.w * 0.38, 114 * s, fill=(18, 36, 66, int(238 * ta)), radius=12 * s)
    c.text("शहर का जल चक्र", c.w * 0.26, c.h * 0.142, size=38, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="iso_hi")
    c.text("CITY WATER LOOP", c.w * 0.26, c.h * 0.192, size=20, color="#7CE0FF", role="en_sans", bold=True, alpha=ta, shadow=None, track_id="iso_en")


def scene_route(c, lt: float, sd: float) -> None:
    _draw_water_board(c, eo(lt / sd) * 0.55, show_isotype=False)


def scene_isotype(c, lt: float, sd: float) -> None:
    _draw_water_board(c, 0.55 + (lt / sd) * 0.35, show_isotype=True)


def scene_loop(c, lt: float, sd: float) -> None:
    _draw_water_board(c, 0.90 + 0.10 * math.sin(lt * 2.0), show_isotype=True)


film.scene("open", 4.5, scene_open)
film.scene("route", 4.5, scene_route)
film.scene("isotype", 4.5, scene_isotype)
film.scene("loop", 5.0, scene_loop)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
