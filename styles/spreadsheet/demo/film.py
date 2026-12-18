"""Spreadsheet Film — Hidden Column Paradox (real cell grid, green fx formula bar, conditional-format pixel cells, revealed col D)."""
from __future__ import annotations

from movipy import Film

STYLE = "spreadsheet"

film = Film(
    title_hi="स्प्रेडशीट: छिपा कॉलम",
    title_en="THE HIDDEN COLUMN · SHEET",
    style=STYLE,
    dur=18.5,
    still_t=9.8,
)

film.cue(0.4, 4.4, "स्प्रेडशीट में कुल औसत दिखता है: तरीका B (83%) तरीका A (78%) से आगे!", "Spreadsheet summary says Plan B (83%) beats Plan A (78%).")
film.cue(4.8, 9.2, "फ़ॉर्मूला बार में =QUERY() खुलता है और सभी 120 सेल रंगों में बिछ जाते हैं।", "Conditional formatting fills every data cell green and coral across columns.")
film.cue(9.6, 13.8, "छिपा हुआ कॉलम C खुलते ही सच्चाई पलट जाती है — हर समूह में A आगे है!", "Unhide Column C: Simpson's Paradox flips — Plan A wins every subgroup!")
film.cue(14.2, 18.2, "नीचे 'VERDICT: A' सेल पर हरा बॉर्डर लॉक होता है।", "Selected active cell snaps onto B8 = 'PLAN A WINS' in crisp green.")

_keys = [57, 60, 64, 67, 64, 60, 55, 57]
for i in range(44):
    t0 = i * 0.42
    p = _keys[i % len(_keys)]
    film.note(t0, "keys", p, dur=0.20, vel=0.35, pan=0.15 if i % 2 else -0.15)
    if i % 4 == 0:
        film.note(t0, "sub", p - 24, dur=0.45, vel=0.38)

for t_k in (0.7, 5.1, 9.7, 14.5):
    film.hit("typewriter", at=t_k, gain=0.55)
film.hit("ding", at=15.4, gain=0.48)


def _draw_sheet(c, formula: str, reveal_col: bool, color_map: bool, sel_col: int, sel_row: int) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F8F9FA")
    # Top spreadsheet green header & formula bar
    c.rect(0, 0, c.w, 58 * s, fill="#1D6F42")
    c.text("DATA_1986.XLSX · SHEET 1", c.w * 0.16, 29 * s, size=20, color="#FFFFFF", role="mono", bold=True, shadow=None)
    c.rect(0, 58 * s, c.w, 48 * s, fill="#FFFFFF", stroke="#D0D7DE", width=1.8 * s)
    c.rect(14 * s, 66 * s, 54 * s, 32 * s, fill="#E6F4EA", stroke="#1D6F42", width=1.6 * s)
    c.text("fx", 41 * s, 82 * s, size=20, color="#1D6F42", role="en_serif", bold=True, shadow=None)
    c.text(formula, c.w * 0.36, 82 * s, size=21, color="#1F2328", role="mono", bold=True, shadow=None, pass_check=True)
    # Column headers A..F & cell grid
    gx0, gy0 = c.w * 0.06, 122 * s
    cols = ["A · PLAN", "B · TOTAL", "C · GROUP", "D · SMALL", "E · LARGE", "F · RESULT"]
    cw = (c.w * 0.88) / len(cols)
    rh = 68 * s
    for ci, cname in enumerate(cols):
        cx = gx0 + ci * cw
        if ci == 2 and not reveal_col:
            c.rect(cx, gy0, cw, rh * 0.7, fill="#DCE3E8", stroke="#9AA4B2", width=1.6 * s)
            c.text("HIDDEN", cx + cw * 0.5, gy0 + rh * 0.35, size=15, color="#6E7781", role="mono", bold=True, shadow=None, pass_check=True)
            continue
        c.rect(cx, gy0, cw, rh * 0.7, fill="#EBF0F4", stroke="#C6CDD5", width=1.6 * s)
        c.text(cname, cx + cw * 0.5, gy0 + rh * 0.35, size=16, color="#24292F", role="mono", bold=True, shadow=None, pass_check=True)
    rows = [
        ["PLAN A", "78%", "SPLIT", "93%", "73%", "WIN"],
        ["PLAN B", "83%", "SPLIT", "87%", "69%", "LOSE"],
        ["DELTA", "-5%", "ACTIVE", "+6%", "+4%", "A > B"],
    ]
    for ri, rvals in enumerate(rows):
        for ci, val in enumerate(rvals):
            cx = gx0 + ci * cw
            cy = gy0 + rh * 0.7 + ri * rh
            if ci == 2 and not reveal_col:
                c.rect(cx, cy, cw, rh, fill="#EAEEF2", stroke="#D0D7DE", width=1.4 * s)
                continue
            bg = "#FFFFFF"
            if color_map and ci in (3, 4, 5):
                bg = "#D1F2DB" if ri == 0 or (ri == 2 and val == "A > B") else "#FADBD8"
            c.rect(cx, cy, cw, rh, fill=bg, stroke="#D0D7DE", width=1.5 * s)
            c.text(val, cx + cw * 0.5, cy + rh * 0.5, size=24, color="#1F2328", role="mono", bold=True, shadow=None, pass_check=True)
    # Active selected cell thick green border + corner fill handle!
    sx = gx0 + sel_col * cw
    sy = gy0 + rh * 0.7 + sel_row * rh
    c.rect(sx, sy, cw, rh, stroke="#1D6F42", width=4.5 * s)
    c.rect(sx + cw - 7 * s, sy + rh - 7 * s, 14 * s, 14 * s, fill="#1D6F42", stroke="#FFFFFF", width=1.5 * s)


def scene_total(c, lt: float, sd: float) -> None:
    _draw_sheet(c, "=AVERAGE(B2:B3)  // PLAN B = 83% > 78%", reveal_col=False, color_map=False, sel_col=1, sel_row=1)


def scene_heatmap(c, lt: float, sd: float) -> None:
    _draw_sheet(c, "=COND_FORMAT(D2:E4, PASS_RATE)", reveal_col=False, color_map=(lt > 0.6), sel_col=1, sel_row=2)


def scene_unhide(c, lt: float, sd: float) -> None:
    _draw_sheet(c, "=UNHIDE_COL(C) -> PLAN A WINS ALL!", reveal_col=True, color_map=True, sel_col=2, sel_row=0)


def scene_verdict(c, lt: float, sd: float) -> None:
    _draw_sheet(c, "=VERDICT(F2:F4) => PLAN A WINS EVERY GROUP", reveal_col=True, color_map=True, sel_col=5, sel_row=2)


film.scene("total", 4.5, scene_total)
film.scene("heatmap", 4.5, scene_heatmap)
film.scene("unhide", 4.5, scene_unhide)
film.scene("verdict", 5.0, scene_verdict)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
