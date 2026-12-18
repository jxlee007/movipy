"""Radar Sweep Documentary — Koyna Dam Spillway Acoustic Return (black unseen world -> sweeping front -> #B3DBFF terrain echoes -> #F2C48D target)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_radar_terrain
from movipy.math import lerp

STYLE = "dark-documentary"

film = Film(
    title_hi="कोयना रडार गूँज",
    title_en="KOYNA · ECHO SURVEY",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "रडार की सफ़ेद किरण गुज़रने से पहले पूरा इलाका घने अंधेरे में छिपा रहता है।", "World exists only behind the sweep — cold echoes trace valley terrain.")
film.cue(4.8, 9.2, "नीली-सफ़ेद तरंगें और रेंज रिंग एक साथ 92.4 प्रतिशत जलस्तर दर्ज करती हैं।", "Blue-white contour echoes hold range rings around the crest sensor.")
film.cue(9.6, 13.8, "एक अकेला सुनहरा बिंदु स्पिलवे के मुख्य गेज की सटीक स्थिति दिखाता है।", "Single warm return marks spillway gate #4 telemetry beacon.")
film.cue(14.2, 18.2, "अंतिम पिंग पूरे घाटी नक्शे पर शांत गूँज छोड़कर काले पर्दे में लौटती है।", "Final radial ping clears the valley ridge and settles into dark quiet.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "cello", 45 if i % 8 < 4 else 48, dur=0.38, vel=0.34)
    if i % 4 == 1:
        film.note(t0, "vibraphone", [72, 76, 79, 84][i % 4], dur=0.36, vel=0.38, pan=-0.2 if i % 8 == 1 else 0.2)

film.hit("sonar_sweep", at=0.45, f0=680.0, gain=0.60)
film.hit("radar_ping", at=5.1, f0=1120.0, gain=0.65)
film.hit("glass_chord", at=9.8, f0=440.0, gain=0.60)
film.hit("radar_ping", at=15.0, f0=980.0, gain=0.62)


def _draw_scan_caption(c, label: str, val: str, u: float) -> None:
    s = c.scale
    rx = c.w * 0.68
    ry = c.h * 0.22
    w_clip = 290 * s * eo(seg(u, 0.0, 1.0))
    if w_clip > 8 * s:
        c.rect(rx, ry, w_clip, 108 * s, fill=(10, 14, 18, 210), stroke="#4B667D", width=1.4 * s)
        c.line(rx + w_clip, ry, rx + w_clip, ry + 108 * s, color="#FFFFFF", width=2.0 * s)
        if w_clip > 160 * s:
            c.text(val, rx + 145 * s, ry + 42 * s, size=48, color="#F2C48D", role="mono", bold=True, shadow=None, pass_check=True)
            c.text(label, rx + 145 * s, ry + 84 * s, size=14, color="#B3DBFF", role="mono", bold=True, shadow=None, pass_check=True)


def scene_first_sweep(c, lt: float, sd: float) -> None:
    sx = lerp(0.0, c.w * 0.72, eo(seg(lt, 0.1, 2.2)))
    draw_radar_terrain(c, scan_x=sx, echo_decay=0.9)
    _draw_scan_caption(c, "GATE ELEV · KOYNA", "658.4 M", seg(lt, 0.9, 1.7))


def scene_echo_rings(c, lt: float, sd: float) -> None:
    draw_radar_terrain(c, scan_x=c.w * 0.88, echo_decay=0.75, target_pt=(c.w * 0.44, c.h * 0.48), ping_r=eo(seg(lt, 0.4, 2.0)) * 220.0)
    _draw_scan_caption(c, "RESERVOIR LEVEL", "92.4%", 1.0)


def scene_warm_beacon(c, lt: float, sd: float) -> None:
    s = c.scale
    sx = lerp(c.w * 0.18, c.w * 0.92, eo(seg(lt, 0.1, 1.8)))
    draw_radar_terrain(c, scan_x=sx, echo_decay=0.95, target_pt=(c.w * 0.44, c.h * 0.48), ping_r=180.0)
    c.line(c.w * 0.44, c.h * 0.48, c.w * 0.68, c.h * 0.30, color="#B3DBFF", width=1.6 * s)
    _draw_scan_caption(c, "BEACON #04 · LIVE", "92.4%", 1.0)


def scene_crt_decay(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.3, 2.5))
    draw_radar_terrain(c, scan_x=c.w * 0.95, echo_decay=lerp(1.0, 0.25, u), target_pt=(c.w * 0.44, c.h * 0.48), ping_r=u * 320.0)
    _draw_scan_caption(c, "ECHO LOGGED", "658.4 M", 1.0)


film.scene("sweep", 4.5, scene_first_sweep)
film.scene("rings", 4.5, scene_echo_rings)
film.scene("beacon", 4.5, scene_warm_beacon)
film.scene("decay", 5.0, scene_crt_decay)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
