"""Flow-field Wind Lines — Bay Passage Wind (warm sea chart #ECE0C4, RK2 streamlines, island deflection & vermilion lee eddy)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.film_light import draw_rk2_streamline_chart

STYLE = "flow-field"

film = Film(
    title_hi="खाड़ी की पवन धाराएँ",
    title_en="BAY PASSAGE · FLOW-FIELD",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "गरम समुद्री चार्ट पर हज़ारों नीली-काली पवन रेखाएँ शांत खाड़ी में बहती हैं।", "Engraved warm sea chart: continuous RK2 streamlines carry calm blue-black wind.")
film.cue(4.8, 9.2, "द्वीप के किनारे टकराकर हवा मुड़ती है और पीछे सिंदूरी भँवर तेज़ होता है।", "Island relief twists the flow — ochre and vermilion mark rising wind speed.")
film.cue(9.6, 13.8, "गेज पट्टी बताती है कि शीर्ष वेग चालीस मीटर प्रति सेकंड के पार पहुँचा।", "Printed Beaufort legend cartouche verifies 42 m/s gale threshold in vermilion.")
film.cue(14.2, 18.2, "आगे खुले समुद्र में भँवर खुलता है और रेखाएँ वापस नीली-काली हो जाती हैं।", "Downstream over open sea, the eddy unwinds back into steady ink lines.")

# Sustained low strings + harp per legend row + subtle air/wind bed feel
_ff = [50, 53, 57, 62, 57, 53, 52, 50]
for i in range(44):
    t0 = i * 0.42
    if 13.8 <= t0 <= 14.3:
        continue  # Short breath before relaxing field
    p = _ff[i % len(_ff)]
    film.note(t0, "pad", p - 12, dur=0.9, vel=0.35)
    if i % 2 == 0:
        film.note(t0, "harp", p + 12, dur=0.45, vel=0.32, pan=-0.2 if i % 4 == 0 else 0.2)

film.hit("whoosh", at=5.0, gain=0.45)
film.hit("bell_chime", at=9.8, gain=0.40)


def _wind_field(x: float, y: float, t: float, eddy_strength: float) -> tuple[float, float]:
    # Uniform west-to-east base trade flow + potential deflection round island at (-0.18, 0.0) + leeward vortex at (0.28, 0.04)
    dx_i = x + 0.18
    dy_i = y
    r2_i = dx_i * dx_i + dy_i * dy_i + 0.03
    vx = 0.72 + eddy_strength * 0.18 * (dy_i * dy_i - dx_i * dx_i) / r2_i
    vy = 0.06 - eddy_strength * 0.36 * (dx_i * dy_i) / r2_i
    # Leeward vortex
    dx_v = x - 0.26
    dy_v = y - 0.04
    r2_v = dx_v * dx_v + dy_v * dy_v + 0.015
    swirl = eddy_strength * 0.55 / (r2_v + 0.08)
    vx += -dy_v * swirl
    vy += dx_v * swirl
    return (vx, vy)


def _island_polys(c) -> list[list[tuple[float, float]]]:
    s = c.scale
    cx, cy = c.w * 0.41, c.h * 0.46
    island = [
        (cx - 72 * s, cy + 12 * s),
        (cx - 42 * s, cy - 52 * s),
        (cx + 22 * s, cy - 64 * s),
        (cx + 68 * s, cy - 16 * s),
        (cx + 46 * s, cy + 54 * s),
        (cx - 28 * s, cy + 58 * s),
    ]
    return [island]


def _draw_legend_cartouche(c, peak_ms: int) -> None:
    s = c.scale
    bx, by = c.w * 0.70, c.h * 0.12
    c.rect(bx, by, c.w * 0.24, 152 * s, fill="#ECE0C4", stroke="#262C38", width=2.2 * s)
    c.rect(bx + 6 * s, by + 6 * s, c.w * 0.24 - 12 * s, 140 * s, stroke="#5C4E37", width=1.1 * s)
    c.text("WIND SCALE (M/S)", bx + c.w * 0.12, by + 28 * s, size=16, color="#262C38", role="mono", bold=True, shadow=None, pass_check=True)
    bands = [("#262C38", "12"), ("#3E525C", "20"), ("#9E6828", "30"), ("#C83A24", f"{peak_ms}")]
    for idx, (col, txt) in enumerate(bands):
        rx = bx + (20 + idx * 96) * s
        c.rect(rx, by + 58 * s, 72 * s, 18 * s, fill=col)
        c.text(txt, rx + 36 * s, by + 98 * s, size=16, color=col, role="mono", bold=True, shadow=None, pass_check=True)


def scene_calm(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_rk2_streamline_chart(c, lambda x, y, t: _wind_field(x, y, t, 0.25), lt, _island_polys(c))
    c.text("BAY ISLAND", c.w * 0.41, c.h * 0.46, size=16, color="#262C38", role="en_serif", bold=True, shadow=None)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.rect(c.w * 0.07, c.h * 0.10, c.w * 0.36, 108 * s, fill=(236, 224, 196, int(238 * ta)), stroke=(38, 44, 56, int(245 * ta)), width=2.2 * s)
        c.text("खाड़ी की पवन धाराएँ", c.w * 0.25, c.h * 0.142, size=34, color="#262C38", role="hi_serif", bold=True, alpha=ta, shadow=None, track_id="fl_hi")
        c.text("BAY PASSAGE · STREAMLINES", c.w * 0.25, c.h * 0.19, size=18, color="#3E525C", role="en_serif", alpha=ta, shadow=None, track_id="fl_en")


def scene_eddy(c, lt: float, sd: float) -> None:
    draw_rk2_streamline_chart(c, lambda x, y, t: _wind_field(x, y, t, 0.25 + 1.05 * eo(seg(lt, 0.2, 2.2))), lt + 4.5, _island_polys(c))
    c.text("LEEWARD EDDY", c.w * 0.62, c.h * 0.36, size=17, color="#9E6828", role="mono", bold=True, shadow=None)


def scene_verdict(c, lt: float, sd: float) -> None:
    draw_rk2_streamline_chart(c, lambda x, y, t: _wind_field(x, y, t, 1.35), lt + 9.0, _island_polys(c))
    _draw_legend_cartouche(c, 42)
    c.text("BAY ISLAND", c.w * 0.41, c.h * 0.46, size=16, color="#262C38", role="en_serif", bold=True, shadow=None)


def scene_relax(c, lt: float, sd: float) -> None:
    u = 1.0 - eo(seg(lt, 0.2, 2.5))
    draw_rk2_streamline_chart(c, lambda x, y, t: _wind_field(x, y, t, 0.20 + 1.15 * u), lt + 13.5, _island_polys(c))
    _draw_legend_cartouche(c, int(18 + 24 * u))


film.scene("calm", 4.5, scene_calm)
film.scene("eddy", 4.5, scene_eddy)
film.scene("verdict", 4.5, scene_verdict)
film.scene("relax", 5.0, scene_relax)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
