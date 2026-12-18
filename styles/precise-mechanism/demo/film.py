"""Color-Coded Mechanism (precise-mechanism) — No-Battery Chronometer (three flat-cel color-coded anatomical subsystems + own-color outlines)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_gear, draw_hatched_section

STYLE = "precise-mechanism"

film = Film(
    title_hi="बिना बैटरी की घड़ी",
    title_en="THREE-SYSTEM CHRONOMETER",
    style=STYLE,
    dur=18.5,
    still_t=9.8,
)

film.cue(0.4, 4.4, "एनाटॉमी प्लेट की तरह घड़ी के तीनों तंत्र अलग रंगों में चमकते हैं।", "Pale ivory plate: three mechanical systems coded purely by color.")
film.cue(4.8, 9.2, "बैंगनी स्प्रिंग ऊर्जा देती है, फिर हरा गियर ट्रेन उसे आगे बढ़ाता है।", "Amethyst mainspring powers the emerald transmission gear train.")
film.cue(9.6, 13.8, "कोरल एस्केपमेंट टिक-टिक कर ऊर्जा को सटीक समय में बाँटता है।", "Coral anchor escapement regulates every quarter-second tick.")
film.cue(14.2, 18.2, "तीनों तंत्र मिलकर बिना बैटरी के स्थिर समय चलाते हैं।", "All three color-coded subsystems lock together without a battery.")

for b in range(44):
    t0 = b * 0.42
    film.hit("bell_tick", at=t0, gain=0.38)
    if b % 2 == 0:
        film.note(t0, "celesta", [64, 67, 71, 67][b % 4], dur=0.28, vel=0.32, pan=0.2)
    if b % 4 == 0:
        film.note(t0, "upright_bass", [45, 48, 52, 48][b % 4], dur=0.52, vel=0.40)

film.hit("click", at=5.0, gain=0.50)
film.hit("click", at=9.8, gain=0.50)


def _draw_chronometer(c, stage: int, t: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F4F2EC")
    cx, cy = c.w * 0.50, c.h * 0.46
    # Outer cut watch housing (hatched grey rim)
    c.circle(cx, cy, 245 * s, fill="#E5E1D6", stroke="#7A766D", width=5 * s)
    draw_hatched_section(c, cx - 220 * s, cy - 220 * s, 90 * s, 44 * s, stroke="#A39E93", spacing=10)
    c.circle(cx, cy, 212 * s, fill="#FAF9F5", stroke="#9C978D", width=2.5 * s)
    # 1) Amethyst Mainspring (Power) on left
    p_fill = "#9C5CE6" if stage >= 1 else "#D2CEC4"
    p_strk = "#4C237D" if stage >= 1 else "#7D7970"
    draw_gear(c, cx - 102 * s, cy + 12 * s, 68 * s, 14, t * 0.4, fill=p_fill, stroke=p_strk)
    # 2) Emerald Transmission Gear Train (Center)
    g_fill = "#2FA87A" if stage >= 2 else "#D2CEC4"
    g_strk = "#13523B" if stage >= 2 else "#7D7970"
    draw_gear(c, cx, cy - 18 * s, 56 * s, 12, -t * 0.65, fill=g_fill, stroke=g_strk)
    draw_gear(c, cx + 82 * s, cy - 42 * s, 38 * s, 10, t * 1.1, fill=g_fill, stroke=g_strk)
    # 3) Coral Escapement Regulator (Right/Bottom)
    e_fill = "#E85A4F" if stage >= 3 else "#D2CEC4"
    e_strk = "#8A241C" if stage >= 3 else "#7D7970"
    draw_gear(c, cx + 104 * s, cy + 46 * s, 46 * s, 15, t * 1.6, fill=e_fill, stroke=e_strk)
    # Color legend boxes at left edge
    legend = [("1 POWER", "#9C5CE6", stage >= 1), ("2 GEARS", "#2FA87A", stage >= 2), ("3 ESCAPE", "#E85A4F", stage >= 3)]
    for idx, (lbl, col, on) in enumerate(legend):
        lx, ly = c.w * 0.11, c.h * (0.34 + idx * 0.11)
        c.rect(lx - 72 * s, ly - 20 * s, 152 * s, 40 * s, fill=col if on else "#DEDAD0", stroke="#3A3732", width=2 * s, radius=6 * s)
        c.text(lbl, lx + 4 * s, ly, size=17, color="#FFFFFF" if on else "#5C5850", role="mono", bold=True, shadow=None, pass_check=True)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_chronometer(c, stage=1, t=lt)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.06, c.h * 0.07, c.w * 0.44, 108 * s, fill=(250, 249, 245, int(240 * ta)), stroke=(156, 92, 230, int(255 * ta)), width=2.8 * s, radius=8 * s)
    c.text("बिना बैटरी की घड़ी", c.w * 0.28, c.h * 0.112, size=36, color="#24221F", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="pm_hi")
    c.text("CHRONOMETER · 3 SYSTEMS", c.w * 0.28, c.h * 0.158, size=18, color="#4C237D", role="mono", bold=True, alpha=ta, shadow=None, track_id="pm_en")


def scene_gears(c, lt: float, sd: float) -> None:
    _draw_chronometer(c, stage=2, t=lt + 4.5)


def scene_escape(c, lt: float, sd: float) -> None:
    _draw_chronometer(c, stage=3, t=lt + 9.0)


def scene_run(c, lt: float, sd: float) -> None:
    _draw_chronometer(c, stage=3, t=lt + 13.5)


film.scene("open", 4.5, scene_open)
film.scene("gears", 4.5, scene_gears)
film.scene("escape", 4.5, scene_escape)
film.scene("run", 5.0, scene_run)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
