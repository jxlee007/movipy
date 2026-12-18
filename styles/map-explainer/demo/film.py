"""3D Map Explainer — Konkan Coastal Tunnel & Relief (bathymetric sea #0E2230->#1F5A5C, 3x relief hills, glowing amber #FFA63D alignment, rock cutaway)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_relief_map

STYLE = "map-explainer"

film = Film(
    title_hi="कोंकण पर्वत सुरंग",
    title_en="KONKAN PASS · 6.4 KM CUT",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "गहरे समुद्र की गहराई के साथ तटीय पहाड़ों की तीन गुना उभरी सतह दिखाई देती है।", "3x vertical exaggeration stands coastal escarpment above bathymetry sea.")
film.cue(4.8, 9.2, "चमकती एम्बर रेखा पहाड़ी ढलान के असली रास्ते के साथ सुरंग मार्ग खींचती है।", "Amber route ignites along the pass contour on dark-cased alignment.")
film.cue(9.6, 13.8, "नक़्शे को बीच से काटने पर अंदर चट्टान की परत और 6.4 किमी लंबाई दिखती है।", "Cross-section slices open the ridge — 6.4 km tunnel profile below crest.")
film.cue(14.2, 18.2, "ऊपर उठते कैमरे में पूरा तटीय गलियारा और समुद्री सीमा एक साथ उभरते हैं।", "Camera climbs back over full coastal corridor — relief & route verified.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "cello", 43 if i % 8 < 4 else 45, dur=0.38, vel=0.36)
    if i % 2 == 0:
        film.note(t0, "pizz", [55, 58, 62, 67][i % 4], dur=0.18, vel=0.34, pan=-0.16 if i % 4 == 0 else 0.16)

film.hit("sonar_sweep", at=0.5, f0=520.0, gain=0.55)
film.hit("ignite", at=4.95, gain=0.58)
film.hit("chisel_cut", at=9.8, d=0.22, gain=0.65)
film.hit("bell_chime", at=14.8, f0=587.3, gain=0.58)

_ROUTE = [(0.16, 0.70), (0.28, 0.62), (0.39, 0.54), (0.49, 0.49), (0.61, 0.52), (0.74, 0.62)]


def _draw_map_hud(c, label: str, val: str = "") -> None:
    s = c.scale
    c.rect(42 * s, 26 * s, 360 * s, 40 * s, fill=(10, 22, 32, 210), stroke="#1F5A5C", width=1.4 * s)
    c.text(label, 222 * s, 46 * s, size=14, color="#BCDBE6", role="mono", bold=True, shadow=None, pass_check=True)
    if val:
        c.rect(c.w - 300 * s, 30 * s, 256 * s, 108 * s, fill=(10, 22, 32, 220), stroke="#FFA63D", width=1.8 * s)
        c.text(val, c.w - 172 * s, 72 * s, size=44, color="#FFA63D", role="mono", bold=True, shadow=None, pass_check=True)
        c.text("EXAGGERATION 3X", c.w - 172 * s, 114 * s, size=13, color="#E8D2A6", role="mono", bold=True, shadow=None, pass_check=True)


def scene_relief_arrive(c, lt: float, sd: float) -> None:
    pts = [(c.w * x, c.h * y) for x, y in _ROUTE]
    draw_relief_map(c, pts, route_u=0.0, cut_u=0.0)
    _draw_map_hud(c, "KONKAN COAST · SRTM 30M", "6.4 KM")


def scene_route_ignite(c, lt: float, sd: float) -> None:
    pts = [(c.w * x, c.h * y) for x, y in _ROUTE]
    u = eo(seg(lt, 0.2, 2.0))
    draw_relief_map(c, pts, route_u=u, cut_u=0.0)
    _draw_map_hud(c, "ROUTE SCHEMATIC · AMBER", f"{6.4 * u:.1f} KM")


def scene_cut_open(c, lt: float, sd: float) -> None:
    pts = [(c.w * x, c.h * y) for x, y in _ROUTE]
    cu = eo(seg(lt, 0.2, 1.4))
    draw_relief_map(c, pts, route_u=1.0, cut_u=cu)
    c.text("BASALT PROFILE · -140 M", c.w * 0.50, c.h * 0.67, size=20, color="#F6EEE0", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_map_hud(c, "SECTION AA · CUT OPEN", "6.4 KM")


def scene_climb_corridor(c, lt: float, sd: float) -> None:
    pts = [(c.w * x, c.h * y) for x, y in _ROUTE]
    draw_relief_map(c, pts, route_u=1.0, cut_u=0.25)
    _draw_map_hud(c, "CORRIDOR VERIFIED · CC BY", "6.4 KM")


film.scene("arrive", 4.5, scene_relief_arrive)
film.scene("ignite", 4.5, scene_route_ignite)
film.scene("cut", 4.5, scene_cut_open)
film.scene("climb", 5.0, scene_climb_corridor)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
