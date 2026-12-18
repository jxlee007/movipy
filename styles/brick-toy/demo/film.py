"""Brick Toy — Harbor Crane on the Desk (12fps stop-motion poses, glossy ABS bricks with studs, walnut desk + blurred ceramic props)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.three_d_mini import draw_brick_desk_world, draw_brick_piece, draw_brick_worker

STYLE = "brick-toy"

film = Film(
    title_hi="ईंट बंदरगाह क्रेन",
    title_en="HARBOR CRANE · BRICK TOY",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "अखरोट की मेज़ पर एक चमकीली लाल ईंट आती है — छोटे कामगार क्रेन की नींव रखते हैं।", "On a walnut desk, one glossy red ABS brick snaps onto the green baseplate.")
film.cue(4.8, 9.2, "टुकड़े चाप में उड़कर क्लिक होते हैं — मेज़ के मग के बगल ऊँची क्रेन खड़ी हो जाती है।", "Bricks fly in on arcs at 12 fps — the yellow gantry rises beside a blurred teacup.")
film.cue(9.6, 13.8, "अरे! भारी क्रेन झुककर गिर जाती है — पर हर बिखरी ईंट अब एक नया हिस्सा है।", "Crash! The tall jib tips over — yet every fallen brick is spare parts for better.")
film.cue(14.2, 18.2, "उन्हीं ईंटों से नोटबुक के पार एक सेतु बनता है — कैमरा पूरे डेस्क का पैमाना दिखाता है।", "Rebuilt into a crisp harbor bridge across the desk notebook in high wide reveal.")

# Playful glockenspiel / marimba / woodblock toy score + dead silence on collapse beat (9.6..10.8)
_mel = [72, 76, 79, 84, 79, 76, 74, 72]
for i in range(44):
    t0 = i * 0.42
    if 9.5 <= t0 <= 10.9:
        continue  # Quiet silence on collapse!
    p = _mel[i % len(_mel)]
    film.note(t0, "marimba", p, dur=0.22, vel=0.50, pan=-0.12 if i % 2 == 0 else 0.12)
    if i % 2 == 0:
        film.note(t0, "woodblock", 60, dur=0.08, vel=0.32)

# Snap clicks at brick placements + crash of clacks on collapse
for tc in (0.6, 1.4, 2.2, 5.1, 5.9, 6.7, 7.5, 11.4, 12.2, 13.0, 14.6, 15.4):
    film.hit("click", at=tc, pitch=0.9 + (tc % 0.3), gain=0.52)
film.hit("clack", at=9.65, pitch=0.85, gain=0.68)
film.hit("clack", at=9.76, pitch=1.12, gain=0.62)
film.hit("clack", at=9.88, pitch=0.72, gain=0.54)
film.hit("ding", at=14.4, gain=0.48)


def scene_macro_brick(c, lt: float, sd: float) -> None:
    fy = draw_brick_desk_world(c, blur_props=True)
    s = c.scale
    t12 = math.floor(lt * 12.0) / 12.0
    snap = eo(seg(t12, 0.3, 1.1))
    by = fy - 24 * s - (1.0 - snap) * 140 * s
    # Red 4x2 starter brick dropping onto center of baseplate
    draw_brick_piece(c, c.w * 0.46, by, 4, 2, "#C91A09", stud_pitch=34)
    if t12 > 1.8:
        b2 = eo(seg(t12, 1.8, 2.6))
        draw_brick_piece(c, c.w * 0.46, fy - 48 * s - (1.0 - b2) * 120 * s, 2, 2, "#F2CD37", stud_pitch=34)
    draw_brick_worker(c, c.w * 0.28, fy, pose=("cheer" if t12 > 2.2 else "reach"))
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("ईंट बंदरगाह क्रेन", c.w * 0.50, c.h * 0.16, size=44, color="#1B2A34", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="bt_hi")
        c.text("HARBOR CRANE · STOP-MOTION 12 FPS", c.w * 0.50, c.h * 0.23, size=20, color="#C91A09", role="en_sans", bold=True, alpha=ta, shadow=None, track_id="bt_en")


def scene_build_tower(c, lt: float, sd: float) -> None:
    fy = draw_brick_desk_world(c, blur_props=True)
    s = c.scale
    t12 = math.floor(lt * 12.0) / 12.0
    # 4-tier crane tower + yellow jib arm flying in at 12fps
    draw_brick_piece(c, c.w * 0.48, fy - 18 * s, 6, 2, "#1B2A34", stud_pitch=28)
    for tier in range(4):
        u = eo(seg(t12, tier * 0.6, tier * 0.6 + 0.45))
        if u > 0.02:
            col = "#C91A09" if tier % 2 == 0 else "#F2F2EE"
            draw_brick_piece(c, c.w * 0.48, fy - (44 + tier * 34) * s - (1.0 - u) * 160 * s, 2, 3, col, stud_pitch=28)
    if t12 > 2.5:
        jib_u = eo(seg(t12, 2.5, 3.2))
        draw_brick_piece(c, c.w * 0.54, fy - 190 * s - (1.0 - jib_u) * 140 * s, 8, 1, "#F2CD37", stud_pitch=26)
        # Translucent amber beacon brick on top!
        draw_brick_piece(c, c.w * 0.48, fy - 208 * s, 1, 1, "#FF9E2C", stud_pitch=24, translucent=True)
    draw_brick_worker(c, c.w * 0.29, fy, pose="cheer")


def scene_collapse(c, lt: float, sd: float) -> None:
    fy = draw_brick_desk_world(c, blur_props=True)
    s = c.scale
    t12 = math.floor(lt * 12.0) / 12.0
    fall_u = eo(seg(t12, 0.1, 0.9))
    # Rigid bricks tumbled with deterministic rigid angles (NO squishing/morphing!)
    shake_x = math.sin(lt * 44.0) * 10 * s * (1.0 - seg(lt, 0.4, 0.8))
    draw_brick_piece(c, c.w * 0.46 + shake_x, fy - 18 * s, 6, 2, "#1B2A34", stud_pitch=28)
    draw_brick_piece(c, c.w * 0.55 + fall_u * 80 * s, fy - 22 * s, 4, 2, "#C91A09", stud_pitch=28, tilt=0.45 * fall_u)
    draw_brick_piece(c, c.w * 0.65 + fall_u * 130 * s, fy - 18 * s, 6, 1, "#F2CD37", stud_pitch=26, tilt=-0.22 * fall_u)
    draw_brick_piece(c, c.w * 0.36 - fall_u * 35 * s, fy - 18 * s, 2, 2, "#0055BF", stud_pitch=28, tilt=-0.38 * fall_u)
    draw_brick_worker(c, c.w * 0.22, fy, pose="stand")


def scene_rebuild_scale(c, lt: float, sd: float) -> None:
    fy = draw_brick_desk_world(c, blur_props=True)
    s = c.scale
    t12 = math.floor(lt * 12.0) / 12.0
    # Rebuilt twin-pier harbor bridge spanning across baseplate
    draw_brick_piece(c, c.w * 0.34, fy - 22 * s, 2, 4, "#0055BF", stud_pitch=28)
    draw_brick_piece(c, c.w * 0.66, fy - 22 * s, 2, 4, "#0055BF", stud_pitch=28)
    u = eo(seg(t12, 0.2, 1.4))
    draw_brick_piece(c, c.w * 0.50, fy - 76 * s - (1.0 - u) * 140 * s, 10, 2, "#C91A09", stud_pitch=28)
    draw_brick_piece(c, c.w * 0.50, fy - 106 * s - (1.0 - u) * 160 * s, 4, 2, "#F2CD37", stud_pitch=28)
    draw_brick_piece(c, c.w * 0.50, fy - 130 * s, 1, 2, "#4CC8FF", stud_pitch=24, translucent=True)
    draw_brick_worker(c, c.w * 0.20, fy, pose="cheer")


film.scene("macro", 4.5, scene_macro_brick)
film.scene("tower", 4.5, scene_build_tower)
film.scene("collapse", 4.5, scene_collapse)
film.scene("rebuild", 5.0, scene_rebuild_scale)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
