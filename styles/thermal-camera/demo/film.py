"""Thermal Camera — Substation Busbar Thermal Bridge (LWIR iron palette coarse sensor grid, spot reticle, green #2BD14A isotherm alarm, same-scale repair comparison)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_thermal_sensor_field
from movipy.math import lerp

STYLE = "thermal-camera"

film = Film(
    title_hi="थर्मल हॉटस्पॉट जाँच",
    title_en="BUSBAR · 68.4°C ISOTHERM",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "रात की सामान्य तस्वीर के ऊपर से गुजरती थर्मल रेखा छिपी गर्मी उजागर करती है।", "Visible scan sweeps left to right — sensor reveals heat hidden in dark.")
film.cue(4.8, 9.2, "स्पॉट मीटर सीधे ढीले तांबे के जोड़ पर 68.4 डिग्री का ताप पकड़ता है।", "Spot crosshair locks on loose lug — 68.4 deg C on calibrated 12-70 scale.")
film.cue(9.6, 13.8, "आइसोथर्म अलार्म 60 डिग्री से ऊपर हर गर्म बिंदु को हरे रंग में चेतावनी देता है।", "Isotherm alarm fills every pixel above 60 deg C in bright signal green.")
film.cue(14.2, 18.2, "कसाव के बाद उसी स्केल पर दोनों तस्वीरें — जोड़ का ताप 34 डिग्री पर आ गया।", "Same scale, before vs after tightening — junction drops back to 34.1 deg C.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "vibraphone", [57, 60, 64, 69][i % 4], dur=0.35, vel=0.34, pan=-0.14 if i % 2 == 0 else 0.14)
    if i % 4 == 2:
        film.note(t0, "glockenspiel", 81, dur=0.22, vel=0.30)

film.hit("sonar_sweep", at=0.45, f0=620.0, gain=0.52)
film.hit("hud_lock", at=5.0, f0=960.0, gain=0.62)
film.hit("countdown_pip", at=9.75, f0=1720.0, gain=0.65)
film.hit("turret_click", at=14.6, gain=0.60)

_SPOTS_HOT = [(0.34, 0.44, 0.14, 0.42), (0.52, 0.42, 0.12, 0.78), (0.68, 0.46, 0.14, 0.36)]
_SPOTS_COOL = [(0.34, 0.44, 0.14, 0.35), (0.52, 0.42, 0.12, 0.34), (0.68, 0.46, 0.14, 0.32)]


def _draw_spot_reticle(c, nx: float, ny: float, val_txt: str, col: str = "#FFFADB") -> None:
    s = c.scale
    px, py = c.w * nx, c.h * ny
    c.circle(px, py, 20 * s, stroke=col, width=2.2 * s)
    c.line(px - 28 * s, py, px - 10 * s, py, color=col, width=2.0 * s)
    c.line(px + 10 * s, py, px + 28 * s, py, color=col, width=2.0 * s)
    c.rect(px + 26 * s, py - 24 * s, 148 * s, 44 * s, fill=(10, 8, 16, 210), stroke=col, width=1.4 * s)
    c.text(val_txt, px + 100 * s, py - 2 * s, size=20, color=col, role="mono", bold=True, shadow=None, pass_check=True)


def scene_scan_line(c, lt: float, sd: float) -> None:
    sx = lerp(c.w * 0.85, c.w * 0.15, eo(seg(lt, 0.2, 2.2)))
    draw_thermal_sensor_field(c, sx, _SPOTS_HOT, isotherm_thr=1.2, span_lo=12, span_hi=70, frame_idx=int(lt * 15))
    c.text("LWIR 320X240 · CAM 02", 180 * c.scale, 36 * c.scale, size=14, color="#FFFADB", role="mono", bold=True, shadow=None, pass_check=True)


def scene_spot_lock(c, lt: float, sd: float) -> None:
    draw_thermal_sensor_field(c, 0.0, _SPOTS_HOT, isotherm_thr=1.2, span_lo=12, span_hi=70, frame_idx=int(lt * 15))
    val = lerp(24.0, 68.4, eo(seg(lt, 0.2, 1.1)))
    _draw_spot_reticle(c, 0.52, 0.42, f"{val:.1f} C")


def scene_isotherm_alarm(c, lt: float, sd: float) -> None:
    draw_thermal_sensor_field(c, 0.0, _SPOTS_HOT, isotherm_thr=0.72, span_lo=12, span_hi=70, frame_idx=int(lt * 15))
    _draw_spot_reticle(c, 0.52, 0.42, "68.4 C", "#2BD14A")
    s = c.scale
    c.rect(42 * s, 30 * s, 330 * s, 44 * s, fill=(10, 14, 10, 220), stroke="#2BD14A", width=1.8 * s)
    c.text("ISOTHERM ALARM > 60.0 C", 207 * s, 52 * s, size=15, color="#2BD14A", role="mono", bold=True, shadow=None, pass_check=True)


def scene_same_scale_twin(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_thermal_sensor_field(c, 0.0, _SPOTS_COOL, isotherm_thr=0.72, span_lo=12, span_hi=70, frame_idx=int(lt * 15))
    _draw_spot_reticle(c, 0.52, 0.42, "34.1 C", "#7DFFA0")
    c.rect(42 * s, 30 * s, 340 * s, 44 * s, fill=(10, 22, 14, 220), stroke="#7DFFA0", width=1.8 * s)
    c.text("REPAIRED · -34.3 C DELTA", 212 * s, 52 * s, size=15, color="#7DFFA0", role="mono", bold=True, shadow=None, pass_check=True)


film.scene("scan", 4.5, scene_scan_line)
film.scene("spot", 4.5, scene_spot_lock)
film.scene("alarm", 4.5, scene_isotherm_alarm)
film.scene("twin", 5.0, scene_same_scale_twin)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
