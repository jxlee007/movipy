"""Projection-Mapped Model — Sabarmati Riverfront Massing (matte white blocks on dark plinth, projector layers painting zones, low sun clock, house lights return)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_projection_model
from movipy.math import lerp

STYLE = "white-model"

film = Film(
    title_hi="सफ़ेद वास्तु मॉडल",
    title_en="RIVERFRONT MASSING · 1:2000",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "अंधेरे कमरे की मेज़ पर नदी किनारे बसा शुद्ध सफ़ेद वास्तु मॉडल खड़ा है।", "House lights drop — white riverfront massing stands on the dark plinth.")
film.cue(4.8, 9.2, "प्रोजेक्टर की नीली रोशनी सिर्फ़ 1990 से पहले बनी पुरानी इमारतों को छूती है।", "Projector illuminates pre-1990 blocks — soft throw spills onto plinth.")
film.cue(9.6, 13.8, "दूसरी परत में एम्बर रंग की रोशनी ऊँची व्यावसायिक मीनारों को ऊपर तक रंगती है।", "Rising projection level marks towers above 45 m — 38 blocks counted.")
film.cue(14.2, 18.2, "डेटा रोशनी बंद होकर कमरे की सफ़ेद रोशनी लौटती है — केवल मॉडल बचता है।", "Projector powers down — house lights return to reveal the white object.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "cello", 43 if i % 8 < 4 else 45, dur=0.40, vel=0.34)
    if i % 4 == 1:
        film.note(t0, "vibraphone", [67, 70, 74, 79][i % 4], dur=0.36, vel=0.38, pan=0.18 if i % 8 == 1 else -0.18)

film.hit("relay_click", at=0.25, gain=0.68)
film.hit("tube_strike", at=4.9, f0=120.0, d=0.32, gain=0.55)
film.hit("glass_chord", at=9.85, f0=493.88, gain=0.60)
film.hit("relay_click", at=14.6, gain=0.62)

# City blocks: (cx_n, cy_n, width_px, height_px, elevation_px, pre_1990_or_tall)
_BLOCKS = [
    (0.28, 0.56, 76, 52, 34, False),
    (0.38, 0.48, 84, 58, 52, True),
    (0.49, 0.43, 88, 62, 64, True),
    (0.60, 0.50, 72, 50, 28, False),
    (0.44, 0.62, 92, 60, 96, True),
    (0.56, 0.66, 82, 56, 88, True),
    (0.69, 0.58, 76, 52, 42, False),
    (0.74, 0.66, 70, 48, 110, True),
]


def _draw_left_readout(c, layer_idx: str, figure: str, label: str, col: str) -> None:
    s = c.scale
    c.rect(40 * s, 96 * s, 300 * s, 160 * s, fill=(10, 12, 16, 200), stroke=col, width=1.6 * s)
    c.text(layer_idx, 190 * s, 124 * s, size=14, color="#9EA8B4", role="mono", bold=True, shadow=None, pass_check=True)
    c.text(figure, 190 * s, 178 * s, size=62, color=col, role="mono", bold=True, shadow=None, pass_check=True)
    c.text(label, 190 * s, 228 * s, size=15, color="#F3F3F1", role="mono", bold=True, shadow=None, pass_check=True)


def scene_lights_out(c, lt: float, sd: float) -> None:
    hl = lerp(0.92, 0.14, eo(seg(lt, 0.15, 0.9)))
    draw_projection_model(c, _BLOCKS, "#4FA8E8", proj_u=0.0, house_light=hl, sun_angle=0.55)
    c.text("RIVERFRONT · 1:2000 MASSING", 210 * c.scale, 36 * c.scale, size=15, color="#A8B0BC", role="mono", bold=True, shadow=None, pass_check=True)


def scene_blue_zone(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.2, 1.4))
    draw_projection_model(c, _BLOCKS, "#4FA8E8", proj_u=u, house_light=0.14, sun_angle=0.55)
    _draw_left_readout(c, "LAYER 01 · HERITAGE", f"{int(48 * u)}%", "PRE-1990 FOOTPRINTS", "#4FA8E8")


def scene_amber_towers(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.2, 1.4))
    draw_projection_model(c, _BLOCKS, "#FFA63D", proj_u=u, house_light=0.14, sun_angle=0.55)
    _draw_left_readout(c, "LAYER 02 · ZONING", f"{int(38 * u)} BLKS", "TOWERS > 45 M", "#FFA63D")


def scene_house_lights_up(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.2, 1.6))
    draw_projection_model(c, _BLOCKS, "#FFA63D", proj_u=1.0 - u, house_light=lerp(0.14, 0.95, u), sun_angle=0.45)
    _draw_left_readout(c, "MODEL · DATA OFF", "1:2000", "OPEN GIS FOOTPRINTS", "#F3F3F1")


film.scene("out", 4.5, scene_lights_out)
film.scene("blue", 4.5, scene_blue_zone)
film.scene("amber", 4.5, scene_amber_towers)
film.scene("up", 5.0, scene_house_lights_up)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
