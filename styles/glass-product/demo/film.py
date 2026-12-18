"""Glass Product Render — Prism Chrono-Dial (dark-field strip-light sweeps, dispersion rims, 40° exploded gears, magnetic snap & floor caustics)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.three_d_mini import draw_glass_ring_lens, draw_glass_studio_floor

STYLE = "glass-product"

film = Film(
    title_hi="क्रोनो डायल · काँच रेंडर",
    title_en="CHRONO DIAL · GLASS RENDER",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "अनंत काले स्टूडियो में पतली सफ़ेद पट्टी नीलम काँच की किनारी पर इंद्रधनुष खींचती है।", "Dark-field studio: a vertical strip light traces dispersion rainbows on curved glass.")
film.cue(4.8, 9.2, "फ़ोकस पारदर्शी आवरण से भीतर की साटिन टाइटेनियम गियर रिंग पर जाता है।", "Rack focus slides through clear sapphire to reveal satin-titanium gear internals.")
film.cue(9.6, 13.8, "चालीस डिग्री अक्ष पर पुर्जे तैरकर अलग होते हैं — फिर बीट पर एक साथ लॉक हो जाते हैं।", "40° exploded view floats apart in silence — snapping shut on the bass downbeat!")
film.cue(14.2, 18.2, "आंतरिक लाइट रिंग स्यान से बैंगनी चमकती है — काली सतह पर कॉस्टिक छल्ले फैलते हैं।", "Cyan-to-violet light guides pulse inside as dispersion caustic rings cross the mirror floor.")

# Minimal dark-field electronic score (sub drone, FM glass plucks, half-bar total silence before snap, 808 drop)
_minor = [57, 60, 64, 67, 64, 60, 55, 57]
for i in range(44):
    t0 = i * 0.42
    if 12.1 <= t0 <= 12.8:
        continue  # Total silence before magnetic snap at 12.8s!
    p = _minor[i % len(_minor)]
    film.note(t0, "pad", 45, dur=0.80, vel=0.38)
    film.note(t0, "bell", p + 12, dur=0.22, vel=0.32, pan=-0.18 if i % 2 == 0 else 0.18)
    if t0 >= 12.8:
        film.note(t0, "sub", 33, dur=0.35, vel=0.58)

film.hit("glass_shimmer", at=0.8, gain=0.45)
film.hit("glass_shimmer", at=5.2, f0=1950.0, gain=0.48)
film.hit("magnetic_click", at=12.8, gain=0.65)
film.hit("magnetic_click", at=12.84, gain=0.55)
film.hit("glass_chord", at=12.88, f0=523.25, gain=0.62)


def _draw_gear_ring(c, cx: float, cy: float, r: float, ang: float) -> None:
    s = c.scale
    rs = r * s
    c.circle(cx, cy, rs, stroke="#B4BCC6", width=7 * s)
    c.circle(cx, cy, rs * 0.72, fill="#1E2228", stroke="#7F8894", width=2.4 * s)
    for k in range(12):
        a = ang + k * (math.tau / 12.0)
        tx = cx + math.cos(a) * (rs + 6 * s)
        ty = cy + math.sin(a) * (rs + 6 * s)
        c.circle(tx, ty, 4.5 * s, fill="#D5DCE4")


def scene_sweep(c, lt: float, sd: float) -> None:
    draw_glass_studio_floor(c, pulse_u=0.0)
    sw = -1.2 + lt * 0.85
    draw_glass_ring_lens(c, c.w * 0.50, c.h * 0.44, 155.0, sweep_ang=sw, glow_u=0.0)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("क्रोनो डायल", c.w * 0.50, c.h * 0.13, size=48, color="#F2F6FA", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="gp_hi")
        c.text("CHRONO DIAL  ·  GLASS STUDY", c.w * 0.50, c.h * 0.195, size=18, color="#8AA4BC", role="en_sans", alpha=ta, shadow=None, track_id="gp_en")


def scene_rack(c, lt: float, sd: float) -> None:
    draw_glass_studio_floor(c, pulse_u=0.15 * (lt / sd))
    _draw_gear_ring(c, c.w * 0.50, c.h * 0.44, 86.0, lt * 1.1)
    draw_glass_ring_lens(c, c.w * 0.50, c.h * 0.44, 158.0, sweep_ang=lt * 1.2, glow_u=0.35 * eo(seg(lt, 0.4, 3.0)))


def scene_explode_snap(c, lt: float, sd: float) -> None:
    # Parts drift apart along 40° diagonal axis, hover, then snap shut at 3.8s (12.8s global)
    if lt < 3.6:
        sep = eo(seg(lt, 0.1, 2.2))
        glow = 0.25
        caustic = 0.08
    else:
        snap = 1.0 - eo(seg(lt, 3.6, 3.95))
        sep = snap
        glow = 0.25 + 0.75 * (1.0 - snap)
        caustic = 0.1 + 0.85 * (1.0 - snap)
    draw_glass_studio_floor(c, pulse_u=caustic, accent="#62DCFF")
    s = c.scale
    dx, dy = 148.0 * s * sep, -98.0 * s * sep
    cx, cy = c.w * 0.50, c.h * 0.44
    # Rear frosted dial backplate
    c.circle(cx - dx, cy - dy, 132 * s, fill=(56, 66, 78, 175), stroke="#9FB0C2", width=2.2 * s)
    # Center metallic chronograph gear assembly
    _draw_gear_ring(c, cx, cy, 88.0, lt * 0.8)
    # Front sapphire crystal lens rim with light guide
    draw_glass_ring_lens(c, cx + dx, cy + dy, 152.0, sweep_ang=lt * 0.9, glow_u=glow, accent="#A98BFF")


def scene_caustics_end(c, lt: float, sd: float) -> None:
    pulse = (lt * 0.65) % 1.0
    col = "#62DCFF" if int(lt * 1.5) % 2 == 0 else "#A98BFF"
    draw_glass_studio_floor(c, pulse_u=pulse, accent=col)
    _draw_gear_ring(c, c.w * 0.50, c.h * 0.44, 88.0, lt * 1.6)
    draw_glass_ring_lens(c, c.w * 0.50, c.h * 0.44, 154.0, sweep_ang=lt * 0.75, glow_u=0.95, accent=col)


film.scene("sweep", 4.5, scene_sweep)
film.scene("rack", 4.5, scene_rack)
film.scene("explode", 4.5, scene_explode_snap)
film.scene("caustics", 5.0, scene_caustics_end)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
