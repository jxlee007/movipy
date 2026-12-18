"""Dark Tech Keynote — FocusGrid Reveal (near-black stage, hairline snap grid, lone giant stat, cursor choreography)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.diagrams_screens import draw_dark_keynote_stage

STYLE = "dark-keynote"

film = Film(
    title_hi="फोकसग्रिड · नया वर्कस्पेस",
    title_en="FOCUSGRID · KEYNOTE",
    style=STYLE,
    dur=18.5,
    still_t=9.6,
)

film.cue(0.4, 4.4, "गहरे मंच पर एक साफ़ प्रकाश रेखा — बिखरे विंडो कर्सर का इंतज़ार करते हैं।", "Near-black keynote stage — scattered UI cards wait for one cursor beat.")
film.cue(4.8, 9.2, "एक क्लिक पर हर कार्ड हेयरलाइन ग्रिड पर सटीक बैठ जाता है।", "One click: every loose floating window snaps onto the architectural grid.")
film.cue(9.6, 13.8, "अकेला विशाल आँकड़ा चमकता है — 0.4 मिलीसेकंड प्रतिक्रिया समय।", "The lone giant keynote metric drops in: 0.4 ms grid snap latency.")
film.cue(14.2, 18.2, "सब कुछ डिजिटल सन्नाटे में थमता है — शुद्ध न्यूनतम डिज़ाइन।", "Precision freeze in digital silence — clean dark-mode completion.")

_keys = [48, 55, 60, 62, 60, 55, 52, 48]
for i in range(44):
    t0 = i * 0.42
    if 14.0 <= t0 <= 15.6:
        continue  # Keynote crisp digital silence beat
    p = _keys[i % len(_keys)]
    film.note(t0, "pad", p, dur=0.75, vel=0.35)
    if i % 2 == 0:
        film.note(t0, "celesta", p + 24, dur=0.28, vel=0.30, pan=0.2)

film.hit("hud_lock", at=5.0, gain=0.52)
film.hit("key_clack", at=9.7, gain=0.56)
film.hit("ding", at=15.8, gain=0.45)


def _draw_ui_cards(c, snap_u: float, show_cursor: bool, cur_x: float, cur_y: float) -> None:
    s = c.scale
    # 4 UI cards flying from messy tilt offsets cleanly into 2x2 grid
    targets = [
        (c.w * 0.14, c.h * 0.16, c.w * 0.34, c.h * 0.27, "INBOX · 0", "#4DA6FF", -90 * s, -40 * s),
        (c.w * 0.52, c.h * 0.16, c.w * 0.34, c.h * 0.27, "NOTES · 3", "#64E3B1", 110 * s, -60 * s),
        (c.w * 0.14, c.h * 0.47, c.w * 0.34, c.h * 0.27, "TASKS · 4", "#A78BFA", -70 * s, 50 * s),
        (c.w * 0.52, c.h * 0.47, c.w * 0.34, c.h * 0.27, "QUEUE · 1", "#4DA6FF", 95 * s, 45 * s),
    ]
    for tx, ty, tw, th, label, col, ox, oy in targets:
        px = tx + ox * (1.0 - snap_u)
        py = ty + oy * (1.0 - snap_u)
        c.rect(px, py, tw, th, fill=(19, 23, 33, 235), stroke=parse_color(col, 0.45 + 0.55 * snap_u), width=2.0 * s, radius=14 * s)
        c.rect(px + 22 * s, py + 24 * s, 14 * s, 14 * s, fill=col, radius=7 * s)
        c.text(label, px + 115 * s, py + 31 * s, size=19, color="#DCE4F2", role="mono", bold=True, shadow=None, pass_check=True)
        c.rect(px + 22 * s, py + 66 * s, tw - 44 * s, 10 * s, fill="#222938", radius=5 * s)
        c.rect(px + 22 * s, py + 92 * s, (tw - 44 * s) * 0.65, 10 * s, fill="#222938", radius=5 * s)
    if show_cursor:
        c.polygon([(cur_x, cur_y), (cur_x, cur_y + 26 * s), (cur_x + 18 * s, cur_y + 18 * s)], fill="#FFFFFF", stroke="#090B10", width=2 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_dark_keynote_stage(c, "#4DA6FF", 0.62)
    _draw_ui_cards(c, snap_u=0.0, show_cursor=True, cur_x=c.w * 0.48, cur_y=c.h * 0.44)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.28, c.h * 0.36, c.w * 0.44, 130 * s, fill=(9, 11, 16, int(235 * ta)), stroke=(77, 166, 255, int(220 * ta)), width=2.2 * s, radius=14 * s)
    c.text("फोकस ग्रिड", c.w * 0.50, c.h * 0.405, size=40, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="dk_hi")
    c.text("FOCUSGRID · PRECISION UI", c.w * 0.50, c.h * 0.462, size=20, color="#4DA6FF", role="mono", bold=True, alpha=ta, shadow=None, track_id="dk_en")


def scene_snap(c, lt: float, sd: float) -> None:
    draw_dark_keynote_stage(c, "#4DA6FF", 0.50)
    u = eo(seg(lt, 0.2, 1.4))
    _draw_ui_cards(c, snap_u=u, show_cursor=True, cur_x=c.w * 0.50, cur_y=c.h * 0.44)


def scene_metric(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_dark_keynote_stage(c, "#4DA6FF", 0.50)
    u = eo(seg(lt, 0.0, 0.45))
    c.text("0.4 ms", c.w * 0.50, c.h * 0.37, size=144, color="#FFFFFF", role="en_sans", bold=True, alpha=u, shadow=None, pass_check=True)
    c.text("GRID SNAP LATENCY", c.w * 0.50, c.h * 0.52, size=26, color="#4DA6FF", role="mono", bold=True, alpha=u, shadow=None, track_id="dk_lat")
    c.rect(c.w * 0.32, c.h * 0.58, c.w * 0.36 * u, 3.0 * s, fill="#4DA6FF")


def scene_clean(c, lt: float, sd: float) -> None:
    draw_dark_keynote_stage(c, "#64E3B1", 0.50)
    _draw_ui_cards(c, snap_u=1.0, show_cursor=False, cur_x=0, cur_y=0)


film.scene("open", 4.5, scene_open)
film.scene("snap", 4.5, scene_snap)
film.scene("metric", 4.5, scene_metric)
film.scene("clean", 5.0, scene_clean)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
