"""Liminal Found Footage — Floor B3 Night Audit (4:3 pillarboxed 1990s VHS camcorder, fluorescent hum, rules & EXIT)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.film_light import draw_vhs_corridor_pov

STYLE = "backrooms"

film = Film(
    title_hi="तहख़ाना B3 · रात्रि जाँच",
    title_en="FLOOR B3 · TAPE 1994",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "[फ्लोरोसेंट ट्यूब की गुंजन] पीले वॉलपेपर वाला खाली गलियारा — नियम 4 बोर्ड पर टँगा है।", "[FLUORESCENT HUM] Empty mustard corridor — Rule 04 pinned beside door.")
film.cue(4.8, 9.2, "[बत्तियाँ टिमटिमाती हैं] ऑटोफोकस दूर अंधेरे हिस्से पर अटकता है...", "[LIGHTS FLICKER] Camcorder focus hunts toward dead hallway lamps...")
film.cue(9.6, 13.8, "[टेप ट्रैकिंग शोर] समय कोड उछल गया — 11:42 से सीधे 03:19 हो गए!", "[TAPE TEAR] Same framing, but OSD clock jumped four hours ahead.")
film.cue(14.2, 18.2, "[सन्नाटा] केवल लाल EXIT चिह्न चमक रहा है — रिकॉर्डिंग बंद होती है।", "[SILENCE] Red EXIT lamp blooms alone in the fog before REC stops.")

# NO score (STYLE.md §7) — only in-world 120 Hz fluorescent drone & low tinny elevator chime + foley
for i in range(18):
    t0 = i * 1.0
    if 14.0 <= t0 <= 15.8:
        continue  # Complete silence for EXIT beat
    film.note(t0, "sub", 41, dur=0.95, vel=0.38)
    if i in (1, 5, 11):
        film.note(t0, "bell", 76, dur=0.45, vel=0.22, pan=0.25)  # Distant ceiling PA chime

for t_step in (0.9, 1.8, 2.7, 3.6, 5.2, 6.1, 7.0, 7.9):
    film.hit("woodblock", at=t_step, pitch=0.45, gain=0.22)
film.hit("tape_tear", at=9.4, gain=0.72)
film.hit("relay_click", at=14.1, gain=0.58)
film.hit("tape_tear", at=17.9, gain=0.55)


def scene_notice(c, lt: float, sd: float) -> None:
    s = c.scale
    gx, _, gw, _ = draw_vhs_corridor_pov(c, lt, walk_u=lt * 0.25, zoom=1.0, osd_time="PM 11:42", osd_date="OCT.14.1994")
    # Yellowed management paper notice taped on right wall
    nx, ny = gx + gw * 0.56, c.h * 0.26
    c.rect(nx, ny, gw * 0.28, 172 * s, fill="#EAE2BA", stroke="#3A3122", width=2 * s)
    c.text("RULE 04 · AUDIT", nx + gw * 0.14, ny + 30 * s, size=16, color="#262018", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("CORRIDOR C CLOSED", nx + gw * 0.14, ny + 76 * s, size=15, color="#B22218", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("MGMT FORM B3", nx + gw * 0.14, ny + 122 * s, size=14, color="#4A4234", role="mono", shadow=None)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("तहख़ाना B3 · जाँच", gx + gw * 0.30, c.h * 0.18, size=32, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, track_id="br_hi")
        c.text("FLOOR B3 · REC 1994", gx + gw * 0.30, c.h * 0.24, size=18, color="#FFD66B", role="mono", bold=True, alpha=ta, track_id="br_en")


def scene_flicker(c, lt: float, sd: float) -> None:
    flick = 0.22 if (1.1 < lt < 1.3 or 2.3 < lt < 2.45) else 0.94
    zoom = 1.0 + 0.72 * eo(seg(lt, 1.5, 3.8))
    draw_vhs_corridor_pov(c, lt + 4.5, walk_u=lt * 0.55, zoom=zoom, flicker_dim=flick, figure_u=eo(seg(lt, 2.2, 3.2)), osd_time="PM 11:44", osd_date="OCT.14.1994")


def scene_tear(c, lt: float, sd: float) -> None:
    tear = 1.0 - seg(lt, 0.6, 1.4)
    draw_vhs_corridor_pov(c, lt + 9.0, walk_u=1.2, zoom=1.35, tear_u=max(0.18, tear), flicker_dim=0.82, exit_sign=True, osd_time="AM 03:19", osd_date="OCT.15.1994")


def scene_exit(c, lt: float, sd: float) -> None:
    if lt > 4.2:
        c.rect(0, 0, c.w, c.h, fill="#050505")
        c.text("NO SIGNAL · TAPE END", c.w * 0.5, c.h * 0.45, size=24, color="#A8A8A8", role="mono", bold=True, pass_check=True)
        return
    draw_vhs_corridor_pov(c, lt + 13.5, walk_u=1.2 + lt * 0.15, zoom=1.55 + 0.2 * math.sin(lt), flicker_dim=0.45, exit_sign=True, osd_time="AM 03:20", osd_date="OCT.15.1994")


film.scene("notice", 4.5, scene_notice)
film.scene("flicker", 4.5, scene_flicker)
film.scene("tear", 4.5, scene_tear)
film.scene("exit", 5.0, scene_exit)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
