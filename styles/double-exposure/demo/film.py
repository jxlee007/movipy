"""Double Exposure — City of Migrants (monochrome silhouette windows with parallax town/forest fills + warm #FFA152 lamps)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.film_light import draw_double_exposure_window

STYLE = "double-exposure"

film = Film(
    title_hi="प्रवासी पक्षी और शहर",
    title_en="CITY OF MIGRANTS · DOUBLE EXPOSURE",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "धुँधलके के आकाश में एक लोमड़ी की आकृति के भीतर चीड़ के जंगल की तस्वीर खुलती है।", "High-key dusk: a fox silhouette opens a monochrome pine ridge inside.")
film.cue(4.8, 9.2, "उड़ते उल्लू के पंखों के अंदर बर्फीली पहाड़ियों और रेल पटरियों की रोशनी जगमगाती है।", "Owl wings glide while slower parallax snow-bridge lamps flicker warm.")
film.cue(9.6, 13.8, "नदी की लहरों में ऊदबिलाव के भीतर रात के शहर और पुल के दीये जल उठते हैं।", "An otter silhouette carries a lit night harbour — warm lamps light one by one.")
film.cue(14.2, 18.2, "अंदर और बाहर का किनारा एक हो जाता है — प्रवासी घर लौट आए हैं।", "Inner shoreline and outer river slide into register as one photograph.")

_strings = [45, 52, 57, 60, 57, 52, 48, 45]
for i in range(44):
    t0 = i * 0.42
    p = _strings[i % len(_strings)]
    film.note(t0, "pad", p, dur=0.90, vel=0.38)
    if i % 2 == 0:
        film.note(t0, "harp", p + 12, dur=0.35, vel=0.32, pan=0.2)

for tc in (0.6, 14.6):
    film.hit("camera_shutter", at=tc, gain=0.55)
film.hit("bell_chime", at=9.8, gain=0.40)


def _draw_highkey_sky(c) -> None:
    c.gradient_v("#F0EFEA", "#B9BDC4")
    c.circle(c.w * 0.78, c.h * 0.24, 52 * c.scale, fill="#FAF9F5")


def _draw_monochrome_town_fill(c, shift_x: float, lamps_n: int, bridge: bool = False) -> None:
    s = c.scale
    c.gradient_v("#2D3542", "#14181F")
    # Night harbour buildings + pine silhouettes centered around frame with warm lit #FFA152/#FFDB9E windows
    for k in range(13):
        bx = (k * 175 - 120 + shift_x) * s
        bh = (150 + ((k * 67) % 150)) * s
        by = c.h * 0.60 - bh
        c.rect(bx, by, 142 * s, bh + c.h * 0.40, fill="#161920", stroke="#454E5E", width=1.8 * s)
        # Distributed lighting order so center skyline inside silhouette lights progressively
        lit_order = (k * 5 + 3) % 13
        if lit_order < lamps_n:
            for r in range(3):
                for row in range(2):
                    lx = bx + (30 + r * 38) * s
                    ly = by + (28 + row * 34 + (k % 2) * 10) * s
                    for rad, a in ((28, 30), (14, 65)):
                        c.circle(lx, ly, rad * s, fill=(255, 161, 82, a))
                    c.rect(lx - 6 * s, ly - 7 * s, 12 * s, 14 * s, fill="#FFE2A8")
    if bridge:
        c.line(0, c.h * 0.50, c.w, c.h * 0.50, color="#6A7382", width=5 * s)
        for p_i in range(16):
            lx = (p_i * 130 + (shift_x * 0.5)) * s
            c.circle(lx, c.h * 0.495, 16 * s, fill=(255, 161, 82, 46))
            c.circle(lx, c.h * 0.495, 5 * s, fill="#FFDF9E")


def _mask_fox(md, w: int, h: int, s: float, shift: float) -> None:
    cx, cy = w * (0.48 + shift * 0.08), h * 0.48
    pts = [
        (cx - 210 * s, cy + 85 * s),
        (cx - 120 * s, cy + 25 * s),
        (cx - 45 * s, cy - 35 * s),
        (cx + 85 * s, cy - 55 * s),
        (cx + 150 * s, cy - 110 * s),
        (cx + 175 * s, cy - 52 * s),
        (cx + 225 * s, cy - 30 * s),
        (cx + 155 * s, cy + 12 * s),
        (cx + 115 * s, cy + 118 * s),
        (cx + 75 * s, cy + 118 * s),
        (cx + 68 * s, cy + 40 * s),
        (cx - 42 * s, cy + 48 * s),
        (cx - 72 * s, cy + 118 * s),
        (cx - 110 * s, cy + 118 * s),
        (cx - 95 * s, cy + 56 * s),
    ]
    md.polygon(pts, fill=255)


def _mask_owl(md, w: int, h: int, s: float, flap: float) -> None:
    cx, cy = w * 0.50, h * 0.44
    wy = math.sin(flap * 3.8) * 65 * s
    pts = [
        (cx, cy - 56 * s),
        (cx + 28 * s, cy - 78 * s),
        (cx + 65 * s, cy - 35 * s),
        (cx + 260 * s, cy - 110 * s + wy),
        (cx + 195 * s, cy + 25 * s),
        (cx + 42 * s, cy + 68 * s),
        (cx, cy + 108 * s),
        (cx - 42 * s, cy + 68 * s),
        (cx - 195 * s, cy + 25 * s),
        (cx - 260 * s, cy - 110 * s + wy),
        (cx - 65 * s, cy - 35 * s),
        (cx - 28 * s, cy - 78 * s),
    ]
    md.polygon(pts, fill=255)


def _mask_otter(md, w: int, h: int, s: float, wave: float) -> None:
    cx, cy = w * 0.50, h * 0.46 + math.sin(wave * 3.0) * 16 * s
    pts = [
        (cx - 340 * s, cy + 48 * s),
        (cx - 255 * s, cy - 8 * s),
        (cx - 145 * s, cy - 62 * s),
        (cx + 20 * s, cy - 92 * s),
        (cx + 150 * s, cy - 84 * s),
        (cx + 208 * s, cy - 116 * s),
        (cx + 230 * s, cy - 94 * s),
        (cx + 286 * s, cy - 58 * s),
        (cx + 306 * s, cy - 22 * s),
        (cx + 242 * s, cy + 8 * s),
        (cx + 185 * s, cy + 92 * s),
        (cx + 132 * s, cy + 92 * s),
        (cx + 115 * s, cy + 42 * s),
        (cx - 65 * s, cy + 52 * s),
        (cx - 95 * s, cy + 96 * s),
        (cx - 155 * s, cy + 96 * s),
        (cx - 142 * s, cy + 48 * s),
        (cx - 270 * s, cy + 72 * s),
    ]
    md.polygon(pts, fill=255)


def scene_fox(c, lt: float, sd: float) -> None:
    draw_double_exposure_window(c, _draw_highkey_sky, lambda fc: _draw_monochrome_town_fill(fc, -lt * 18, 4), lambda md, w, h, s: _mask_fox(md, w, h, s, lt / sd))
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("प्रवासी पक्षी और शहर", c.w * 0.25, c.h * 0.14, size=36, color="#181A1F", role="hi_serif", bold=True, alpha=ta, shadow=None, track_id="de_hi")
        c.text("CITY OF MIGRANTS", c.w * 0.25, c.h * 0.20, size=20, color="#4A4E58", role="en_serif", alpha=ta, shadow=None, track_id="de_en")


def scene_owl(c, lt: float, sd: float) -> None:
    draw_double_exposure_window(c, _draw_highkey_sky, lambda fc: _draw_monochrome_town_fill(fc, -lt * 26 - 60, 7), lambda md, w, h, s: _mask_owl(md, w, h, s, lt))


def scene_otter(c, lt: float, sd: float) -> None:
    lamps = 2 + int(lt * 2.2)
    draw_double_exposure_window(c, _draw_highkey_sky, lambda fc: _draw_monochrome_town_fill(fc, -lt * 22 - 120, lamps, bridge=True), lambda md, w, h, s: _mask_otter(md, w, h, s, lt))


def scene_register(c, lt: float, sd: float) -> None:
    u = eo(seg(lt, 0.2, 2.2))
    if u < 0.72:
        draw_double_exposure_window(c, _draw_highkey_sky, lambda fc: _draw_monochrome_town_fill(fc, -140, 11, bridge=True), lambda md, w, h, s: _mask_otter(md, w, h, s, 0.0))
    else:
        _draw_monochrome_town_fill(c, -140, 11, bridge=True)
        c.text("घर वापसी · REGISTER", c.w * 0.50, c.h * 0.20, size=34, color="#F5E6CC", role="hi_serif", bold=True, track_id="de_reg")


film.scene("fox", 4.5, scene_fox)
film.scene("owl", 4.5, scene_owl)
film.scene("otter", 4.5, scene_otter)
film.scene("register", 5.0, scene_register)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
