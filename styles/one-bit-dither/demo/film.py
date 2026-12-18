"""1-bit Dither — Radio Dish 1966 (strictly two inks #F2EDE0 & #111111, zero grey, 8x8 Bayer ordered dithered 3D-feel dish & moon fax)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import apply_onebit_bayer

STYLE = "one-bit-dither"

film = Film(
    title_hi="चाँद का पहला फ़ैक्स · 1966",
    title_en="THE MOON'S FAX · 1-BIT",
    style=STYLE,
    dur=18.5,
    still_t=10.8,
)

film.cue(0.4, 4.4, "सिर्फ़ दो स्याही — बिना किसी ग्रे शेड के 1-बिट बेयर डॉट्स में रेडियो डिश।", "Strictly two inks: zero grey, 8x8 Bayer dots shading the tracking dish.")
film.cue(4.8, 9.2, "सुदूर अंतरिक्ष से आती बीप तरंगें डिश पर उतरती हैं।", "Weak telemetry waves sweep down into the parabolic reflector cup.")
film.cue(9.6, 13.8, "टेलीप्रिंटर पर चाँद की सतह और क्रेटर डॉट-दर-डॉट छपते हैं!", "Lunar crater horizons print dot-by-dot across the 1-bit fax reel.")
film.cue(14.2, 18.2, "सुबह की अख़बार रिपोर्ट: 'चाँद की चट्टानें साफ़ दर्ज हुईं।' ", "Morning newsprint confirmation locks onto crisp paper-and-ink plate.")

_sine = [64, 67, 71, 67, 64, 59, 64, 64]
for i in range(44):
    t0 = i * 0.42
    p = _sine[i % len(_sine)]
    if i % 2 == 0:
        film.note(t0, "pulse", p + 12, dur=0.14, vel=0.35, pan=0.15)
    if i % 4 == 0:
        film.note(t0, "sub", p - 24, dur=0.45, vel=0.44)

for tf in (1.2, 5.2, 9.8, 14.5):
    film.hit("hud_lock", at=tf, gain=0.48)
film.hit("typewriter", at=10.6, gain=0.55)


def _draw_shaded_dish_scene(c, wave_u: float, show_moon: bool, t: float) -> None:
    s = c.scale
    # Paint grayscale tonal massing first — then quantize strictly to 1-bit Bayer #F2EDE0 / #111111!
    for band in range(8):
        u = band / 8.0
        g = int(230 - 155 * (1.0 - u))
        c.rect(0, c.h * u * 0.68, c.w, c.h * 0.12, fill=(g, g, g))
    fy = c.h * 0.68
    c.rect(0, fy, c.w, c.h - fy, fill=(65, 65, 65))
    if show_moon:
        # Giant shaded lunar sphere + foreground boulder silhouettes in crisp dither
        c.circle(c.w * 0.66, c.h * 0.34, 155 * s, fill=(215, 215, 215))
        c.circle(c.w * 0.72, c.h * 0.38, 128 * s, fill=(115, 115, 115))
        c.circle(c.w * 0.62, c.h * 0.30, 26 * s, fill=(85, 85, 85))
        c.circle(c.w * 0.70, c.h * 0.25, 18 * s, fill=(95, 95, 95))
    else:
        # Parabolic radio dish shaded cylinder + steel lattice base
        dx, dy = c.w * 0.48, fy - 125 * s
        c.polygon([(dx - 28 * s, fy), (dx + 28 * s, fy), (dx + 14 * s, dy + 30 * s), (dx - 14 * s, dy + 30 * s)], fill=(95, 95, 95))
        c.ellipse(dx, dy, 138 * s, 96 * s, fill=(225, 225, 225))
        c.ellipse(dx + 16 * s, dy + 10 * s, 112 * s, 74 * s, fill=(125, 125, 125))
        c.line(dx, dy, dx - 92 * s, dy - 108 * s, color=(20, 20, 20), width=6 * s)
        # Incoming signal waves
        for w in range(3):
            rr = (55 + ((wave_u * 140 + w * 46) % 140)) * s
            c.arc(dx - 92 * s, dy - 108 * s, rr, 195, 265, color=(245, 245, 245), width=4.5 * s)
    apply_onebit_bayer(c, low_w=480, low_h=270)


def scene_dish(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_shaded_dish_scene(c, lt * 0.4, show_moon=False, t=lt)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.15:
        c.rect(c.w * 0.08, c.h * 0.09, c.w * 0.42, 108 * s, fill="#F2EDE0", stroke="#111111", width=4 * s)
        c.text("चाँद का पहला फ़ैक्स", c.w * 0.29, c.h * 0.132, size=34, color="#111111", role="hi_sans", bold=True, shadow=None, track_id="ob_hi")
        c.text("THE MOON FAX · 1966", c.w * 0.29, c.h * 0.178, size=18, color="#111111", role="mono", bold=True, shadow=None, track_id="ob_en")


def scene_signal(c, lt: float, sd: float) -> None:
    _draw_shaded_dish_scene(c, 0.4 + lt * 0.6, show_moon=False, t=lt + 4.5)


def scene_lunar_fax(c, lt: float, sd: float) -> None:
    _draw_shaded_dish_scene(c, lt, show_moon=True, t=lt + 9.0)


def scene_print(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_shaded_dish_scene(c, lt, show_moon=True, t=lt + 13.5)
    c.rect(c.w * 0.10, c.h * 0.14, c.w * 0.34, 84 * s, fill="#F2EDE0", stroke="#111111", width=4 * s)
    c.text("LUNA-9 · VERIFIED", c.w * 0.27, c.h * 0.182, size=24, color="#111111", role="mono", bold=True, shadow=None, track_id="ob_ver")


film.scene("dish", 4.5, scene_dish)
film.scene("signal", 4.5, scene_signal)
film.scene("lunar_fax", 4.5, scene_lunar_fax)
film.scene("print", 5.0, scene_print)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
