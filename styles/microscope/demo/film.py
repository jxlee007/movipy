"""Under the Microscope — Stomata Aperture Count (graphite bench slide, turret 10x->40x focus breath, focal-plane sweep, mint pixel share counter)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_microscope_stage
from movipy.math import lerp

STYLE = "microscope"

film = Film(
    title_hi="सूक्ष्मदर्शी रंध्र",
    title_en="STOMATA · 40X COUNT",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "ग्रेफाइट बेंच पर कांच की स्लाइड के भीतर पत्ती की कोशिकाएं चमकती हैं।", "Whole-mount epidermal slide illuminated on dark graphite bench.")
film.cue(4.8, 9.2, "लेंस 10x से 40x पर घूमता है — फ़ोकस की हल्की सांस के साथ रंध्र दिखते हैं।", "Turret steps 10x to 40x — brief rack focus settles onto guard cells.")
film.cue(9.6, 13.8, "पुदीनी रंग की स्कैन रिंग हर खुले रंध्र का सटीक क्षेत्रफल 31% नापती है।", "Mint scan ring samples pixel coverage — 31.4% open stomatal area.")
film.cue(14.2, 18.2, "दोनों नाप एक साथ स्लाइड पर स्थिर होते हैं — स्केल बार 50 माइक्रोन पर है।", "Scale bar calibrated at 50 microns — pixel count anchored to sample.")

for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "vibraphone", [64, 67, 71, 76][i % 4], dur=0.32, vel=0.38, pan=-0.15 if i % 2 == 0 else 0.15)
    if i % 4 == 2:
        film.note(t0, "glockenspiel", 83 if i % 8 == 2 else 88, dur=0.28, vel=0.34, pan=0.22)

film.hit("turret_click", at=4.95, gain=0.68)
film.hit("sonar_sweep", at=6.2, f0=820.0, gain=0.48)
film.hit("bell_chime", at=10.1, f0=659.25, gain=0.58)
film.hit("hud_lock", at=15.0, f0=988.0, gain=0.52)

_CELLS = [
    (-0.42, -0.24, 0.16, "#B9648B"),
    (-0.08, -0.35, 0.18, "#C7789C"),
    (0.32, -0.20, 0.17, "#AA527B"),
    (-0.32, 0.22, 0.19, "#B9648B"),
    (0.05, 0.05, 0.21, "#9B3D6B"),
    (0.38, 0.24, 0.16, "#C7789C"),
    (-0.02, 0.42, 0.15, "#AA527B"),
]


def _draw_scale_card(c, scale_txt: str, fov_txt: str, pct_txt: str = "") -> None:
    s = c.scale
    c.rect(c.w - 310 * s, 28 * s, 266 * s, 96 * s, fill=(18, 22, 28, 215), stroke="#454E5C", width=1.4 * s, radius=10 * s)
    c.line(c.w - 280 * s, 58 * s, c.w - 160 * s, 58 * s, color="#26C281", width=3.5 * s)
    c.text(scale_txt, c.w - 105 * s, 58 * s, size=18, color="#F4F1EC", role="mono", bold=True, shadow=None, pass_check=True)
    c.text(fov_txt, c.w - 177 * s, 96 * s, size=14, color="#9AA6B4", role="mono", bold=True, shadow=None, pass_check=True)
    if pct_txt:
        c.rect(c.w - 310 * s, 142 * s, 266 * s, 98 * s, fill=(18, 22, 28, 220), stroke="#26C281", width=1.8 * s, radius=10 * s)
        c.text(pct_txt, c.w - 177 * s, 180 * s, size=40, color="#78F0CD", role="mono", bold=True, shadow=None, pass_check=True)
        c.text("OPEN PORE SHARE", c.w - 177 * s, 218 * s, size=13, color="#C2D0DC", role="mono", bold=True, shadow=None, pass_check=True)


def scene_slide_10x(c, lt: float, sd: float) -> None:
    draw_microscope_stage(c, c.w * 0.44, c.h * 0.46, 260, _CELLS, focus_y=0.0, magnification="10x", scan_u=0.0)
    _draw_scale_card(c, "200 um", "FOV 1.4 mm")


def scene_turret_40x(c, lt: float, sd: float) -> None:
    fy = lerp(-0.5, 0.05, eo(seg(lt, 0.3, 1.8)))
    draw_microscope_stage(c, c.w * 0.44, c.h * 0.46, 300, _CELLS, focus_y=fy, magnification="40x", scan_u=0.0)
    _draw_scale_card(c, "50 um", "FOV 350 um")


def scene_count_scan(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.2, 1.8))
    draw_microscope_stage(c, c.w * 0.44, c.h * 0.46, 305, _CELLS, focus_y=0.05, magnification="40x", scan_u=u)
    _draw_scale_card(c, "50 um", "FOV 350 um", pct_txt=f"{31.4 * u:.1f}%")


def scene_climb_hold(c, lt: float, sd: float) -> None:
    r = lerp(305, 250, eo(seg(lt, 0.4, 2.2)))
    draw_microscope_stage(c, c.w * 0.44, c.h * 0.46, r, _CELLS, focus_y=0.05, magnification="40x", scan_u=1.0)
    _draw_scale_card(c, "50 um", "0.35 um/PX", pct_txt="31.4%")


film.scene("slide", 4.5, scene_slide_10x)
film.scene("turret", 4.5, scene_turret_40x)
film.scene("count", 4.5, scene_count_scan)
film.scene("climb", 5.0, scene_climb_hold)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
