"""Archive Light Table — Observatory Glass Plate 1911 (backlit cold grey table, broken glass-negative edge, #FF5A1F 2.5x loupe develop front)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_lighttable_surface, draw_loupe_lens
from movipy.math import lerp

STYLE = "archive-lighttable"

film = Film(
    title_hi="पुराना कांच नेगेटिव",
    title_en="PLATE · ARC-1911-04",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "अंधेरी मेज़ के नीचे की रोशनी जलते ही 1911 की कांच की प्लेट चमक उठती है।", "Backlit table flickers on — glass-plate negative rests with clipped corner.")
film.cue(4.8, 9.2, "ऑप्टिकल लूप प्लेट पर उतरता है और अंदर नेगेटिव को साफ़ पॉज़िटिव बनाता है।", "Optical loupe lands — silver-gelatin negative reverses inside the glass.")
film.cue(9.6, 13.8, "लूप के अंदर नारंगी रेखा पुरानी एंट्री ‘ARC-1911-04’ को सीधे उभारती है।", "Signal underline highlights plate entry ARC-1911-04 at 2.5x magnification.")
film.cue(14.2, 18.2, "पूरे लाइट टेबल पर सभी अभिलेख कार्ड अपने असली नंबरों के साथ सजते हैं।", "Pull back to whole table — glass plate, ledger slip, and catalogue index.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "piano", [62, 65, 69, 72][i % 4], dur=0.38, vel=0.34, pan=-0.12 if i % 2 == 0 else 0.12)
    if i % 4 == 0:
        film.note(t0, "cello", 50, dur=0.65, vel=0.32)

film.hit("relay_click", at=0.22, gain=0.65)
film.hit("loupe_glass", at=4.95, gain=0.72)
film.hit("marker_squeak", at=10.1, pitch=1.1, gain=0.48)
film.hit("glass_chord", at=14.6, f0=523.25, gain=0.58)


def _draw_plate_object(c, cx: float, cy: float, w: float, h: float) -> None:
    s = c.scale
    ws, hs = w * s, h * s
    x0, y0 = cx - ws * 0.5, cy - hs * 0.5
    # Broken-corner glass negative polygon
    pts = [(x0, y0), (x0 + ws - 28 * s, y0), (x0 + ws, y0 + 28 * s), (x0 + ws, y0 + hs), (x0, y0 + hs)]
    c.polygon(pts, fill="#303338", stroke="#15171A", width=2.4 * s)
    c.rect(x0 + 18 * s, y0 + 18 * s, ws - 36 * s, hs - 36 * s, fill="#1E2126", stroke="#686E78", width=1.2 * s)
    # Inverted dark stars (negative exposure)
    for sx, sy, sr in ((0.35, 0.38, 8), (0.62, 0.44, 11), (0.48, 0.64, 6), (0.28, 0.72, 5)):
        c.circle(x0 + ws * sx, y0 + hs * sy, sr * s, fill="#101114")
    c.text("ARC-1911-04", cx, y0 + hs + 54 * s, size=18, color="#15171A", role="mono", bold=True, shadow=None, pass_check=True)


def _draw_positive_stars(c, lx: float, ly: float, lr: float) -> None:
    c.circle(lx, ly, lr, fill="#141820")
    for ox, oy, sr in ((-0.32, -0.22, 12), (0.25, -0.10, 16), (0.04, 0.30, 10), (-0.18, 0.24, 8)):
        c.circle(lx + ox * lr, ly + oy * lr, sr * c.scale, fill="#FFF6DE")
    c.circle(lx + 0.25 * lr, ly - 0.10 * lr, 26 * c.scale, stroke="#FF5A1F", width=2.8 * c.scale)


def scene_table_on(c, lt: float, sd: float) -> None:
    draw_lighttable_surface(c, power_u=eo(seg(lt, 0.05, 0.75)))
    _draw_plate_object(c, c.w * 0.40, c.h * 0.45, 360, 290)


def scene_loupe_land(c, lt: float, sd: float) -> None:
    draw_lighttable_surface(c, 1.0)
    _draw_plate_object(c, c.w * 0.40, c.h * 0.45, 360, 290)
    lx = lerp(c.w * 0.68, c.w * 0.43, eo(seg(lt, 0.1, 1.1)))
    draw_loupe_lens(c, lx, c.h * 0.44, 155, draw_positive_fn=lambda x, y, r: _draw_positive_stars(c, x, y, r))


def scene_reading_plate(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_lighttable_surface(c, 1.0)
    _draw_plate_object(c, c.w * 0.36, c.h * 0.43, 360, 270)
    draw_loupe_lens(c, c.w * 0.38, c.h * 0.43, 152, draw_positive_fn=lambda x, y, r: _draw_positive_stars(c, x, y, r))
    # Ledger reading card right
    rx, ry = c.w * 0.56, c.h * 0.28
    c.rect(rx, ry, 420 * s, 160 * s, fill=(14, 15, 17, 220), stroke="#FF5A1F", width=2.0 * s)
    c.text("CAT · ARC-1911-04", rx + 210 * s, ry + 34 * s, size=16, color="#FF5A1F", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("9.4 mag", rx + 210 * s, ry + 86 * s, size=48, color="#F7F9FB", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("KODAIKANAL OBSERVATORY · PD", rx + 210 * s, ry + 132 * s, size=13, color="#A8B0B8", role="mono", bold=True, shadow=None, pass_check=True)


def scene_table_index(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_lighttable_surface(c, 1.0)
    _draw_plate_object(c, c.w * 0.32, c.h * 0.44, 300, 240)
    draw_loupe_lens(c, c.w * 0.66, c.h * 0.44, 130, draw_positive_fn=lambda x, y, r: _draw_positive_stars(c, x, y, r))
    c.rect(c.w * 0.14, c.h * 0.11, 460 * s, 46 * s, fill=(14, 15, 17, 210), stroke="#FF5A1F", width=1.6 * s)
    c.text("INDEX · 03 ARCHIVAL ITEMS · 1911", c.w * 0.14 + 230 * s, c.h * 0.11 + 23 * s, size=16, color="#F7F9FB", role="mono", bold=True, shadow=None, pass_check=True)


film.scene("on", 4.5, scene_table_on)
film.scene("loupe", 4.5, scene_loupe_land)
film.scene("read", 4.5, scene_reading_plate)
film.scene("index", 5.0, scene_table_index)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
