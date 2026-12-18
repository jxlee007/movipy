"""80s Cel Anime — Night Courier: Last Train (airbrushed city glow, hard two-tone cels, CRT scanlines, radial jump)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.cartoons_games import draw_cel_shape_poly, draw_crt_vhs, draw_speedlines_radial

STYLE = "cel-anime-80s"

film = Film(
    title_hi="रात की आखिरी ट्रेन",
    title_en="NIGHT COURIER · 1987",
    style=STYLE,
    dur=18.5,
    still_t=11.4,
)

film.cue(0.4, 4.4, "बारिश के बाद नियोन शहर चमक रहा है, आधी रात से पहले पहुँचना है।", "After the rain, the neon skyline glows — arrive before midnight.")
film.cue(4.8, 9.2, "सफ़ेद बाइक तेज़ होती है, गीली सड़क पर रोशनी फिसलती है।", "The courier bike accelerates across wet neon asphalt.")
film.cue(9.6, 13.8, "टूटे पुल पर तेज़ छलांग — रफ़्तार की किरणें फूटती हैं!", "Full boost over the raised drawbridge — radial speedlines ignite!")
film.cue(14.2, 18.2, "स्टेशन पर समय रहते पहुँचे, उषा की पहली किरण उतरी।", "Safe at the orbital platform as soft dawn spills over the harbor.")

# 1980s Japanese city-pop / synth-brass OVA pulse
_melody = [64, 67, 71, 74, 71, 69, 67, 64, 62, 66, 69, 71, 69, 67, 64, 64]
for i in range(44):
    t0 = i * 0.40
    if 13.5 <= t0 <= 14.3:
        continue
    p = _melody[i % len(_melody)]
    film.note(t0, "pulse", p - 24, dur=0.35, vel=0.50)
    if i % 2 == 0:
        film.note(t0, "keys", p, dur=0.36, vel=0.45, pan=-0.2)
    if i % 4 == 0:
        film.note(t0, "pad", p - 12, dur=1.2, vel=0.32, pan=0.25)

film.hit("whoosh", at=4.7, gain=0.55)
film.hit("laser_zap", at=9.7, gain=0.45)
film.hit("brass_stab", at=11.0, gain=0.58)
film.hit("bell_chime", at=14.6, gain=0.50)


def _draw_neon_city_bg(c, shift_x: float, dawn: float = 0.0) -> float:
    s = c.scale
    # Airbrushed sky gradient bands
    for band in range(10):
        u = band / 10.0
        r = int(22 + 34 * u + dawn * 110 * u)
        g = int(18 + 38 * u + dawn * 65 * u)
        b = int(58 + 70 * u - dawn * 25 * u)
        y0 = c.h * 0.65 * u
        c.rect(0, y0, c.w, c.h * 0.075, fill=(r, g, b))
    # Distant airbrushed bay & skyline silhouettes with glowing pixel windows
    hy = c.h * 0.64
    for i in range(14):
        bx = ((i * 185 * s - shift_x * 0.45) % (c.w + 260 * s)) - 130 * s
        bh = (140 + (i * 57) % 190) * s
        bw = (92 + (i * 23) % 55) * s
        c.rect(bx, hy - bh, bw, bh, fill="#1E1C3C")
        # Glowing lit windows
        for wy in range(3):
            for wx in range(2):
                if (i + wx + wy) % 2 == 0:
                    wcol = "#FF4B8B" if (i + wy) % 3 == 0 else "#4CE6FF"
                    c.rect(bx + (14 + wx * 28) * s, hy - bh + (22 + wy * 34) * s, 14 * s, 18 * s, fill=wcol)
                    # Wet asphalt vertical reflection
                    c.rect(bx + (14 + wx * 28) * s, hy + (14 + wy * 26) * s, 14 * s, 44 * s, fill=parse_color(wcol, 0.22))
    # Wet neon street
    c.rect(0, hy, c.w, c.h - hy, fill="#111026")
    c.line(0, hy, c.w, hy, color="#4CE6FF", width=2.5 * s)
    return hy


def _draw_ova_bike(c, cx: float, cy: float, sc: float, tilt_deg: float = 0.0) -> None:
    s = c.scale * sc
    ink = "#29183B"  # Colored dark indigo outline, never pure black
    dy = math.sin(math.radians(tilt_deg)) * 42 * s
    # Wheels with hard cel highlight
    c.circle(cx - 58 * s, cy + 28 * s + dy * 0.5, 28 * s, fill="#1B1930", stroke=ink, width=4.0 * s)
    c.circle(cx + 64 * s, cy + 22 * s - dy * 0.5, 28 * s, fill="#1B1930", stroke=ink, width=4.0 * s)
    c.arc(cx + 64 * s, cy + 22 * s - dy * 0.5, 19 * s, 210, 320, color="#6EE8FF", width=3.2 * s)
    # Streamlined cel bike fairing (two-tone white + crimson accent)
    fairing = [(cx - 72 * s, cy + 12 * s), (cx - 18 * s, cy - 22 * s), (cx + 78 * s, cy - 8 * s - dy * 0.6), (cx + 88 * s, cy + 18 * s - dy * 0.6), (cx - 40 * s, cy + 24 * s)]
    draw_cel_shape_poly(c, fairing, fill="#E9EEF6", shade="#99ACC9", outline=ink, width=3.6 * s, light_dx=5 * s, light_dy=4 * s)
    # Rider cel jacket + scarf streaming back
    c.polygon([(cx - 42 * s, cy - 28 * s), (cx - 110 * s, cy - 46 * s), (cx - 98 * s, cy - 26 * s), (cx - 34 * s, cy - 16 * s)], fill="#FF3D68", stroke=ink, width=3.0 * s)
    torso = [(cx - 24 * s, cy - 42 * s), (cx + 12 * s, cy - 48 * s), (cx + 28 * s, cy - 10 * s), (cx - 18 * s, cy - 4 * s)]
    draw_cel_shape_poly(c, torso, fill="#D8315B", shade="#781A3D", outline=ink, width=3.5 * s)
    c.ellipse(cx + 8 * s, cy - 64 * s, 21 * s, 22 * s, fill="#F3E5D8", stroke=ink, width=3.5 * s)
    c.polygon([(cx - 12 * s, cy - 82 * s), (cx + 26 * s, cy - 78 * s), (cx + 22 * s, cy - 58 * s), (cx - 16 * s, cy - 60 * s)], fill="#2A214A", stroke=ink, width=3.2 * s)
    # Glowing headlight cone
    c.polygon([(cx + 84 * s, cy - 4 * s - dy * 0.6), (cx + 260 * s, cy - 54 * s - dy), (cx + 260 * s, cy + 44 * s - dy)], fill=(255, 244, 175, 55))


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    hy = _draw_neon_city_bg(c, lt * 120 * s)
    _draw_ova_bike(c, c.w * 0.34, hy - 54 * s, 1.0)
    # Opening title telop inside top half
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.18, c.h * 0.14, c.w * 0.64, 134 * s, fill=(20, 18, 44, int(218 * ta)), stroke=(70, 226, 255, int(245 * ta)), width=3 * s, radius=6 * s)
    c.text("रात की आखिरी ट्रेन", c.w * 0.5, c.h * 0.19, size=50, color="#FFE86E", role="hi_sans", bold=True, alpha=ta, track_id="cel_t_hi")
    c.text("NIGHT COURIER · OVA 1987", c.w * 0.5, c.h * 0.25, size=24, color="#5CE8FF", role="en_sans", bold=True, alpha=ta, track_id="cel_t_en")
    draw_crt_vhs(c, lt)


def scene_race(c, lt: float, sd: float) -> None:
    s = c.scale
    step_t = int(lt * 12) / 12.0  # stepped 12fps animation feel
    hy = _draw_neon_city_bg(c, step_t * 540 * s)
    bx = c.w * (0.30 + 0.34 * (step_t / sd))
    _draw_ova_bike(c, bx, hy - 54 * s, 1.15)
    # Horizontal motion streaks
    for k in range(6):
        ly = c.h * (0.28 + k * 0.08)
        c.line(bx - 160 * s - k * 35 * s, ly, bx - 420 * s - k * 45 * s, ly, color=(92, 232, 255, 160), width=2.4 * s)
    draw_crt_vhs(c, lt)


def scene_jump(c, lt: float, sd: float) -> None:
    s = c.scale
    step_t = int(lt * 12) / 12.0
    hy = _draw_neon_city_bg(c, step_t * 700 * s)
    draw_speedlines_radial(c, c.w * 0.52, c.h * 0.44, 150 * s, c.w * 0.78, count=48, t=step_t, color="#72EEFF", alpha=0.55)
    u = step_t / sd
    arc_y = math.sin(u * math.pi) * 185 * s
    _draw_ova_bike(c, c.w * (0.38 + 0.22 * u), hy - 86 * s - arc_y, 1.28, tilt_deg=18.0)
    draw_crt_vhs(c, lt)


def scene_dawn(c, lt: float, sd: float) -> None:
    s = c.scale
    hy = _draw_neon_city_bg(c, 840 * s, dawn=0.85)
    # Orbital clocktower silhouette on right
    c.rect(c.w * 0.72, hy - 290 * s, 96 * s, 290 * s, fill="#241D3C", stroke="#181228", width=3 * s)
    c.circle(c.w * 0.768, hy - 210 * s, 32 * s, fill="#FFF2B8", stroke="#29183B", width=3 * s)
    _draw_ova_bike(c, c.w * 0.54, hy - 54 * s, 1.05)
    draw_crt_vhs(c, lt, scan_alpha=0.14)


film.scene("open", 4.5, scene_open)
film.scene("race", 4.5, scene_race)
film.scene("jump", 4.5, scene_jump)
film.scene("dawn", 5.0, scene_dawn)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
