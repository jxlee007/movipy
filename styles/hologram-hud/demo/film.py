"""Sci-Fi Hologram HUD — Orbital Thruster Spec Scan (cyan CAD wireframe cylinders, rotating telemetry pad & reticle)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_holo_wire_cylinder, draw_leader_callout

STYLE = "hologram-hud"

film = Film(
    title_hi="ऑर्बिटल थ्रस्टर स्कैन",
    title_en="THRUSTER · HOLOGRAM HUD",
    style=STYLE,
    dur=18.5,
    still_t=9.6,
)

film.cue(0.4, 4.4, "गहरे नीले स्टेज पर होलोग्राफिक थ्रस्टर की वायरफ्रेम आकृति स्कैन होती है।", "Deep teal holo-stage: laser plane scans in the CAD wireframe thruster.")
film.cue(4.8, 9.2, "शीर्षक लॉक और दो रिंग अलग होकर चुंबकीय नोज़ल दिखाते हैं।", "Camera rotates and separates twin magnetic rings from the core.")
film.cue(9.6, 13.8, "टेलीमेट्री कार्ड दाएँ उभरता है — 48 kN थ्रस्ट और 1400 K ताप।", "Leader reticle locks onto nozzle spec card: 48 kN thrust verified.")
film.cue(14.2, 18.2, "सारे हिस्से वापस जुड़कर ठोस नीली होलोग्राम शीट बनाते हैं।", "All wireframe stages regroup into final calibrated telemetry lockup.")

_arp = [48, 55, 60, 67, 60, 55, 52, 48]
for i in range(44):
    t0 = i * 0.42
    p = _arp[i % len(_arp)]
    film.note(t0, "pulse", p + 12, dur=0.18, vel=0.35, pan=0.2 if i % 2 else -0.2)
    if i % 4 == 0:
        film.note(t0, "sub", p - 12, dur=0.65, vel=0.45)

for th in (4.9, 9.6, 14.3):
    film.hit("hud_lock", at=th, gain=0.55)
film.hit("laser_zap", at=1.2, gain=0.42)


def _draw_holo_stage(c, explode: float, scan_u: float, show_hud: bool, t: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#031018")
    cx, cy = c.w * 0.46, c.h * 0.46
    for rad, a in ((560, 7), (450, 8), (340, 10), (240, 11), (150, 12)):
        c.circle(cx, cy, rad * s, fill=(14, 138, 178, a))
    # Faint dot matrix floor pad
    for dx in range(-4, 5):
        for dy in range(-2, 3):
            c.circle(cx + dx * 65 * s, cy + 165 * s + dy * 18 * s, 2.2 * s, fill=(60, 230, 255, 110))
    # Wireframe CAD thruster core + exploded magnetic rings
    draw_holo_wire_cylinder(c, cx, cy - 110 * s * explode, 108 * s, 72 * s, col="#42E8FF", rings=4)
    draw_holo_wire_cylinder(c, cx, cy, 138 * s, 96 * s, col="#72F2FF", rings=6)
    draw_holo_wire_cylinder(c, cx, cy + 115 * s * explode, 92 * s, 68 * s, col="#42E8FF", rings=4)
    # Horizontal laser scan sweep line
    if scan_u < 0.99:
        sy = c.h * (0.20 + 0.50 * scan_u)
        c.line(cx - 220 * s, sy, cx + 220 * s, sy, color="#9EF8FF", width=3.2 * s)
    if show_hud:
        # Telemetry spec card on right + leader
        rx, ry = c.w * 0.68, c.h * 0.24
        c.rect(rx, ry, c.w * 0.24, 176 * s, fill=(4, 24, 36, 220), stroke="#42E8FF", width=2.2 * s)
        c.text("THRUST · 48.2 kN", rx + c.w * 0.12, ry + 48 * s, size=22, color="#FFFFFF", role="mono", bold=True, shadow=None, pass_check=True)
        c.text("CORE · 1420 K", rx + c.w * 0.12, ry + 96 * s, size=20, color="#42E8FF", role="mono", bold=True, shadow=None, pass_check=True)
        c.text("STATUS · NOMINAL", rx + c.w * 0.12, ry + 140 * s, size=18, color="#52FFA8", role="mono", bold=True, shadow=None, pass_check=True)
        draw_leader_callout(c, cx + 132 * s, cy, c.w * 0.50, ry + 48 * s, c.w * 0.63, "MAG NOZZLE", color="#42E8FF", dot_col="#FFFFFF")


def scene_scan(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_holo_stage(c, explode=0.0, scan_u=lt / sd, show_hud=False, t=lt)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.06, c.h * 0.10, c.w * 0.36, 110 * s, fill=(4, 24, 36, int(235 * ta)), stroke=(66, 232, 255, int(240 * ta)), width=2.2 * s)
    c.text("ऑर्बिटल थ्रस्टर", c.w * 0.24, c.h * 0.142, size=34, color="#E4FAFF", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="hh_hi")
    c.text("THRUSTER · HOLOGRAM HUD", c.w * 0.24, c.h * 0.19, size=18, color="#42E8FF", role="mono", bold=True, alpha=ta, shadow=None, track_id="hh_en")


def scene_explode(c, lt: float, sd: float) -> None:
    _draw_holo_stage(c, explode=eo(seg(lt, 0.1, 1.4)), scan_u=1.0, show_hud=False, t=lt + 4.5)


def scene_telemetry(c, lt: float, sd: float) -> None:
    _draw_holo_stage(c, explode=1.0, scan_u=1.0, show_hud=True, t=lt + 9.0)


def scene_regroup(c, lt: float, sd: float) -> None:
    u = 1.0 - eo(seg(lt, 0.2, 1.8))
    _draw_holo_stage(c, explode=u, scan_u=1.0, show_hud=True, t=lt + 13.5)


film.scene("scan", 4.5, scene_scan)
film.scene("explode", 4.5, scene_explode)
film.scene("telemetry", 4.5, scene_telemetry)
film.scene("regroup", 5.0, scene_regroup)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
