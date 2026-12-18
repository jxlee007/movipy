"""Isometric People Scene — Platform 4 Rule (full-bleed #EAE2D3 concrete, 30° three-tone solids, faceless rear figures, cut-away train lid, floor serif typography)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.three_d_mini import draw_iso_figure_back
from movipy.gl3d import draw_iso_box

STYLE = "isometric-picture-book"

film = Film(
    title_hi="प्लेटफ़ॉर्म नियम · आइसोमेट्रिक",
    title_en="STEP BACK & BOARD · ISOMETRIC",
    style=STYLE,
    dur=18.5,
    fps=30,
    still_t=10.8,
)

film.cue(0.4, 4.4, "प्लेटफ़ॉर्म चार पर पीली पट्टी के पीछे यात्री एक सीधी कतार में प्रतीक्षा करते हैं।", "Platform 4 concrete floor: faceless commuters wait quietly behind the ginger stripe.")
film.cue(4.8, 9.2, "मेट्रो ट्रेन आती है — छत काग़ज़ की तरह ऊपर खुलती है और निकलने का तीर चमकता है।", "Train docks: cutaway roof flips open like a paper flap while persimmon arrows light.")
film.cue(9.6, 13.8, "बाहर निकलने वाले पहले चलते हैं — किनारे खड़े यात्री रास्ता देते हैं, कोई धक्का-मुक्की नहीं।", "Exiting riders clear out first as waiting rows hold wide — order replaces gridlock.")
film.cue(14.2, 18.2, "ज़मीन पर दोनों समय पट्टियाँ बनती हैं — 42 सेकंड बनाम शांत 18 सेकंड की बोर्डिंग।", "Bars painted on the concrete compare timings: 42s crowd jam vs orderly 18s.")

# Calm vibraphone + upright piano + pizzicato walk rhythm (STYLE.md §7)
_vib = [65, 69, 72, 77, 74, 72, 69, 65]
for i in range(44):
    t0 = i * 0.42
    p = _vib[i % len(_vib)]
    film.note(t0, "piano", p, dur=0.35, vel=0.38)
    if i % 2 == 0:
        film.note(t0, "celesta", p + 12, dur=0.25, vel=0.32, pan=0.15)
    if 9.6 <= t0 <= 13.6:
        film.note(t0 + 0.14, "marimba", p - 12, dur=0.14, vel=0.28)

film.hit("bell_chime", at=4.9, f0=659.2, gain=0.42)
film.hit("paper_crease", at=5.6, gain=0.45)
film.hit("bell_tick", at=14.6, gain=0.38)


def _draw_platform_ground(c) -> None:
    s = c.scale
    # Full-bleed concrete floor (#EAE2D3 — NO floating board edge, NO vignette!)
    c.rect(0, 0, c.w, c.h, fill="#EAE2D3")
    # Faint 30° isometric slab grid + ginger safety line (#E2AE3A)
    for k in range(-6, 12):
        x0 = k * 190 * s
        c.line(x0, c.h, x0 + c.w * 0.75, c.h - c.w * 0.43, color=(42, 46, 41, 22), width=1.4 * s)
    # Ginger platform edge safety stripe along isometric axis
    p1 = (c.w * 0.08, c.h * 0.68)
    p2 = (c.w * 0.92, c.h * 0.24)
    c.line(p1[0], p1[1], p2[0], p2[1], color="#E2AE3A", width=11 * s)


def scene_queue(c, lt: float, sd: float) -> None:
    _draw_platform_ground(c)
    s = c.scale
    # Waiting commuters sorted back-to-front along waiting marks behind ginger line
    tops = ("#C88A36", "#5D7D9A", "#7C7484", "#D8CFC0")
    for idx in range(6):
        fx = c.w * (0.28 + idx * 0.08)
        fy = c.h * (0.64 - idx * 0.04) + 38 * s
        draw_iso_figure_back(c, fx, fy, tops[idx % 4], walk_phase=0.0, scale_f=1.15)
    # Floor type landing cleanly along platform clear floor
    c.text("प्लेटफ़ॉर्म 04 · STEP BACK", c.w * 0.50, c.h * 0.19, size=34, color="#2A2E29", role="hi_serif", bold=True, shadow=None, track_id="iso_t1")


def scene_train_lid(c, lt: float, sd: float) -> None:
    _draw_platform_ground(c)
    s = c.scale
    # Train sliding cleanly parallel along platform upper berth (along -z axis, behind ginger stripe)
    tz = 3.2 - eo(seg(lt, 0.0, 1.5)) * 2.4
    for seg_i in range(3, -1, -1):
        draw_iso_box(c, -1.9, -0.1, tz - seg_i * 1.75, sx=1.15, sy=0.95, sz=1.62, scale=96 * s, color="#3D6B59", edge="#1F3B30", ox=-40 * s, oy=-120 * s)
    # Persimmon #D0573A cutaway lid flipped open upward
    lid_u = eo(seg(lt, 1.6, 3.0))
    if lid_u > 0.05:
        c.polygon(
            [(c.w * 0.36, c.h * 0.22 - 58 * s * lid_u), (c.w * 0.70, c.h * 0.09 - 58 * s * lid_u), (c.w * 0.74, c.h * 0.17 - 20 * s * lid_u), (c.w * 0.40, c.h * 0.30 - 20 * s * lid_u)],
            fill="#F1E8D8",
            stroke="#2A2E29",
            width=2 * s,
        )
    tops = ("#C88A36", "#5D7D9A", "#7C7484", "#D8CFC0")
    for idx in range(5):
        draw_iso_figure_back(c, c.w * (0.28 + idx * 0.08), c.h * (0.64 - idx * 0.04) + 46 * s, tops[idx % 4], scale_f=1.15)


def scene_exit_order(c, lt: float, sd: float) -> None:
    _draw_platform_ground(c)
    s = c.scale
    for seg_i in range(3, -1, -1):
        draw_iso_box(c, -1.9, -0.1, 0.8 - seg_i * 1.75, sx=1.15, sy=0.78, sz=1.62, scale=96 * s, color="#3D6B59", edge="#1F3B30", ox=-40 * s, oy=-120 * s)
    # Persimmon rule arrow growing from middle train door outward down-right onto platform
    arr_u = eo(seg(lt, 0.2, 1.4))
    c.line(c.w * 0.46, c.h * 0.47, c.w * (0.46 + 0.14 * arr_u), c.h * (0.47 + 0.14 * arr_u), color="#D0573A", width=8 * s)
    # Two rows of parted waiting passengers + exiting riders moving outward cleanly at 30fps!
    tops = ("#C88A36", "#5D7D9A", "#7C7484", "#D8CFC0")
    for side in (-1, 1):
        for r in range(2):
            draw_iso_figure_back(c, c.w * (0.48 + side * (0.14 + r * 0.05)), c.h * (0.61 + r * 0.06), tops[(r + side) % 4], scale_f=1.15)
    walk = eo(seg(lt, 0.4, 3.6))
    for k in range(3):
        ux = c.w * (0.46 + walk * 0.16 + k * 0.03)
        uy = c.h * (0.47 + walk * 0.16 + k * 0.03)
        draw_iso_figure_back(c, ux, uy, tops[k], walk_phase=lt * 9.0 + k, scale_f=1.15)
    c.text("पहले निकास · EXIT FIRST", c.w * 0.24, c.h * 0.24, size=32, color="#D0573A", role="hi_serif", bold=True, shadow=None, pass_check=True)


def scene_bars(c, lt: float, sd: float) -> None:
    _draw_platform_ground(c)
    s = c.scale
    # Two proportional time bars painted cleanly along isometric platform concrete
    u1 = eo(seg(lt, 0.2, 1.4))
    u2 = eo(seg(lt, 0.5, 1.5))
    c.rect(c.w * 0.22, c.h * 0.34, c.w * 0.52 * u1, 36 * s, fill="#2A2E29")
    c.text("42 s", c.w * 0.78, c.h * 0.358, size=28, color="#2A2E29", role="en_serif", bold=True, shadow=None, pass_check=True)
    c.rect(c.w * 0.22, c.h * 0.46, c.w * 0.24 * u2, 36 * s, fill="#D0573A")
    c.text("18 s", c.w * 0.50, c.h * 0.478, size=28, color="#D0573A", role="en_serif", bold=True, shadow=None, pass_check=True)
    c.text("ORDER CUTS BOARDING BY 57%", c.w * 0.50, c.h * 0.62, size=24, color="#2A2E29", role="en_serif", bold=True, shadow=None, pass_check=True)


film.scene("queue", 4.5, scene_queue)
film.scene("lid", 4.5, scene_train_lid)
film.scene("exit", 4.5, scene_exit_order)
film.scene("bars", 5.0, scene_bars)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
