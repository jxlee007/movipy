"""Transit Map — Harbour Loop Metro Diagram (printed warm #F2EEE5 octilinear sheet on dark table, glowing pen tips, river tunnel, enamel odometer)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_transit_line_with_tip, draw_transit_sheet
from movipy.math import lerp

STYLE = "transit-map"

film = Film(
    title_hi="बंदरगाह मेट्रो मानचित्र",
    title_en="HARBOUR LOOP · 38 KM",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "कागज की शीट पर आठ दिशाओं वाली लाल और नीली मेट्रो लाइनें चमकती कलम से खिंचती हैं।", "Glowing pen tip inks octilinear Red Line on physical paper sheet.")
film.cue(4.8, 9.2, "समुद्री खाड़ी के नीचे रेल लाइन डैश सुरंग बनकर पानी की पट्टी पार करती है।", "Crossing beneath pale blue bay water — track switches to cased dashed tunnel.")
film.cue(9.6, 13.8, "यहीं दूसरी लाइन मिलते ही चौकोर जंक्शन कैप्सूल और इनेमल मीटर 38 किमी पर रुकते हैं।", "Gold Line arrives — interchange capsule drops while odometer locks 38 KM.")
film.cue(14.2, 18.2, "आख़िरी शॉट में पूरा मेट्रो नेटवर्क और कोने का शीर्षक कार्टूश एक साथ दिखते हैं।", "Full octilinear network revealed on the table — cartouche & 4 routes live.")

# Layered percussion per transit line added
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "marimba", [60, 64, 67, 72][i % 4], dur=0.22, vel=0.38, pan=-0.15 if i % 2 == 0 else 0.15)
    if i >= 12 and i % 2 == 0:
        film.note(t0, "glockenspiel", [76, 79, 84, 88][i % 4], dur=0.24, vel=0.32, pan=0.22)

film.hit("marker_squeak", at=0.5, pitch=1.1, gain=0.45)
film.hit("sonar_sweep", at=5.1, f0=640.0, gain=0.50)
film.hit("thump", at=9.85, f=68.0, gain=0.68)
film.hit("bell_chime", at=14.6, f0=784.0, gain=0.58)

_RED_LINE = [(0.14, 0.30), (0.34, 0.30), (0.46, 0.42), (0.46, 0.68), (0.64, 0.68)]
_BLUE_LINE = [(0.16, 0.72), (0.34, 0.72), (0.52, 0.54), (0.52, 0.32), (0.78, 0.32)]
_GOLD_LINE = [(0.22, 0.42), (0.66, 0.42), (0.80, 0.56)]


def _draw_odometer(c, km_val: int) -> None:
    s = c.scale
    c.rect(44 * s, 36 * s, 292 * s, 70 * s, fill="#1B1C1E", stroke="#3C3E44", width=2.0 * s, radius=10 * s)
    c.text("ROUTE LEN", 126 * s, 58 * s, size=13, color="#B2ADA2", role="mono", bold=True, shadow=None, pass_check=True)
    c.rect(210 * s, 46 * s, 112 * s, 48 * s, fill="#F2EEE5", radius=6 * s)
    c.text(f"{km_val:02d} KM", 266 * s, 70 * s, size=22, color="#1B1C1E", role="mono", bold=True, shadow=None, pass_check=True)


def _draw_stops(c, pts, col: str) -> None:
    s = c.scale
    for x_n, y_n in pts:
        c.circle(c.w * x_n, c.h * y_n, 8.5 * s, fill="#FFFFFF", stroke=col, width=4.0 * s)


def scene_pen_red(c, lt: float, sd: float) -> None:
    draw_transit_sheet(c, tilt=0.1)
    pts = [(c.w * x, c.h * y) for x, y in _RED_LINE]
    u = eo(seg(lt, 0.1, 2.2))
    draw_transit_line_with_tip(c, pts, u, "#E3002B")
    _draw_stops(c, _RED_LINE[: max(1, int(u * len(_RED_LINE)))], "#E3002B")
    _draw_odometer(c, int(14 * u))


def scene_river_tunnel(c, lt: float, sd: float) -> None:
    draw_transit_sheet(c, tilt=0.45)
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _RED_LINE], 1.0, "#E3002B")
    _draw_stops(c, _RED_LINE, "#E3002B")
    u = eo(seg(lt, 0.15, 2.0))
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _BLUE_LINE], u, "#24346E", dashed=True)
    _draw_odometer(c, 14 + int(12 * u))


def scene_interchange_fall(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_transit_sheet(c, tilt=0.35)
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _RED_LINE], 1.0, "#E3002B")
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _BLUE_LINE], 1.0, "#24346E", dashed=True)
    u = eo(seg(lt, 0.1, 1.4))
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _GOLD_LINE], u, "#D49B1A")
    # Falling interchange capsule where lines intersect at (0.46, 0.42)
    cap_scale = lerp(2.2, 1.0, eo(seg(lt, 0.6, 1.1)))
    c.rect(c.w * 0.46 - 22 * s * cap_scale, c.h * 0.42 - 14 * s * cap_scale, 44 * s * cap_scale, 28 * s * cap_scale, fill="#FFFFFF", stroke="#1B1C1E", width=4.0 * s, radius=14 * s)
    c.text("DOCK HUB", c.w * 0.36, c.h * 0.37, size=18, color="#1B1C1E", role="en_sans", bold=True, shadow=None, pass_check=True)
    _draw_odometer(c, 26 + int(12 * u))


def scene_whole_network(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_transit_sheet(c, tilt=0.08)
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _RED_LINE], 1.0, "#E3002B")
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _BLUE_LINE], 1.0, "#24346E", dashed=True)
    draw_transit_line_with_tip(c, [(c.w * x, c.h * y) for x, y in _GOLD_LINE], 1.0, "#D49B1A")
    _draw_stops(c, _RED_LINE, "#E3002B")
    _draw_stops(c, _BLUE_LINE, "#24346E")
    _draw_stops(c, _GOLD_LINE, "#D49B1A")
    c.rect(c.w * 0.67, c.h * 0.14, 240 * s, 94 * s, fill="#F2EEE5", stroke="#1B1C1E", width=2.4 * s)
    c.text("HARBOUR METRO", c.w * 0.67 + 120 * s, c.h * 0.14 + 34 * s, size=18, color="#1B1C1E", role="en_sans", bold=True, shadow=None, pass_check=True)
    c.text("3 LINES · 38 KM", c.w * 0.67 + 120 * s, c.h * 0.14 + 68 * s, size=14, color="#4A4740", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_odometer(c, 38)


film.scene("red", 4.5, scene_pen_red)
film.scene("tunnel", 4.5, scene_river_tunnel)
film.scene("hub", 4.5, scene_interchange_fall)
film.scene("full", 5.0, scene_whole_network)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
