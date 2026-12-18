"""Pen Plotter — Contour Peak 4820m (flatbed gantry + real multi-pen ink plotting on warm drafting paper under studio lamp)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_plotter_gantry

STYLE = "pen-plotter"

film = Film(
    title_hi="कॉन्टूर शिखर · प्लॉटर",
    title_en="CONTOUR PEAK · PLOTTER",
    style=STYLE,
    dur=18.5,
    still_t=10.2,
)

film.cue(0.4, 4.4, "गरम मेज़ की रोशनी में पेन प्लॉटर कागज़ पर भूरे घेरे उतारता है।", "Under one desk lamp, a flatbed plotter draws brown elevation contours.")
film.cue(4.8, 9.2, "हर परत क्रम से आगे बढ़ती है — गैन्ट्री का भार स्याही की नोक पर चलता है।", "Gantry and sled glide mechanically as nested altitude rings grow outward.")
film.cue(9.6, 13.8, "नीली स्याही बदली जाती है, फिर लाल पेन शिखर मार्ग उकेरता है!", "Pen swaps at the rack — crimson summit path traces straight to peak 4820m.")
film.cue(14.2, 18.2, "अंतिम शीर्षक भी पेन की दोहरी रेखा से कागज़ पर लिखा जाता है।", "Plotted stroke lettering signs off 4820m as the red pen returns home.")

_harp = [57, 60, 64, 69, 64, 60, 55, 57]
for i in range(44):
    t0 = i * 0.42
    p = _harp[i % len(_harp)]
    film.note(t0, "harp", p, dur=0.45, vel=0.35, pan=-0.18 if i % 2 == 0 else 0.18)
    if i % 4 == 0:
        film.hit("plotter_servo", at=t0, gain=0.22)

film.hit("click", at=9.6, gain=0.55)
film.hit("bell_chime", at=15.0, gain=0.45)


def _contour_pts(cx: float, cy: float, rx: float, ry: float, wobble: float, n: int = 44) -> list[tuple[float, float]]:
    pts = []
    for k in range(n + 1):
        ang = (k / n) * math.tau
        rad = 1.0 + wobble * (0.45 * math.sin(ang * 3) + 0.35 * math.cos(ang * 5))
        pts.append((cx + math.cos(ang) * rx * rad, cy + math.sin(ang) * ry * rad))
    return pts


def _draw_plotted_map(c, ring_u: float, path_u: float, pen_x: float, pen_y: float, pen_col: str) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F2EAD8")
    # Desk lamp warm corner illumination wash
    for frac, a in ((0.60, 10), (0.48, 11), (0.36, 12), (0.25, 13), (0.15, 14)):
        c.circle(c.w * 0.78, c.h * 0.18, c.w * frac, fill=(255, 232, 180, a))
    cx, cy = c.w * 0.50, c.h * 0.46
    # Progressive contour rings plotted in brown/navy archival drafting inks
    rings = [
        (290 * s, 165 * s, 0.12, "#7C5A3C", 0.0),
        (225 * s, 128 * s, 0.15, "#7C5A3C", 0.25),
        (165 * s, 95 * s, 0.18, "#224675", 0.50),
        (105 * s, 62 * s, 0.16, "#224675", 0.75),
    ]
    for rx, ry, wob, col, start_u in rings:
        frac = max(0.0, min(1.0, (ring_u - start_u) / 0.25))
        if frac > 0.01:
            pts = _contour_pts(cx, cy, rx, ry, wob)
            take = max(2, int(len(pts) * frac))
            c.polyline(pts[:take], color=col, width=2.4 * s)
    # Crimson summit trail plotted after contours
    if path_u > 0.01:
        trail = [(cx - 280 * s, cy + 120 * s), (cx - 170 * s, cy + 45 * s), (cx - 88 * s, cy + 14 * s), (cx - 20 * s, cy - 12 * s), (cx + 12 * s, cy - 6 * s)]
        seg_cnt = max(2, int(len(trail) * path_u))
        c.polyline(trail[:seg_cnt], color="#C82C26", width=3.4 * s)
    draw_plotter_gantry(c, pen_x, pen_y, pen_col=pen_col)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    u = lt / sd
    pts = _contour_pts(c.w * 0.50, c.h * 0.46, 290 * s, 165 * s, 0.12)
    px, py = pts[min(len(pts) - 1, int(u * (len(pts) - 1)))]
    _draw_plotted_map(c, ring_u=0.25 * u, path_u=0.0, pen_x=px, pen_y=py, pen_col="#7C5A3C")
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.06, c.h * 0.10, c.w * 0.36, 108 * s, fill=(242, 234, 216, int(242 * ta)), stroke=(124, 90, 60, int(245 * ta)), width=2.2 * s)
    c.text("कॉन्टूर शिखर · प्लॉटर", c.w * 0.24, c.h * 0.14, size=34, color="#262019", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="pp_hi")
    c.text("CONTOUR PEAK · 4820M", c.w * 0.24, c.h * 0.188, size=18, color="#C82C26", role="mono", bold=True, alpha=ta, shadow=None, track_id="pp_en")


def scene_contours(c, lt: float, sd: float) -> None:
    s = c.scale
    u = lt / sd
    pts = _contour_pts(c.w * 0.50, c.h * 0.46, 165 * s, 95 * s, 0.18)
    px, py = pts[min(len(pts) - 1, int(u * (len(pts) - 1)))]
    _draw_plotted_map(c, ring_u=0.25 + 0.75 * u, path_u=0.0, pen_x=px, pen_y=py, pen_col="#224675")


def scene_summit_path(c, lt: float, sd: float) -> None:
    s = c.scale
    u = eo(lt / sd)
    px = c.w * 0.50 - 280 * s + u * 292 * s
    py = c.h * 0.46 + 120 * s - u * 126 * s
    _draw_plotted_map(c, ring_u=1.0, path_u=u, pen_x=px, pen_y=py, pen_col="#C82C26")


def scene_signoff(c, lt: float, sd: float) -> None:
    _draw_plotted_map(c, ring_u=1.0, path_u=1.0, pen_x=c.w * 0.84, pen_y=c.h * 0.20, pen_col="#C82C26")
    c.text("4820.4 M · PEAK", c.w * 0.50, c.h * 0.38, size=24, color="#C82C26", role="mono", bold=True, shadow=None, track_id="pp_pk")


film.scene("open", 4.5, scene_open)
film.scene("contours", 4.5, scene_contours)
film.scene("summit_path", 4.5, scene_summit_path)
film.scene("signoff", 5.0, scene_signoff)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
