"""Mascot Screencast (living-screencast) — Pixel Helper in Floating IDE (desktop wallpaper, window UI, edge-walking sprite)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg

STYLE = "living-screencast"

film = Film(
    title_hi="कोड एडिटर में पिक्सेल साथी",
    title_en="MASCOT SCREENCAST · 01",
    style=STYLE,
    dur=18.5,
    still_t=9.8,
)

film.cue(0.4, 4.4, "डेस्कटॉप वॉलपेपर पर फ्लोटिंग विंडो — छोटा पिक्सेल साथी बाहर आता है।", "Floating OS window over wallpaper — pixel mascot steps onto the tab bar.")
film.cue(4.8, 9.2, "कोड लाइन के ऊपरी किनारे पर चलकर वह नई कमांड टाइप करता है।", "Walking strictly along UI top edges, it checks off three live tasks.")
film.cue(9.6, 13.8, "कर्सर बटन दबाता है — दाएँ पैनल में हरे चेक के साथ बिल्ड पास!", "Auto-cursor clicks RUN — green checkmarks cascade down the right pane.")
film.cue(14.2, 18.2, "सारे टेस्ट सफल — पिक्सेल साथी शीर्षक बार पर आराम से बैठता है।", "All tests pass — the pixel mascot celebrates atop the clean status bar.")

_keys = [60, 64, 67, 72, 67, 64, 62, 60]
for i in range(44):
    t0 = i * 0.42
    p = _keys[i % len(_keys)]
    film.note(t0, "celesta", p, dur=0.24, vel=0.36, pan=0.2)
    if i % 4 == 0:
        film.note(t0, "bass", p - 24, dur=0.45, vel=0.42)

for tc in (5.1, 6.4, 7.8, 9.8):
    film.hit("key_clack", at=tc, gain=0.52)
film.hit("coin_pickup", at=14.6, gain=0.50)


def _draw_pixel_mascot(c, x: float, foot_y: float, hop: float = 0.0) -> None:
    s = c.scale
    ps = 6.5 * s
    fy = foot_y - hop
    # Coral square pixel sprite sitting squarely on UI top edges
    c.rect(x - 3 * ps, fy - 7 * ps, 6 * ps, 5 * ps, fill="#E87250")
    c.rect(x - 2 * ps, fy - 2 * ps, 1.5 * ps, 2 * ps, fill="#C45435")
    c.rect(x + 0.5 * ps, fy - 2 * ps, 1.5 * ps, 2 * ps, fill="#C45435")
    c.rect(x - 1.5 * ps, fy - 5.5 * ps, ps, 1.5 * ps, fill="#111111")
    c.rect(x + 0.8 * ps, fy - 5.5 * ps, ps, 1.5 * ps, fill="#111111")


def _draw_os_window(c, mascot_x: float, mascot_y: float, checked: int, run_active: bool, chapter: str, cur_x: float, cur_y: float) -> None:
    s = c.scale
    # OS teal-navy wallpaper backdrop
    c.rect(0, 0, c.w, c.h, fill="#112233")
    c.circle(c.w * 0.25, c.h * 0.30, 380 * s, fill=(38, 128, 145, 55))
    c.circle(c.w * 0.78, c.h * 0.65, 420 * s, fill=(84, 62, 168, 45))
    # Floating rounded macOS-style IDE window
    wx, wy, ww, wh = c.w * 0.12, c.h * 0.11, c.w * 0.76, c.h * 0.64
    c.rect(wx + 8 * s, wy + 12 * s, ww, wh, fill=(6, 10, 18, 145), radius=14 * s)
    c.rect(wx, wy, ww, wh, fill="#181C26", stroke="#384158", width=2.5 * s, radius=14 * s)
    # Title bar + traffic lights + chapter pill
    c.rect(wx, wy, ww, 52 * s, fill="#202533", radius=14 * s)
    for k, col in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
        c.circle(wx + (28 + k * 22) * s, wy + 26 * s, 7 * s, fill=col)
    c.rect(wx + ww - 165 * s, wy + 10 * s, 142 * s, 32 * s, fill="#2D374D", radius=8 * s)
    c.text(chapter, wx + ww - 94 * s, wy + 26 * s, size=16, color="#84D2FF", role="mono", bold=True, shadow=None, pass_check=True)
    # Left code rows + right RUN card
    for r in range(3):
        ry = wy + 110 * s + r * 92 * s
        c.rect(wx + 42 * s, ry, ww * 0.44, 62 * s, fill="#222836", stroke="#343D52", width=1.8 * s, radius=8 * s)
        ok = r < checked
        c.circle(wx + 74 * s, ry + 31 * s, 12 * s, fill="#27C93F" if ok else "#3D475E")
        c.text(f"TASK 0{r + 1} · BUILD", wx + 225 * s, ry + 31 * s, size=19, color="#E4E9F2", role="mono", bold=True, shadow=None, pass_check=True)
    # Right RUN button panel
    bx, by, bw, bh = wx + ww * 0.56, wy + 110 * s, ww * 0.36, 76 * s
    c.rect(bx, by, bw, bh, fill="#2D7EF7" if run_active else "#28334D", stroke="#62A5FF", width=2.2 * s, radius=10 * s)
    c.text("RUN TESTS", bx + bw * 0.5, by + bh * 0.5, size=24, color="#FFFFFF", role="en_sans", bold=True, shadow=None, pass_check=True)
    # Pixel mascot standing squarely on the UI element top edge!
    _draw_pixel_mascot(c, mascot_x, mascot_y, hop=abs(math.sin(c.w * 0.0)) * 0)
    # Cursor arrow
    c.polygon([(cur_x, cur_y), (cur_x, cur_y + 24 * s), (cur_x + 17 * s, cur_y + 17 * s)], fill="#FFFFFF", stroke="#111111", width=2 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_os_window(c, mascot_x=c.w * 0.24, mascot_y=c.h * 0.11 + 110 * s, checked=1, run_active=False, chapter="01 · INIT", cur_x=c.w * 0.44, cur_y=c.h * 0.48)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.52, c.h * 0.44, c.w * 0.31, 108 * s, fill=(20, 23, 32, int(238 * ta)), stroke=(132, 210, 255, int(230 * ta)), width=2 * s, radius=10 * s)
    c.text("कोड एडिटर साथी", c.w * 0.675, c.h * 0.478, size=34, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="ls_hi")
    c.text("MASCOT SCREENCAST", c.w * 0.675, c.h * 0.524, size=18, color="#84D2FF", role="mono", bold=True, alpha=ta, shadow=None, track_id="ls_en")


def scene_walk(c, lt: float, sd: float) -> None:
    s = c.scale
    mx = c.w * (0.24 + 0.14 * (lt / sd))
    my = c.h * 0.11 + 110 * s - abs(math.sin(lt * 8.0)) * 12 * s
    _draw_os_window(c, mascot_x=mx, mascot_y=my, checked=2, run_active=False, chapter="02 · CHECK", cur_x=c.w * 0.50, cur_y=c.h * 0.36)


def scene_run(c, lt: float, sd: float) -> None:
    s = c.scale
    mx = c.w * 0.64
    my = c.h * 0.11 + 110 * s - abs(math.sin(lt * 10.0)) * 16 * s
    _draw_os_window(c, mascot_x=mx, mascot_y=my, checked=3, run_active=True, chapter="03 · PASS", cur_x=c.w * 0.66, cur_y=c.h * 0.28)


def scene_celebrate(c, lt: float, sd: float) -> None:
    s = c.scale
    my = c.h * 0.11 - abs(math.sin(lt * 9.0)) * 18 * s
    _draw_os_window(c, mascot_x=c.w * 0.46, mascot_y=my, checked=3, run_active=True, chapter="04 · DONE", cur_x=c.w * 0.72, cur_y=c.h * 0.36)


film.scene("open", 4.5, scene_open)
film.scene("walk", 4.5, scene_walk)
film.scene("run", 4.5, scene_run)
film.scene("celebrate", 5.0, scene_celebrate)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
