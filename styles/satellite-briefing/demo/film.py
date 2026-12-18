"""Satellite Briefing — Chilika Lagoon Tidal Channel Shift (monochrome orthophoto plate, true-colour spectral window, amber range measurement, reticle frame)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_sat_chrome, draw_satellite_plate
from movipy.math import lerp

STYLE = "satellite-briefing"

film = Film(
    title_hi="चिल्का मुहाना",
    title_en="CHILIKA CHANNEL · SILT AUDIT",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "ऊपरी उपग्रह तस्वीर को ग्रे-स्केल पर जाँचते हैं — रेत की पट्टी साफ़ दिखती है।", "Orbital pass graded to analyst grey — barrier spit clearly outlined.")
film.cue(4.8, 9.2, "सफ़ेद रेंज लाइन 1994 से खिसके समुद्री मुहाने की असल दूरी 2.4 किमी नापती है।", "White reticle locks old inlet — range line measures 2.4 km migration.")
film.cue(9.6, 13.8, "यहीं कहानी मुड़ती है: स्पेक्ट्रल खिड़की में असली रंग हरा और नीला लौटता है।", "Turn frame: spectral window restores true coastal colour over the cut.")
film.cue(14.2, 18.2, "नापा गया नया ज्वारीय चैनल साफ़ खुलता है — सटीक डेटा के साथ।", "Lock brackets open around the tidal pass — 2.4 km drift verified.")

# Telemetry FM pings + dry pulse bass + wet glass turn
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "pulse", 45 if i % 8 < 4 else 48, dur=0.35, vel=0.36)
    if i % 2 == 0:
        film.note(t0, "fm_ping", [69, 72, 76, 81][i % 4], dur=0.22, vel=0.34, pan=-0.18 if i % 4 == 0 else 0.18)

film.hit("radar_ping", at=0.45, f0=1180.0, gain=0.55)
film.hit("geiger_tick", at=5.2, pitch=1.1, gain=0.48)
film.hit("brass_stab", at=9.65, f0=196.0, gain=0.68)
film.hit("hud_lock", at=15.0, f0=880.0, gain=0.58)


def scene_orbit_grade(c, lt: float, sd: float) -> None:
    s = c.scale
    z = lerp(0.72, 1.05, eo(seg(lt, 0.0, sd)))
    draw_satellite_plate(c, pan_x=lt * 14.0, pan_y=lt * 8.0, zoom=z, color_u=0.0)
    # Faint cartographic historical map outline claim
    c.polyline([(c.w * 0.30, c.h * 0.25), (c.w * 0.44, c.h * 0.44), (c.w * 0.36, c.h * 0.72)], color="#2E70CE", width=2.4 * s)
    c.text("1994 CHART OUTLINE", c.w * 0.36, c.h * 0.21, size=15, color="#2E70CE", role="mono", bold=True, shadow=None, pass_check=True)
    draw_sat_chrome(c, "19.67 N  85.48 E", "2.0 KM", "LANDSAT · ANALYST GREY")


def scene_range_measure(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_satellite_plate(c, pan_x=65.0 + lt * 6.0, pan_y=40.0, zoom=1.18, color_u=0.0)
    ax, ay = c.w * 0.34, c.h * 0.46
    bx, by = c.w * 0.64, c.h * 0.36
    u = eo(seg(lt, 0.3, 1.6))
    cx, cy = lerp(ax, bx, u), lerp(ay, by, u)
    c.circle(ax, ay, 18 * s, stroke="#F2F5F6", width=2.0 * s)
    c.line(ax, ay, cx, cy, color="#FFBE55", width=2.8 * s)
    if u > 0.8:
        c.circle(bx, by, 18 * s, stroke="#FFBE55", width=2.2 * s)
    km = 2.4 * u
    c.rect(c.w * 0.66, c.h * 0.48, 250 * s, 96 * s, fill=(7, 11, 14, 215), stroke="#FFBE55", width=1.6 * s)
    c.text(f"{km:.1f} km", c.w * 0.66 + 125 * s, c.h * 0.48 + 38 * s, size=48, color="#FFBE55", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("CHANNEL DRIFT", c.w * 0.66 + 125 * s, c.h * 0.48 + 78 * s, size=14, color="#A1A7A9", role="mono", bold=True, shadow=None, pass_check=True)
    draw_sat_chrome(c, "19.67 N  85.48 E", "1.0 KM", "SENTINEL-2 · MEASURED")


def scene_true_colour_turn(c, lt: float, sd: float) -> None:
    s = c.scale
    wx, wy, ww, wh = c.w * 0.32, c.h * 0.22, c.w * 0.42, c.h * 0.50
    draw_satellite_plate(c, pan_x=90.0 + lt * 4.0, pan_y=42.0, zoom=1.24, color_u=0.0, window_rect=(wx, wy, ww, wh))
    c.line(c.w * 0.36, c.h * 0.52, c.w * 0.68, c.h * 0.40, color="#FFBE55", width=2.6 * s)
    c.circle(c.w * 0.68, c.h * 0.40, 24 * s, stroke="#F2F5F6", width=2.2 * s)
    c.text("NEW INLET CUT", c.w * 0.68, c.h * 0.33, size=16, color="#FFBE55", role="mono", bold=True, shadow=None, pass_check=True)
    draw_sat_chrome(c, "19.67 N  85.48 E", "500 M", "TRUE COLOUR · 2026")


def scene_reticle_climb(c, lt: float, sd: float) -> None:
    s = c.scale
    z = lerp(1.24, 0.85, eo(seg(lt, 0.2, sd)))
    draw_satellite_plate(c, pan_x=110.0, pan_y=46.0, zoom=z, color_u=1.0)
    pad = lerp(160.0, 56.0, eo(seg(lt, 0.3, 1.5))) * s
    rx0, ry0, rx1, ry1 = c.w * 0.28 - pad, c.h * 0.28 - pad * 0.4, c.w * 0.72 + pad, c.h * 0.68 + pad * 0.4
    bl = 32 * s
    for bx, by, dx, dy in ((rx0, ry0, 1, 1), (rx1, ry0, -1, 1), (rx0, ry1, 1, -1), (rx1, ry1, -1, -1)):
        c.line(bx, by, bx + dx * bl, by, color="#FFBE55", width=3.2 * s)
        c.line(bx, by, bx, by + dy * bl, color="#FFBE55", width=3.2 * s)
    c.rect(c.w * 0.5 - 210 * s, c.h * 0.40, 420 * s, 96 * s, fill=(7, 11, 14, 215), stroke="#FFBE55", width=2.0 * s)
    c.text("2.4 KM SHIFT VERIFIED", c.w * 0.5, c.h * 0.40 + 48 * s, size=24, color="#FFBE55", role="mono", bold=True, shadow=None, pass_check=True)
    draw_sat_chrome(c, "19.67 N  85.48 E", "2.0 KM", "AUDIT COMPLETE · CC BY")


film.scene("orbit", 4.5, scene_orbit_grade)
film.scene("range", 4.5, scene_range_measure)
film.scene("turn", 4.5, scene_true_colour_turn)
film.scene("climb", 5.0, scene_reticle_climb)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
