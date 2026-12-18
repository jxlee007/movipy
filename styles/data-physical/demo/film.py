"""Data Physicalization — Grid Battery vs Pumped Hydro Storage (warm greige sweep, walnut slab, countable aluminium & teal acrylic wafers + brass 10th ruler)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_physical_stack, draw_physical_studio_base
from movipy.math import lerp

STYLE = "data-physical"

film = Film(
    title_hi="भौतिक ऊर्जा चार्ट",
    title_en="STORAGE · 1 WAFER = 2 GW",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "अखरोट की मेज़ पर एक धातु की चपटी टिकिया बराबर 2 गीगावाट क्षमता दिखाती है।", "Walnut studio table sets the rule: one stacked wafer equals 2 GW capacity.")
film.cue(4.8, 9.2, "प्रत्येक दसवीं परत पर पीतल की टिकिया खुद इस ढेर का पैमाना बन जाती है।", "Brass 10th-unit wafer rings a glockenspiel chime as stacks act as rulers.")
film.cue(9.6, 13.8, "नीला एक्रिलिक पंप हाइड्रो और एल्यूमिनियम बैटरी भंडारण एक साथ बढ़ते हैं।", "Teal acrylic hydro wafers climb alongside brushed aluminium battery stacks.")
film.cue(14.2, 18.2, "अंतिम पीतल का सिक्का 42 गीगावाट कुल ग्रिड लक्ष्य पर आकर रुकता है।", "Final brass weight settles — 42 GW combined dispatchable storage.")

# Material percussion: glockenspiel & woodblock pitched with wafer landing height
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "marimba", [55, 58, 62, 67][i % 4], dur=0.22, vel=0.38, pan=-0.16 if i % 2 == 0 else 0.16)
    if i % 4 == 2:
        film.note(t0, "glockenspiel", 79 + (i % 5), dur=0.26, vel=0.34, pan=0.20)

film.hit("woodblock", at=0.45, pitch=1.1, gain=0.62)
film.hit("bell_chime", at=5.2, f0=659.25, gain=0.58)
film.hit("click", at=9.8, pitch=1.2, gain=0.64)
film.hit("gong", at=15.0, f0=174.6, d=1.8, gain=0.60)


def _draw_data_label(c, x: float, y: float, title: str, val: str, col: str) -> None:
    s = c.scale
    c.rect(x - 120 * s, y - 48 * s, 240 * s, 88 * s, fill=(244, 240, 234, 224), stroke="#1C1D20", width=1.4 * s, radius=6 * s)
    c.text(title, x, y - 24 * s, size=14, color="#4A4740", role="mono", bold=True, shadow=None, pass_check=True)
    c.text(val, x, y + 14 * s, size=36, color=col, role="mono", bold=True, shadow=None, pass_check=True)


def scene_unit_rule(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_physical_studio_base(c)
    draw_physical_stack(c, c.w * 0.44, c.h * 0.65, 1, "#E4E8ED", "#C8CCD1", width_px=130)
    c.rect(c.w * 0.56, c.h * 0.34, 320 * s, 118 * s, fill=(244, 240, 234, 230), stroke="#1C1D20", width=1.8 * s, radius=8 * s)
    c.text("1 WAFER = 2 GW", c.w * 0.56 + 160 * s, c.h * 0.34 + 42 * s, size=26, color="#1C1D20", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("CEA GRID LOG · CC BY 4.0", c.w * 0.56 + 160 * s, c.h * 0.34 + 86 * s, size=13, color="#6A645B", role="mono", bold=True, shadow=None, pass_check=True)


def scene_brass_ruler(c, lt: float, sd: float) -> None:
    draw_physical_studio_base(c)
    n = max(1, int(11 * eo(seg(lt, 0.15, 2.0))))
    top_y = draw_physical_stack(c, c.w * 0.44, c.h * 0.66, n, "#E4E8ED", "#C8CCD1", width_px=112)
    _draw_data_label(c, c.w * 0.66, top_y, "BATTERY BESS", f"{n * 2} GW", "#1C1D20")


def scene_paired_climb(c, lt: float, sd: float) -> None:
    draw_physical_studio_base(c)
    u = eo(seg(lt, 0.15, 1.8))
    n_bess = max(1, int(11 * u))
    n_hydro = max(1, int(10 * u))
    ty1 = draw_physical_stack(c, c.w * 0.36, c.h * 0.67, n_bess, "#E4E8ED", "#C8CCD1", width_px=106)
    ty2 = draw_physical_stack(c, c.w * 0.62, c.h * 0.67, n_hydro, "#C7ECEE", "#9FD3D6", width_px=106)
    _draw_data_label(c, c.w * 0.22, ty1, "BATTERY STACK", f"{n_bess * 2} GW", "#1C1D20")
    _draw_data_label(c, c.w * 0.78, ty2, "PUMPED HYDRO", f"{n_hydro * 2} GW", "#21747A")


def scene_final_puck(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_physical_studio_base(c)
    draw_physical_stack(c, c.w * 0.34, c.h * 0.67, 11, "#E4E8ED", "#C8CCD1", width_px=96)
    draw_physical_stack(c, c.w * 0.50, c.h * 0.67, 10, "#C7ECEE", "#9FD3D6", width_px=96)
    puck_y = lerp(c.h * 0.18, c.h * 0.66, eo(seg(lt, 0.2, 0.9)))
    c.ellipse(c.w * 0.72, puck_y, 72 * s, 22 * s, fill="#D2B07A", stroke="#2C1E15", width=2.0 * s)
    c.rect(48 * s, 42 * s, 320 * s, 116 * s, fill=(244, 240, 234, 232), stroke="#D4521C", width=2.4 * s, radius=8 * s)
    c.text("42 GW", 208 * s, 84 * s, size=48, color="#D4521C", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("TOTAL DISPATCH TARGET", 208 * s, 132 * s, size=14, color="#1C1D20", role="mono", bold=True, shadow=None, pass_check=True)


film.scene("rule", 4.5, scene_unit_rule)
film.scene("ruler", 4.5, scene_brass_ruler)
film.scene("climb", 4.5, scene_paired_climb)
film.scene("puck", 5.0, scene_final_puck)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
