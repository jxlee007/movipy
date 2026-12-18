"""LiDAR Survey — Vijayanagar Stone Aqueduct (airborne return cloud, canopy peel, #D4FFF0 condensing front into #BDB5A6 mesh, #FFB347 crest gauge)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_lidar_cloud
from movipy.math import lerp

STYLE = "lidar-survey"

film = Film(
    title_hi="लाइडार सर्वेक्षण",
    title_en="AQUEDUCT · LIDAR SURVEY",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "काले आकाश में लाखों लेज़र बिंदु प्राचीन पत्थर के ढांचे का आकार बनाते हैं।", "Airborne laser returns hang over black ground before classification.")
film.cue(4.8, 9.2, "ऊपरी हरियाली की परत छँटने पर नीचे दबी पत्थर की नहर साफ़ उभरती है।", "Canopy returns peel away — stone channel crowns emerge beneath.")
film.cue(9.6, 13.8, "पुदीनी-सफ़ेद स्कैन शीट के पीछे बिंदु ठोस 3D सतह में बदल जाते हैं।", "Scan front condenses loose points into lit warm-stone relief mesh.")
film.cue(14.2, 18.2, "एम्बर समोच्च रेखा नहर के शिखर की सटीक ऊँचाई +14.2 मीटर नापती है।", "Amber contour trace locks crest elevation at +14.2 m above datum.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "pulse", 48 if i % 8 < 4 else 51, dur=0.35, vel=0.34)
    if i % 2 == 1:
        film.note(t0, "fm_ping", [74, 77, 81, 84][i % 4], dur=0.20, vel=0.32, pan=0.22 if i % 4 == 1 else -0.22)

film.hit("geiger_tick", at=0.45, pitch=1.1, gain=0.45)
film.hit("sonar_sweep", at=5.2, f0=720.0, gain=0.55)
film.hit("radar_ping", at=9.7, f0=1040.0, gain=0.65)
film.hit("hud_lock", at=15.0, f0=880.0, gain=0.52)


def _draw_lidar_hud(c, layer_name: str, pts_count: str) -> None:
    s = c.scale
    c.rect(28 * s, 24 * s, 560 * s, 50 * s, fill=(5, 8, 10, 215), stroke="#334844", width=1.2 * s)
    c.text(f"LAS · {layer_name} · {pts_count}", 308 * s, 49 * s, size=14, color="#D4FFF0", role="mono", bold=True, shadow=None, pass_check=True)


def scene_raw_cloud(c, lt: float, sd: float) -> None:
    draw_lidar_cloud(c, scan_x=-50.0, yaw=0.2 + lt * 0.08, pitch=0.52, pulse_r=0.0, contour_u=0.0)
    _draw_lidar_hud(c, "UNCLASSIFIED", "4.8M PTS")


def scene_canopy_peel(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.2, 2.2))
    draw_lidar_cloud(c, scan_x=lerp(0.0, c.w * 0.28, u), yaw=0.52 + lt * 0.05, pitch=0.44, pulse_r=80.0 * u, contour_u=0.0)
    _draw_lidar_hud(c, "GROUND ISOLATED", "2.1M PTS")


def scene_condense_mesh(c, lt: float, sd: float) -> None:
    s = c.scale
    scan_x = lerp(c.w * 0.18, c.w * 0.78, eo(seg(lt, 0.1, 2.2)))
    draw_lidar_cloud(c, scan_x=scan_x, yaw=0.68, pitch=0.40, pulse_r=118.0, contour_u=0.8)
    c.rect(c.w * 0.72, c.h * 0.30, 270 * s, 104 * s, fill=(5, 8, 10, 215), stroke="#FFB347", width=1.8 * s)
    c.text("+14.2 m", c.w * 0.72 + 135 * s, c.h * 0.30 + 42 * s, size=48, color="#FFB347", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("CROWN CREST", c.w * 0.72 + 135 * s, c.h * 0.30 + 84 * s, size=14, color="#BDB5A6", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_lidar_hud(c, "TIN MESH + CONTOUR", "0.5M GRID")


def scene_section_hold(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_lidar_cloud(c, scan_x=c.w * 0.94, yaw=0.72 + lt * 0.04, pitch=0.38, pulse_r=148.0, contour_u=1.0)
    c.rect(c.w * 0.72, c.h * 0.30, 270 * s, 104 * s, fill=(5, 8, 10, 220), stroke="#83C495", width=1.8 * s)
    c.text("+14.2 m", c.w * 0.72 + 135 * s, c.h * 0.30 + 42 * s, size=48, color="#83C495", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("DATUM VERIFIED", c.w * 0.72 + 135 * s, c.h * 0.30 + 84 * s, size=14, color="#D4FFF0", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_lidar_hud(c, "SURVEY COMPLETE", "±2 CM ERR")


film.scene("cloud", 4.5, scene_raw_cloud)
film.scene("peel", 4.5, scene_canopy_peel)
film.scene("condense", 4.5, scene_condense_mesh)
film.scene("hold", 5.0, scene_section_hold)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
