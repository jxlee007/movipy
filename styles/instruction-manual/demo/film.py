"""Instruction Manual Art — Build KUB-01 Bookcase (off-white flat-pack paper sheet, isometric parts box, faceless helpers, DO/DON'T)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_iso_prism

STYLE = "instruction-manual"

film = Film(
    title_hi="KUB-01 असेंबली मैनुअल",
    title_en="KUB-01 · ASSEMBLY SHEET",
    style=STYLE,
    dur=18.5,
    still_t=9.6,
)

film.cue(0.4, 4.4, "कागज़ की शीट पर पुर्ज़ों की गिनती और 45° आइसोमेट्रिक खाका।", "Printed assembly sheet — flat white parts boxes with black line art.")
film.cue(4.8, 9.2, "कदम 1: दो व्यक्ति साइड पैनल उठाकर डॉवल से जोड़ते हैं।", "Step 1: Two faceless builders lift side walls onto wooden dowels.")
film.cue(9.6, 13.8, "कदम 2: सही और गलत बॉक्स बताता है — कील तिरछी न ठोकें!", "Step 2: DO vs DON'T comparison warns against skewed cam locks.")
film.cue(14.2, 18.2, "कदम 3: अंतिम शेल्फ बैठता है और 'CLICK' निशान पूरा होता है।", "Step 3: Top shelf drops in with a crisp double-arrow CLICK.")

_plucks = [55, 60, 62, 67, 62, 60, 57, 55]
for i in range(44):
    t0 = i * 0.42
    p = _plucks[i % len(_plucks)]
    film.note(t0, "woodwind", p + 12, dur=0.22, vel=0.35, pan=-0.2)
    film.note(t0, "kalimba", p, dur=0.20, vel=0.35, pan=0.2)

for t_s in (4.9, 9.8, 14.8):
    film.hit("woodblock", at=t_s, gain=0.55)
film.hit("click", at=15.6, gain=0.60)


def _draw_faceless_builder(c, cx: float, fy: float, arm_lift: float = 0.0) -> None:
    s = c.scale
    ink = "#1C1C1C"
    # Clean flat manual silhouette in grey/white line art
    c.rect(cx - 18 * s, fy - 76 * s, 36 * s, 54 * s, fill="#E2E0D8", stroke=ink, width=2.4 * s, radius=6 * s)
    c.circle(cx, fy - 96 * s, 18 * s, fill="#FAF8F2", stroke=ink, width=2.4 * s)
    c.line(cx - 10 * s, fy - 22 * s, cx - 12 * s, fy, color=ink, width=3.2 * s)
    c.line(cx + 10 * s, fy - 22 * s, cx + 12 * s, fy, color=ink, width=3.2 * s)
    c.polyline([(cx + 16 * s, fy - 62 * s), (cx + 46 * s, fy - 62 * s - arm_lift)], color=ink, width=3.0 * s)


def _draw_step_badge(c, x: float, y: float, num: str) -> None:
    s = c.scale
    c.circle(x, y, 26 * s, fill="#1C1C1C")
    c.text(num, x, y, size=26, color="#FAF8F2", role="en_sans", bold=True, shadow=None, pass_check=True)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6F4EC")
    # Printed parts box top right
    c.rect(c.w * 0.56, c.h * 0.16, c.w * 0.34, c.h * 0.52, fill="#FAF8F2", stroke="#1C1C1C", width=2.6 * s)
    c.text("PARTS CHECKLIST", c.w * 0.73, c.h * 0.21, size=20, color="#1C1C1C", role="mono", bold=True, shadow=None)
    for k in range(3):
        draw_iso_prism(c, c.w * 0.68, c.h * (0.31 + k * 0.13), 48 * s, 32 * s, 12 * s, top_col="#FFFFFF", left_col="#DCD9CE", right_col="#B8B4A8", stroke="#1C1C1C", width=2.0 * s)
        c.text(f"{k + 2}x", c.w * 0.81, c.h * (0.32 + k * 0.13), size=22, color="#1C1C1C", role="mono", bold=True, shadow=None)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.08, c.h * 0.18, c.w * 0.42, 114 * s, fill=(250, 248, 242, int(245 * ta)), stroke=(28, 28, 28, int(255 * ta)), width=2.6 * s)
    c.text("KUB-01 असेंबली मैनुअल", c.w * 0.29, c.h * 0.222, size=34, color="#1C1C1C", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="im_hi")
    c.text("BOOKCASE MANUAL · STEP 01", c.w * 0.29, c.h * 0.272, size=18, color="#4A4A46", role="mono", bold=True, alpha=ta, shadow=None, track_id="im_en")


def scene_lift(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6F4EC")
    _draw_step_badge(c, c.w * 0.14, c.h * 0.16, "1")
    fy = c.h * 0.68
    lift = eo(seg(lt, 0.2, 1.5)) * 28 * s
    _draw_faceless_builder(c, c.w * 0.30, fy, arm_lift=lift)
    draw_iso_prism(c, c.w * 0.56, fy - 76 * s - lift * 0.4, 98 * s, 68 * s, 14 * s, top_col="#FFFFFF", left_col="#DCD9CE", right_col="#B8B4A8", stroke="#1C1C1C", width=2.4 * s)
    draw_iso_prism(c, c.w * 0.56, fy - 24 * s, 98 * s, 68 * s, 14 * s, top_col="#FFFFFF", left_col="#DCD9CE", right_col="#B8B4A8", stroke="#1C1C1C", width=2.4 * s)


def scene_dodont(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6F4EC")
    _draw_step_badge(c, c.w * 0.14, c.h * 0.16, "2")
    # Two comparison boxes: DO (left) vs DON'T (right)
    c.rect(c.w * 0.18, c.h * 0.22, c.w * 0.29, c.h * 0.48, fill="#FAF8F2", stroke="#1C1C1C", width=2.8 * s)
    c.circle(c.w * 0.23, c.h * 0.28, 24 * s, fill="#2FA87A")
    c.text("OK", c.w * 0.23, c.h * 0.28, size=18, color="#FFFFFF", role="en_sans", bold=True, shadow=None)
    draw_iso_prism(c, c.w * 0.325, c.h * 0.44, 62 * s, 44 * s, 46 * s, top_col="#FFFFFF", left_col="#E0DDD4", right_col="#B8B4A8", stroke="#1C1C1C", width=2.2 * s)
    c.rect(c.w * 0.53, c.h * 0.22, c.w * 0.29, c.h * 0.48, fill="#FAF8F2", stroke="#1C1C1C", width=2.8 * s)
    c.circle(c.w * 0.58, c.h * 0.28, 24 * s, fill="#D92626")
    c.text("X", c.w * 0.58, c.h * 0.28, size=20, color="#FFFFFF", role="en_sans", bold=True, shadow=None)
    draw_iso_prism(c, c.w * 0.675, c.h * 0.48, 62 * s, 44 * s, 46 * s, top_col="#FFFFFF", left_col="#E0DDD4", right_col="#B8B4A8", stroke="#D92626", width=2.2 * s)


def scene_click(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F6F4EC")
    _draw_step_badge(c, c.w * 0.14, c.h * 0.16, "3")
    cx, cy = c.w * 0.50, c.h * 0.46
    draw_iso_prism(c, cx, cy - 42 * s, 110 * s, 74 * s, 94 * s, top_col="#FFFFFF", left_col="#DFDCD2", right_col="#B8B4A8", stroke="#1C1C1C", width=2.6 * s)
    c.text("CLICK!", cx + 165 * s, cy - 64 * s, size=34, color="#1C1C1C", role="en_sans", bold=True, shadow=None, pass_check=True)


film.scene("open", 4.5, scene_open)
film.scene("lift", 4.5, scene_lift)
film.scene("dodont", 4.5, scene_dodont)
film.scene("click", 5.0, scene_click)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
