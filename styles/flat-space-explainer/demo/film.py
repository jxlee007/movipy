"""Scale Zoom Explainer (कण से आकाशगंगा) — Powers of Orbi: night-blue flat space, concentric glow discs, scale ribbon."""
from __future__ import annotations

import math

from movipy import Film, eo, lerp, seg
from movipy.engines.print_type import draw_scale_rings

STYLE = "flat-space-explainer"
DUR = 18.5
NIGHT = "#0A1432"
RING1 = "#162A5E"
RING2 = "#224088"
AMBER = "#F4A236"
CORAL = "#E85D4A"
MINT = "#5ED4B0"
CREAM = "#F5EFE0"

film = Film(title_hi="कण से आकाशगंगा", title_en="Powers of Orbi", style=STYLE, dur=DUR, still_t=11.4)

film.cue(0.5, 4.4, "हमारा नन्हा कैमरा ऑर्बी — आकाशगंगा से सूरज पर नज़र टिकाता है।", "Little lens probe Orbi aims from the Milky Way toward our Sun.")
film.cue(5.0, 9.4, "प्रकाश की किरणें 8 मिनट 20 सेकंड में धरती तक पहुँचती हैं।", "Sunbeams step dot-by-dot to Earth in 8 minutes 20 seconds.")
film.cue(9.8, 13.8, "बादलों से उतरकर उँगली पर — यहाँ ऑर्बी सिर्फ़ 2 सेमी बड़ा है!", "Down to your fingertip: here Orbi stands at true 2 cm scale.")
film.cue(14.2, 18.0, "त्वचा के भीतर कणों की दुनिया तक — हर माप एकदम सटीक!", "Into cellular scale and a tiny virus — one continuous powers zoom!")

for k, p in enumerate(("D3", "A3", "E4", "A4", "F#4", "D4")):
    film.note(0.4 + k * 0.72, "pad", p, dur=1.2, vel=0.45, pan=-0.15)
    film.note(5.2 + k * 0.72, "kalimba", ("D5", "F#5", "A5", "E5", "B4", "A4")[k], dur=0.55, vel=0.70, pan=0.2)
for k, p in enumerate(("D4", "F#4", "A4", "D5")):
    film.note(14.3 + k * 0.75, "bell", p, dur=1.4, vel=0.68, pan=0.0)

film.hit("pop", at=0.6, gain=0.45)
film.hit("bell_chime", at=5.1, f0=880.0, d=0.9, gain=0.38)
film.hit("pop", at=10.5, gain=0.52)
film.hit("whoosh", at=14.3, d=0.40, gain=0.45)


def _draw_orbi(c, x: float, y: float, sc: float = 1.0, blink: float = 1.0) -> None:
    s = c.scale * sc
    draw_scale_rings(c, x, y, 42 * s, RING1, RING2)
    c.circle(x, y, 38 * s, fill=CREAM)
    c.circle(x, y, 26 * s, fill="#1E356B")
    c.circle(x, y, 14 * s * blink, fill=MINT)
    c.circle(x - 5 * s, y - 5 * s, 4 * s, fill="#FFFFFF")


def _draw_scale_ribbon(c, active_idx: int) -> None:
    s = c.scale
    labels = ["10^21 m GALAXY", "10^11 m SUN-EARTH", "10^-2 m HAND", "10^-7 m VIRUS"]
    rx, ry = 42 * s, 34 * s
    c.rect(rx, ry, 280 * s, 144 * s, fill="#0D1B44", stroke="#3858A8", width=2.0 * s, radius=10 * s)
    for i, lbl in enumerate(labels):
        yy = ry + 26 * s + i * 30 * s
        on = i == active_idx
        c.circle(rx + 22 * s, yy, 6 * s, fill=AMBER if on else "#3858A8")
        c.text(lbl, rx + 152 * s, yy, size=15, color=CREAM if on else "#6E85B8", role="mono", bold=on, track_id=f"srib_{i}", shadow=None)


def shot_galaxy_sightline(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=NIGHT)
    _draw_scale_ribbon(c, 0)
    gx, gy = c.w * 0.68, c.h * 0.44
    draw_scale_rings(c, gx, gy, 118 * s, RING1, RING2)
    for arm in range(3):
        for k in range(14):
            a = arm * (math.tau / 3.0) + k * 0.25 + lt * 0.3
            r = (18 + k * 9.5) * s
            c.circle(gx + math.cos(a) * r, gy + math.sin(a) * r * 0.55, (7.5 - k * 0.35) * s, fill=AMBER if k % 3 == 0 else CREAM)
    _draw_orbi(c, c.w * 0.24, c.h * 0.48, sc=1.15)
    dot_u = eo(seg(lt, 0.4, 2.8))
    for d in range(8):
        u = d / 7.0
        if u <= dot_u:
            c.circle(lerp(c.w * 0.30, gx, u), lerp(c.h * 0.48, gy, u), 5.0 * s, fill=MINT)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("कण से आकाशगंगा", c.w * 0.32, c.h * 0.22, size=46, color=CREAM, role="hi_sans", bold=True, alpha=ta, track_id="fse_hi", shadow=None)
    c.text("POWERS OF ORBI", c.w * 0.32, c.h * 0.30, size=24, color=AMBER, role="mono", bold=True, alpha=ta, track_id="fse_en", shadow=None)


def shot_sun_to_earth(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=NIGHT)
    _draw_scale_ribbon(c, 1)
    draw_scale_rings(c, c.w * 0.18, c.h * 0.46, 110 * s, "#2A2438", "#4D3428")
    c.circle(c.w * 0.18, c.h * 0.46, 94 * s, fill=AMBER)
    c.circle(c.w * 0.80, c.h * 0.46, 36 * s, fill="#3D85D8")
    c.circle(c.w * 0.80 - 8 * s, c.h * 0.46 - 4 * s, 14 * s, fill=MINT)
    walk = eo(seg(lt, 0.2, 3.6))
    for i in range(10):
        u = i / 9.0
        if u <= walk:
            c.circle(lerp(c.w * 0.28, c.w * 0.74, u), c.h * 0.46, 6.0 * s, fill=AMBER)
    mins = int(walk * 8)
    secs = int((walk * 500) % 60)
    c.text(f"LIGHT TRAVEL: 0{mins}:{secs:02d}", c.w * 0.50, c.h * 0.28, size=34, color=AMBER, role="mono", bold=True, track_id="sun_clk", pass_check=True, shadow=None)
    _draw_orbi(c, c.w * 0.50, c.h * 0.60, sc=0.85)


def shot_fingertip_scale(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=NIGHT)
    _draw_scale_ribbon(c, 2)
    fx_p, fy_p = c.w * 0.52, c.h * 0.54
    c.polygon([(fx_p - 260 * s, c.h), (fx_p - 120 * s, fy_p - 40 * s), (fx_p + 120 * s, fy_p - 40 * s), (fx_p + 260 * s, c.h)], fill="#D89878")
    c.circle(fx_p, fy_p - 24 * s, 122 * s, fill="#E8AE8C")
    c.ellipse(fx_p, fy_p - 44 * s, 68 * s, 44 * s, fill="#F5CBB2")
    _draw_orbi(c, fx_p - 12 * s, fy_p - 150 * s, sc=1.05)
    c.line(fx_p + 62 * s, fy_p - 190 * s, fx_p + 62 * s, fy_p - 110 * s, color=MINT, width=3.0 * s)
    c.text("ORBI = 2 CM (TRUE SCALE)", c.w * 0.78, c.h * 0.34, size=24, color=MINT, role="mono", bold=True, track_id="orbi_2cm", shadow=None)


def shot_virus_world(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=NIGHT)
    _draw_scale_ribbon(c, 3)
    vx, vy = c.w * 0.56, c.h * 0.45
    draw_scale_rings(c, vx, vy, 132 * s, RING1, RING2)
    for k in range(10):
        a = k * (math.tau / 10.0) + lt * 0.5
        c.line(vx + math.cos(a) * 85 * s, vy + math.sin(a) * 85 * s, vx + math.cos(a) * 124 * s, vy + math.sin(a) * 124 * s, color=CORAL, width=5.0 * s)
        c.circle(vx + math.cos(a) * 126 * s, vy + math.sin(a) * 126 * s, 9.0 * s, fill=AMBER)
    c.circle(vx, vy, 86 * s, fill=CORAL)
    _draw_orbi(c, vx - 140 * s, vy - 18 * s, sc=0.80, blink=0.4 if int(lt * 4) % 7 == 0 else 1.0)
    c.text("120 NANOMETERS", vx, c.h * 0.68, size=26, color=CREAM, role="mono", bold=True, track_id="nano_lbl", shadow=None)


film.scene("galaxy_sightline", 4.9, shot_galaxy_sightline)
film.scene("sun_to_earth", 4.8, shot_sun_to_earth)
film.scene("fingertip_scale", 4.5, shot_fingertip_scale)
film.scene("virus_world", 4.3, shot_virus_world)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
