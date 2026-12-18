"""Sports Telestrator — Corner Trap Tactics (#FFD400 hero ring, #3FD8FF opponents, #FF3B30 uncovered space, rewind tracking bars, 3D pitch flatten to #0C1411)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.edit_doc import draw_telestrator_packaging

STYLE = "telestrator"

film = Film(
    title_hi="कॉर्नर किक चाल · विश्लेषण",
    title_en="CORNER TRAP · TACTICS",
    style=STYLE,
    dur=18.5,
    fps=30,
    still_t=10.8,
)

film.cue(0.4, 4.4, "मैदान की सीधी तस्वीर पर कॉर्नर किक की तेज़ चाल और गोल दिखता है।", "Full-speed play: wingback whips the corner in and forward converts at 67'.")
film.cue(4.8, 9.2, "फ़्रीज़ — पीला घेरा स्ट्राइकर को और लाल चौकोर खाली जगह को घेरता है।", "Freeze frame: yellow ring isolates runner while red box marks empty space.")
film.cue(9.6, 13.8, "रिवाइंड और स्लो-मोशन में गेंद की चमकीली लकीर व स्टॉपवॉच गिनती चलती है।", "Rewind jitters back cleanly — ball comet arc & stopwatch time the strike.")
film.cue(14.2, 18.2, "मैदान की सतह चपटी होकर हरे सामरिक बोर्ड पर शॉट नक़्शा बनाती है।", "Perspective pitch flattens down into a top-down tactical chalkboard map.")

# 120 BPM broadcast stadium groove — DRUMS FREEZE DEAD on freeze windows (4.8..7.2 & 9.6..11.2)!
for i in range(44):
    t0 = i * 0.42
    if (4.8 <= t0 <= 7.2) or (9.6 <= t0 <= 11.2):
        # Closed hi-hat tick only during freeze
        film.hit("bell_tick", at=t0, gain=0.22)
        continue
    film.note(t0, "sub", 43 if i % 4 < 2 else 48, dur=0.32, vel=0.45)
    film.note(t0, "trumpet", [67, 70, 72, 74][i % 4], dur=0.24, vel=0.42, pan=0.18 if i % 2 else -0.18)

film.hit("crowd_cheer", at=3.2, gain=0.58)
film.hit("camera_shutter", at=4.85, gain=0.68)
film.hit("brass_stab", at=4.85, f0=220.0, gain=0.62)
film.hit("telestrator_squeak", at=5.4, gain=0.60)
film.hit("tape_rewind", at=9.5, gain=0.65)
film.hit("telestrator_squeak", at=10.6, pitch=1.15, gain=0.58)
film.hit("whoosh", at=14.3, gain=0.58)


def _draw_pitch_view(c, t_prog: float, freeze_cast: bool = False) -> None:
    s = c.scale
    turf = "#2B4A2F" if freeze_cast else "#2E6F36"
    c.rect(0, 0, c.w, c.h, fill=turf)
    # Perspective penalty box chalk markings
    line_col = "#A8B0A4" if freeze_cast else "#F4F1E8"
    c.polygon([(c.w * 0.14, c.h * 0.24), (c.w * 0.86, c.h * 0.24), (c.w * 0.96, c.h * 0.78), (c.w * 0.04, c.h * 0.78)], stroke=line_col, width=3.0 * s)
    c.polygon([(c.w * 0.34, c.h * 0.24), (c.w * 0.66, c.h * 0.24), (c.w * 0.69, c.h * 0.44), (c.w * 0.31, c.h * 0.44)], stroke=line_col, width=2.4 * s)
    # Penalty goal frame top center
    c.rect(c.w * 0.41, c.h * 0.16, c.w * 0.18, c.h * 0.08, stroke="#FFFFFF", width=3.2 * s)


def scene_live_play(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_pitch_view(c, lt, freeze_cast=False)
    u = eo(seg(lt, 0.3, 3.2))
    # Attacking runners + crossing ball arc into net at 3.2s (score bar flips 1->2!)
    bx = c.w * (0.88 - 0.38 * u)
    by = c.h * (0.72 - 0.50 * u - 0.12 * math.sin(u * math.pi))
    c.circle(c.w * (0.36 + 0.14 * u), c.h * (0.58 - 0.24 * u), 14 * s, fill="#FFD400", stroke="#080C0E", width=2 * s)
    c.circle(bx, by, 8 * s, fill="#FFFFFF", stroke="#080C0E", width=2 * s)
    away = 2 if lt >= 3.2 else 1
    draw_telestrator_packaging(c, "LIVE", 1, away, "67'")


def scene_freeze_trap(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_pitch_view(c, lt, freeze_cast=True)
    # Defenders linked by #3FD8FF cyan line
    d1, d2 = (c.w * 0.40, c.h * 0.38), (c.w * 0.62, c.h * 0.38)
    c.circle(d1[0], d1[1], 14 * s, fill="#3FD8FF")
    c.circle(d2[0], d2[1], 14 * s, fill="#3FD8FF")
    c.line(d1[0], d1[1], d2[0], d2[1], color="#3FD8FF", width=3.2 * s)
    # Uncovered #FF3B30 red space trap patch between defenders
    c.rect(c.w * 0.44, c.h * 0.29, c.w * 0.14, c.h * 0.12, fill=(255, 59, 48, 105), stroke="#FF3B30", width=2.4 * s)
    # Tracked striker ring (#FFD400 ellipse under feet)
    sx, sy = c.w * 0.49, c.h * 0.46
    c.circle(sx, sy, 14 * s, fill="#FFD400")
    c.ellipse(sx, sy + 12 * s, 32 * s, 11 * s, stroke="#FFD400", width=3.0 * s)
    c.rect(c.w * 0.66, c.h * 0.48, 220 * s, 44 * s, fill=(8, 12, 14, 225))
    c.rect(c.w * 0.66, c.h * 0.48, 6 * s, 44 * s, fill="#FF3B30")
    c.text("OPEN POCKET · 3.8 m", c.w * 0.66 + 114 * s, c.h * 0.48 + 22 * s, size=15, color="#F4F1E8", role="mono", bold=True, shadow=None, track_id="tl_gap")
    draw_telestrator_packaging(c, "ANALYSIS", 1, 1, "67'", "04.20s F106")


def scene_rewind_comet(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_pitch_view(c, lt, freeze_cast=True)
    # First 0.6s rewind jitter + 4 tracking bars, then slow-mo comet ball arc + stopwatch!
    if lt < 0.65:
        for bar_i in range(4):
            c.rect(0, c.h * (0.20 + bar_i * 0.18), c.w, 6 * s, fill=(244, 241, 232, 140))
        c.text("REWIND", c.w * 0.5, c.h * 0.42, size=56, color="#F4F1E8", role="en_sans", bold=True, shadow=(0, 0, 0, 220), pass_check=True)
        draw_telestrator_packaging(c, "ANALYSIS", 1, 1, "67'", "REWIND")
        return
    u = eo(seg(lt, 0.7, 3.8))
    c.circle(c.w * 0.40, c.h * 0.36, 13 * s, fill="#3FD8FF")
    c.circle(c.w * 0.62, c.h * 0.35, 13 * s, fill="#3FD8FF")
    c.circle(c.w * 0.50, c.h * 0.30, 13 * s, fill="#FFD400")
    pts = [(c.w * (0.85 - 0.35 * (k / 16.0) * u), c.h * (0.68 - 0.46 * (k / 16.0) * u - 0.10 * math.sin((k / 16.0) * u * math.pi))) for k in range(17)]
    c.polyline(pts, color="#FFD400", width=5.5 * s)
    c.circle(pts[-1][0], pts[-1][1], 9 * s, fill="#FFFFFF", stroke="#FFD400", width=2.4 * s)
    c.circle(c.w * 0.50, c.h * 0.30, 26 * s, stroke="#FF3B30", width=3.0 * s)
    draw_telestrator_packaging(c, "REPLAY", 1, 2, "67'", f"{0.65 + u * 1.42:.2f}s STRK")


def scene_flatten_board(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#0C1411")
    # Faint 60px tactical chalkboard grid
    for gx in range(0, int(c.w), int(60 * s)):
        c.line(gx, 0, gx, c.h, color=(244, 241, 232, 16), width=1.0 * s)
    # Right-side top-down chalk pitch box & 3 shot circles
    bx, by, bw, bh = c.w * 0.46, c.h * 0.18, c.w * 0.44, c.h * 0.58
    c.rect(bx, by, bw, bh, stroke="#F4F1E8", width=2.4 * s)
    c.rect(bx + bw * 0.25, by, bw * 0.50, bh * 0.34, stroke="#F4F1E8", width=2.0 * s)
    c.circle(bx + bw * 0.50, by + bh * 0.22, 12 * s, fill="#FFD400")
    c.circle(bx + bw * 0.38, by + bh * 0.30, 9 * s, fill="#3FD8FF")
    c.line(bx + bw * 0.90, by + bh * 0.80, bx + bw * 0.50, by + bh * 0.22, color="#FFD400", width=3.2 * s)
    # Left tactical data column
    c.text("1.42 s", c.w * 0.24, c.h * 0.32, size=62, color="#FFD400", role="mono", bold=True, shadow=None, track_id="tl_sec")
    c.text("RELEASE WINDOW", c.w * 0.24, c.h * 0.42, size=20, color="#F4F1E8", role="en_sans", bold=True, shadow=None, track_id="tl_rel")
    draw_telestrator_packaging(c, "ANALYSIS", 1, 2, "68'")


film.scene("live", 4.5, scene_live_play)
film.scene("freeze", 4.5, scene_freeze_trap)
film.scene("rewind", 4.5, scene_rewind_comet)
film.scene("board", 5.0, scene_flatten_board)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
