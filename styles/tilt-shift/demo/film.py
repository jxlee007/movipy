"""Tilt-Shift Miniature — Dawn Ferry Pier (45° high oblique, 8Hz time-lapse stutter -> x1 REAL TIME drop, thin blur band)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.three_d_mini import apply_tiltshift_band, draw_speed_badge

STYLE = "tilt-shift"

film = Film(
    title_hi="भोर का नौका घाट",
    title_en="DAWN FERRY PIER · TILT-SHIFT",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "ऊँचाई से टिल्ट-शिफ्ट लेंस चमकता है — भोर के घाट पर एक अकेली फेरी लौटती है।", "High 50° oblique lens over a toy-painted pier: one dawn ferry glides into berth.")
film.cue(4.8, 9.2, "×24 टाइम-लैप्स: 8 Hz झटकों में गाड़ियाँ और क्रेने खिलौनों सी चलती हैं।", "x24 time-lapse at 8 Hz stutter: candy-coloured trucks and crowds march in rhythm.")
film.cue(9.6, 13.8, "अचानक समय ×1 रियल-टाइम पर थमता है — एक लाल स्कूटर नन्ही बिल्ली के लिए रुकता है।", "Hard speed drop to x1 REAL TIME: one saffron scooter brakes for a tiny pier cat.")
film.cue(14.2, 18.2, "लघु मॉडल फिर गति पकड़ता है — और कैमरा ऊपर उठकर पूरे बंदरगाह का नक्शा बनाता है।", "Release back to fast-forward as the lens climbs high above the harbour pattern.")

# Reich-inspired minimalist phased marimba + woodblock score, tape-stop silence during real-time drop (9.6..13.8)
_marimba_a = [64, 67, 71, 74, 71, 67]
for i in range(44):
    t0 = i * 0.42
    if 9.5 <= t0 <= 13.6:
        continue  # Real-time silence & subtle coastal birds/bell only!
    film.note(t0, "marimba", _marimba_a[i % len(_marimba_a)], dur=0.18, vel=0.44, pan=-0.18)
    if i >= 10:
        film.note(t0 + 0.14, "marimba", _marimba_a[(i + 2) % len(_marimba_a)] + 12, dur=0.16, vel=0.38, pan=0.18)
    if 4.8 <= t0 <= 9.2:
        film.note(t0, "woodblock", 68, dur=0.06, vel=0.28)

film.hit("bell_chime", at=9.6, f0=660.0, gain=0.46)
film.hit("click", at=10.2, gain=0.34)
film.hit("whoosh", at=14.1, gain=0.42)


def _draw_harbour_model(c, t_world: float, cam_zoom: float = 1.0, boat_x: float = 0.55, cat_moment: bool = False) -> None:
    s = c.scale * cam_zoom
    # Turquoise sunny painted model sea + striped pier apron
    c.rect(0, 0, c.w, c.h, fill="#22A2B8")
    for w_i in range(6):
        wy = c.h * (0.08 + w_i * 0.06)
        c.line(0, wy, c.w, wy, color="#48BED2", width=2.4 * s)
    # Quayside concrete deck + yellow-painted markings
    quay_y = c.h * 0.36
    c.rect(0, quay_y, c.w, c.h - quay_y, fill="#E8DCC6", stroke="#7A6D5A", width=3 * s)
    c.rect(0, quay_y, c.w, 16 * s, fill="#F5B82E")
    # Dark asphalt road strip with crisp crisp white dashes
    ry = c.h * 0.50
    c.rect(0, ry, c.w, 94 * s, fill="#45484F")
    for d in range(12):
        c.rect((d * 175) * c.scale, ry + 44 * s, 72 * c.scale, 6 * s, fill="#F8F9FA")
    # Saturated toy buildings along bottom waterfront row (terracotta, cobalt, mint)
    bcols = ("#F2E7D5", "#E87A54", "#6FC2A6", "#F3C158", "#5089C6", "#F2E7D5")
    for b_i in range(6):
        bx = c.w * (0.04 + b_i * 0.165)
        bh = (90 + (b_i % 3) * 28) * s
        c.rect(bx, c.h * 0.72 - bh * 0.3, 180 * c.scale, bh, fill=bcols[b_i], stroke="#3B3A38", width=2 * s)
        # Blue clean cast shadow polygon
        c.polygon([(bx + 180 * c.scale, c.h * 0.72 - bh * 0.3), (bx + 215 * c.scale, c.h * 0.72 - bh * 0.3 + 22 * s), (bx + 215 * c.scale, c.h * 0.72 + bh * 0.7 + 22 * s), (bx + 180 * c.scale, c.h * 0.72 + bh * 0.7)], fill="#5B7898")
    # Ferry docked / approaching top turquoise channel
    fx = c.w * boat_x
    c.polygon([(fx - 95 * s, quay_y - 26 * s), (fx + 95 * s, quay_y - 26 * s), (fx + 115 * s, quay_y - 54 * s), (fx - 85 * s, quay_y - 54 * s)], fill="#FFFDF8", stroke="#2C3E50", width=2 * s)
    c.rect(fx - 52 * s, quay_y - 72 * s, 104 * s, 20 * s, fill="#E04E39", stroke="#2C3E50", width=1.6 * s)
    # Time-lapse toy cars + commuters moving on the asphalt strip
    for k in range(5):
        cx = ((k * 0.22 + t_world * 0.11) % 1.15 - 0.08) * c.w
        ccol = ("#E63946", "#FFD166", "#2A9D8F", "#FFFFFF", "#457B9D")[k]
        c.rect(cx - 22 * s, ry + 14 * s, 44 * s, 22 * s, fill=ccol, stroke="#24272D", width=1.6 * s, radius=5 * s)
    if cat_moment:
        # Saffron mail scooter stopped in sharp center band for ginger cat!
        sx = c.w * 0.46
        c.rect(sx - 24 * s, ry + 54 * s, 48 * s, 24 * s, fill="#FF8C24", stroke="#24272D", width=2 * s, radius=8 * s)
        # Tiny ginger cat crossing in front
        c.ellipse(sx + 54 * s, ry + 66 * s, 12 * s, 8 * s, fill="#F4A261", stroke="#24272D", width=1.6 * s)


def scene_dawn(c, lt: float, sd: float) -> None:
    t8 = math.floor(lt * 8.0) / 8.0
    _draw_harbour_model(c, t8, cam_zoom=1.0, boat_x=0.18 + 0.36 * (lt / sd))
    apply_tiltshift_band(c, focus_y_norm=0.44, band_half=0.14)
    draw_speed_badge(c, "06:18", "x24 TIME-LAPSE", realtime=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("भोर का नौका घाट", c.w * 0.50, c.h * 0.16, size=44, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, track_id="ts_hi")
        c.text("DAWN FERRY PIER · MINIATURE", c.w * 0.50, c.h * 0.23, size=20, color="#FDE68A", role="en_sans", bold=True, alpha=ta, track_id="ts_en")


def scene_bustle(c, lt: float, sd: float) -> None:
    t8 = math.floor(lt * 8.0) / 8.0
    _draw_harbour_model(c, t8 + 6.0, cam_zoom=1.08, boat_x=0.56)
    apply_tiltshift_band(c, focus_y_norm=0.52, band_half=0.13)
    draw_speed_badge(c, "07:42", "x24 TIME-LAPSE", realtime=False)


def scene_realtime_drop(c, lt: float, sd: float) -> None:
    # Smooth 1:1 REAL TIME drop! Narrowest razor focus band on saffron scooter & cat
    _draw_harbour_model(c, 9.8 + lt * 0.08, cam_zoom=1.22, boat_x=0.56, cat_moment=True)
    apply_tiltshift_band(c, focus_y_norm=0.55, band_half=0.10)
    draw_speed_badge(c, "07:43", "x1 REAL TIME", realtime=True)


def scene_rise(c, lt: float, sd: float) -> None:
    t8 = math.floor(lt * 8.0) / 8.0
    z = 1.0 - 0.34 * eo(seg(lt, 0.2, 3.8))
    _draw_harbour_model(c, t8 + 14.0, cam_zoom=z, boat_x=0.56 + 0.25 * (lt / sd))
    apply_tiltshift_band(c, focus_y_norm=0.48, band_half=0.16)
    draw_speed_badge(c, "08:15", "x40 TIME-LAPSE", realtime=False)


film.scene("dawn", 4.5, scene_dawn)
film.scene("bustle", 4.5, scene_bustle)
film.scene("drop", 4.5, scene_realtime_drop)
film.scene("rise", 5.0, scene_rise)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
