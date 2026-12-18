"""Data Storytelling — Solar Tariff Fall 2010–2025 (warm cream paper, dot grid, red-blue pencil drawing RdBu marks, pinned notes & coal parity line)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_cream_chart_paper, draw_red_blue_pencil
from movipy.math import clamp, lerp

STYLE = "dataviz"

film = Film(
    title_hi="सौर दर का सफ़र",
    title_en="SOLAR TARIFFS · RS 12 TO 2.45",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "क्रीम कागज़ पर नीली पेंसिल 2010 की पहली सौर बोली 12.1 रुपये बनाती है।", "Red-blue pencil marks 2010 opening auction rate at Rs 12.1 per kWh.")
film.cue(4.8, 9.2, "अक्ष बढ़ने के साथ हर साल नए बिंदु ताल की तरह नीचे उतरते चले जाते हैं।", "Y-axis grows with the story — auction points drop octave by octave.")
film.cue(9.6, 13.8, "यहीं पेंसिल लाल सिरे से मुड़ती है — दरें 3 रुपये कोयले की सीमा से नीचे गिरती हैं।", "Pencil flips to red lead as bids pierce the Rs 3.00 coal parity threshold.")
film.cue(14.2, 18.2, "2025 का बिंदु 2.45 रुपये पर स्थिर होता है और नोट कारण दर्ज करता है।", "Final mark lands at Rs 2.45/kWh — handwritten note pins scale gains.")

# Sonification plonks: pitch descends proportionally with tariff value!
_RATES = [12.1, 10.9, 8.7, 6.4, 5.1, 4.3, 3.1, 2.7, 2.5, 2.45]
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "sub", 43 if i % 8 < 4 else 45, dur=0.35, vel=0.32)
    if i % 2 == 0:
        film.note(t0, "marimba", max(52, 79 - (i // 2)), dur=0.22, vel=0.38, pan=-0.15 if i % 4 == 0 else 0.15)

film.hit("pencil_scratch", at=0.5, d=0.26, gain=0.60)
film.hit("data_plonk", at=5.0, f0=659.0, idx=0.45, gain=0.62)
film.hit("click", at=9.65, pitch=1.1, gain=0.65)
film.hit("data_plonk", at=14.6, f0=329.6, idx=0.6, gain=0.65)

_PTS_N = [(0.14, 0.24), (0.22, 0.28), (0.30, 0.36), (0.38, 0.46), (0.46, 0.54), (0.54, 0.60), (0.62, 0.66), (0.70, 0.70), (0.78, 0.72), (0.86, 0.73)]


def _draw_series(c, count_u: float, parity_u: float = 0.0) -> tuple[float, float]:
    s = c.scale
    # Axes
    ax_x, ax_y0, ax_y1 = c.w * 0.12, c.h * 0.20, c.h * 0.76
    c.line(ax_x, ax_y0, ax_x, ax_y1, color="#1D1B18", width=2.4 * s)
    c.line(ax_x, ax_y1, c.w * 0.89, ax_y1, color="#1D1B18", width=2.4 * s)
    c.text("SOLAR AUCTION TARIFF (INR / KWH)", c.w * 0.34, c.h * 0.13, size=24, color="#1D1B18", role="en_serif", bold=True, shadow=None, pass_check=True)
    # Coal parity horizontal reference line
    if parity_u > 0.01:
        py = c.h * 0.63
        c.line(ax_x, py, lerp(ax_x, c.w * 0.88, clamp(parity_u, 0.0, 1.0)), py, color="#D62828", width=2.4 * s)
        c.text("COAL PARITY · RS 3.00", c.w * 0.24, py - 18 * s, size=15, color="#D62828", role="mono", bold=True, shadow=None, pass_check=True)
    pts = [(c.w * nx, c.h * ny) for nx, ny in _PTS_N]
    n_show = max(1, min(len(pts), int(len(pts) * clamp(count_u, 0.05, 1.0))))
    if n_show >= 2:
        c.polyline(pts[:n_show], color="#1D4E89", width=3.4 * s)
    for idx in range(n_show):
        px, py = pts[idx]
        col = "#D62828" if idx >= 6 else "#1D4E89"
        c.circle(px, py, 8.0 * s, fill=col, stroke="#1D1B18", width=1.8 * s)
    return pts[n_show - 1]


def scene_first_mark(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_cream_chart_paper(c)
    px, py = _draw_series(c, 0.12)
    draw_red_blue_pencil(c, px, py, use_red=False, lift=0.05)
    c.text("2010: RS 12.1", px + 96 * s, py - 34 * s, size=20, color="#1D4E89", role="mono", bold=True, shadow=None, pass_check=True)


def scene_axes_grow(c, lt: float, sd: float) -> None:
    draw_cream_chart_paper(c)
    u = lerp(0.15, 0.65, eo(seg(lt, 0.1, 2.2)))
    px, py = _draw_series(c, u)
    draw_red_blue_pencil(c, px, py, use_red=False, lift=0.1)


def scene_red_turn(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_cream_chart_paper(c)
    u = lerp(0.65, 0.90, eo(seg(lt, 0.1, 1.8)))
    px, py = _draw_series(c, u, parity_u=eo(seg(lt, 0.1, 0.9)))
    draw_red_blue_pencil(c, px, py, use_red=True, lift=0.04)
    c.rect(c.w * 0.64, c.h * 0.24, 240 * s, 96 * s, fill="#FAF6ED", stroke="#D62828", width=2.0 * s)
    c.text("RS 2.50", c.w * 0.64 + 120 * s, c.h * 0.24 + 38 * s, size=38, color="#D62828", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("BELOW COAL BASE", c.w * 0.64 + 120 * s, c.h * 0.24 + 76 * s, size=14, color="#1D1B18", role="mono", bold=True, shadow=None, pass_check=True)


def scene_final_note(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_cream_chart_paper(c)
    px, py = _draw_series(c, 1.0, parity_u=1.0)
    c.circle(px, py, 20 * s, stroke="#D62828", width=2.6 * s)
    c.line(px, py - 20 * s, px - 60 * s, py - 110 * s, color="#D62828", width=2.0 * s)
    c.text("2025 RECORD: RS 2.45 / KWH", px - 135 * s, py - 135 * s, size=20, color="#D62828", role="mono", bold=True, shadow=None, pass_check=True)


film.scene("mark", 4.5, scene_first_mark)
film.scene("axes", 4.5, scene_axes_grow)
film.scene("turn", 4.5, scene_red_turn)
film.scene("note", 5.0, scene_final_note)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
