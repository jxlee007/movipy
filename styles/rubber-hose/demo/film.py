"""1930s Rubber Hose Cartoon — The Jazz Kettle & Sugar Cube (4:3 worn print, pie-eyes, white gloves, breathing room)."""
from __future__ import annotations

import math

from movipy import Film, eo, fx, seg
from movipy.engines.cartoons_games import draw_43_gate, draw_pie_eye, draw_rubber_hose_limb

STYLE = "rubber-hose"

film = Film(
    title_hi="रबर-होज़ केतली",
    title_en="THE JAZZ KETTLE",
    style=STYLE,
    dur=18.5,
    still_t=10.8,
)

film.cue(0.4, 4.4, "सुबह की रसोई — हर प्याला और घड़ी संगीत पर नाचते हैं।", "Morning diner — every cup and clock bounces to jazz.")
film.cue(4.8, 9.2, "चीनी का टुकड़ा कूदकर काउंटर पर भाग निकला!", "A runaway sugar cube leaps across the counter!")
film.cue(9.6, 13.8, "रबर-होज़ हाथ खिंचकर नाली के पास से उसे पकड़ लेता है।", "A stretching rubber-hose arm scoops it clear of the drain.")
film.cue(14.2, 18.2, "चुटकी भर मिठास मिलते ही पूरी रसोई झूम उठती है।", "Sweetened at last — the entire kitchen swings in sync.")

# 1930s walking upright-bass & hot brass ragtime score
_bass_walk = [40, 44, 47, 49, 47, 44, 45, 49, 52, 49, 47, 45, 40, 47, 44, 40]
for i in range(42):
    bt = i * 0.42
    if bt >= 13.4 and bt < 14.3:
        continue  # brief silence beat right before sugar hops in
    film.note(bt, "upright_bass", _bass_walk[i % len(_bass_walk)], dur=0.34, vel=0.58)
    if i % 2 == 0:
        film.note(bt + 0.14, "brass", _bass_walk[i % len(_bass_walk)] + 24, dur=0.18, vel=0.45, pan=0.25)
    if i % 4 == 1:
        film.note(bt, "banjo", 64 + (i % 5) * 2, dur=0.20, vel=0.36, pan=-0.28)

for t_hit in (0.4, 4.9, 6.2, 7.6):
    film.hit("spring_boing", at=t_hit, gain=0.48)
film.hit("brass_stab", at=9.9, gain=0.55)
film.hit("pop", at=14.4, gain=0.65)
film.hit("brass_stab", at=15.0, gain=0.60)
film.hit("crowd_cheer", at=16.5, gain=0.38)


def _draw_kettle_hero(c, cx: float, cy: float, sc: float, beat: float, arm_reach_x: float = 0.0, arm_reach_y: float = 0.0, happy: bool = False) -> None:
    s = c.scale * sc
    ink = "#12110E"
    cream = "#ECE6D4"
    sq = 1.0 + 0.08 * math.sin(beat * math.tau)
    st = 1.0 / sq
    rx = 58 * s * sq
    ry = 52 * s * st
    # Legs & big oval shoes
    foot_bounce = abs(math.sin(beat * math.pi)) * 12 * s
    draw_rubber_hose_limb(c, cx - 22 * s, cy + ry * 0.72, cx - 34 * s, cy + ry + 34 * s - foot_bounce * 0.5, 6 * s, 9 * s, ink=ink, glove=False)
    draw_rubber_hose_limb(c, cx + 22 * s, cy + ry * 0.72, cx + 36 * s, cy + ry + 34 * s - foot_bounce, -4 * s, 9 * s, ink=ink, glove=False)
    c.ellipse(cx - 42 * s, cy + ry + 36 * s - foot_bounce * 0.5, 22 * s, 11 * s, fill=ink)
    c.ellipse(cx + 42 * s, cy + ry + 36 * s - foot_bounce, 22 * s, 11 * s, fill=ink)
    # Kettle handle & spout (whole object IS the character)
    c.arc(cx, cy - ry * 0.65, 44 * s, 185, 355, color=ink, width=9 * s)
    c.polygon([(cx - rx * 0.85, cy - 10 * s), (cx - rx * 1.32, cy - 34 * s), (cx - rx * 1.24, cy - 14 * s), (cx - rx * 0.78, cy + 8 * s)], fill="#C7C0AE", stroke=ink, width=4.5 * s)
    # Body with hard form shadow on right side
    c.ellipse(cx, cy, rx, ry, fill="#DCD5C2", stroke=ink, width=5.5 * s)
    c.arc(cx, cy, rx * 0.82, -55, 65, color="#9D9685", width=12 * s)
    c.ellipse(cx, cy - ry * 0.88, 22 * s, 9 * s, fill="#B8B09E", stroke=ink, width=4.0 * s)
    c.circle(cx, cy - ry - 9 * s, 7 * s, fill=ink)
    # Pie-cut eyes
    draw_pie_eye(c, cx - 18 * s, cy - 10 * s, 12 * s, 17 * s, -35, ink=ink, bg=cream)
    draw_pie_eye(c, cx + 16 * s, cy - 10 * s, 12 * s, 17 * s, -35, ink=ink, bg=cream)
    if happy:
        c.arc(cx, cy + 12 * s, 20 * s, 10, 170, color=ink, width=4.5 * s)
    else:
        c.ellipse(cx, cy + 18 * s, 12 * s, 8 * s, fill=ink)
    # Rubber hose arms with white 4-finger gloves
    draw_rubber_hose_limb(c, cx - rx * 0.82, cy + 6 * s, cx - rx * 1.35, cy + 28 * s + math.sin(beat * 6) * 8 * s, 14 * s, 9.5 * s, ink=ink, glove=True)
    tx = cx + rx * 1.38 if arm_reach_x == 0 else arm_reach_x
    ty = cy + 20 * s + math.cos(beat * 6) * 8 * s if arm_reach_y == 0 else arm_reach_y
    sag_y = -18 * s if arm_reach_x == 0 else -72 * s
    draw_rubber_hose_limb(c, cx + rx * 0.82, cy + 6 * s, tx, ty, sag_y, 9.5 * s, ink=ink, glove=True)


def _draw_diner_bg(c, beat: float, sway_amp: float = 0.0) -> float:
    s = c.scale
    gx, _, gw, _ = c.w * 0.125, 0.0, c.w * 0.75, c.h
    sway = math.sin(beat * math.tau) * sway_amp * s
    c.rect(0, 0, c.w, c.h, fill="#D6D0BE")
    # Soft watercolour grey wainscot + wallpaper stripes
    for i in range(9):
        wx = gx + i * (gw / 8.5) + sway * 0.4
        c.rect(wx, 0, gw / 17.0, c.h * 0.65, fill="#CCC5B2")
    # Breathing wall clock top right inside gate
    clk_x = gx + gw * 0.82 + sway
    clk_y = c.h * 0.22 + abs(math.sin(beat * math.pi)) * 8 * s
    c.circle(clk_x, clk_y, 54 * s, fill="#ECE6D4", stroke="#12110E", width=5 * s)
    draw_pie_eye(c, clk_x - 16 * s, clk_y - 10 * s, 8 * s, 12 * s, -40)
    draw_pie_eye(c, clk_x + 16 * s, clk_y - 10 * s, 8 * s, 12 * s, -40)
    c.arc(clk_x, clk_y + 10 * s, 18 * s, 15, 165, color="#12110E", width=3.5 * s)
    # Countertop horizon
    fy = c.h * 0.66
    c.rect(0, fy, c.w, c.h - fy, fill="#B0A894")
    c.line(0, fy, c.w, fy, color="#12110E", width=6 * s)
    # Breathing salt & pepper shaker duo on left
    for idx, sx in enumerate((gx + gw * 0.14, gx + gw * 0.21)):
        bounce = abs(math.sin(beat * math.pi + idx * 0.8)) * 10 * s
        c.rect(sx - 18 * s, fy - 62 * s - bounce, 36 * s, 62 * s, fill="#ECE6D4" if idx == 0 else "#4A4740", stroke="#12110E", width=4 * s, radius=10 * s)
        draw_pie_eye(c, sx, fy - 34 * s - bounce, 5.5 * s, 8.5 * s, -30)
    return fy


def _draw_sugar_cube(c, x: float, y: float, rot_phase: float = 0.0) -> None:
    s = c.scale
    wob = math.sin(rot_phase) * 6 * s
    c.polygon([(x - 18 * s, y - 16 * s + wob), (x + 18 * s, y - 18 * s - wob), (x + 20 * s, y + 16 * s - wob), (x - 16 * s, y + 18 * s + wob)], fill="#FAF6EB", stroke="#12110E", width=4.0 * s)
    draw_pie_eye(c, x - 6 * s, y - 2 * s, 4 * s, 6 * s, -35)
    draw_pie_eye(c, x + 7 * s, y - 2 * s, 4 * s, 6 * s, -35)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    beat = lt * 2.2
    fy = _draw_diner_bg(c, beat, sway_amp=8.0)
    _draw_kettle_hero(c, c.w * 0.44, fy - 92 * s, 1.05, beat)
    _draw_sugar_cube(c, c.w * 0.62, fy - 24 * s - abs(math.sin(lt * 7)) * 32 * s, lt * 6)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.24, c.h * 0.11, c.w * 0.52, 128 * s, fill=(18, 17, 14, int(235 * ta)), stroke=(236, 230, 212, int(255 * ta)), width=3 * s, radius=8 * s)
    c.text("रबर-होज़ केतली", c.w * 0.5, c.h * 0.155, size=48, color="#F3EBD8", role="hi_serif", bold=True, alpha=ta, track_id="rh_t_hi")
    c.text("THE JAZZ KETTLE · 1931", c.w * 0.5, c.h * 0.215, size=24, color="#CFC6B0", role="en_serif", alpha=ta, track_id="rh_t_en")
    draw_43_gate(c, lt)


def scene_chase(c, lt: float, sd: float) -> None:
    s = c.scale
    beat = (lt + sd) * 2.3
    fy = _draw_diner_bg(c, beat, sway_amp=10.0)
    u = lt / sd
    kx = c.w * (0.28 + 0.28 * u)
    sx = c.w * (0.48 + 0.28 * u)
    _draw_kettle_hero(c, kx, fy - 86 * s, 0.98, beat)
    _draw_sugar_cube(c, sx, fy - 24 * s - abs(math.sin(lt * 9.5)) * 56 * s, lt * 9)
    draw_43_gate(c, lt + 4.5)


def scene_stretch(c, lt: float, sd: float) -> None:
    s = c.scale
    beat = lt * 2.0
    fy = _draw_diner_bg(c, beat, sway_amp=4.0)
    # Sink drain on right
    drain_x = c.w * 0.72
    c.ellipse(drain_x, fy + 8 * s, 46 * s, 16 * s, fill="#1E1C18", stroke="#12110E", width=4 * s)
    u = eo(seg(lt, 0.15, 0.70))
    sugar_x = drain_x - 24 * s * eo(seg(lt, 0.65, 1.0))
    sugar_y = fy - 18 * s - 68 * s * math.sin(seg(lt, 0.60, 1.0) * math.pi)
    kx = c.w * 0.34
    ky = fy - 86 * s
    arm_tx = kx + (sugar_x - kx) * u
    arm_ty = ky + (sugar_y - ky) * u
    _draw_kettle_hero(c, kx, ky, 1.05, beat, arm_reach_x=arm_tx, arm_reach_y=arm_ty, happy=(lt > sd * 0.65))
    _draw_sugar_cube(c, sugar_x, sugar_y, lt * 5)
    draw_43_gate(c, lt + 9.0)


def scene_dance(c, lt: float, sd: float) -> None:
    s = c.scale
    beat = lt * 2.6
    fy = _draw_diner_bg(c, beat, sway_amp=22.0)
    _draw_kettle_hero(c, c.w * 0.50, fy - 96 * s - abs(math.sin(beat * math.pi)) * 22 * s, 1.12, beat, happy=True)
    # Musical notes floating cleanly inside 4:3 frame
    for i in range(4):
        nx = c.w * (0.28 + i * 0.14)
        ny = c.h * 0.30 + math.sin(lt * 5 + i) * 18 * s
        c.circle(nx, ny, 9 * s, fill="#12110E")
        c.line(nx + 7 * s, ny, nx + 7 * s, ny - 28 * s, color="#12110E", width=3.5 * s)
        c.line(nx + 7 * s, ny - 28 * s, nx + 20 * s, ny - 23 * s, color="#12110E", width=4.5 * s)
    draw_43_gate(c, lt + 13.5)
    fx.post_pass(c, "vignette")


film.scene("open", 4.5, scene_open)
film.scene("chase", 4.5, scene_chase)
film.scene("stretch", 4.5, scene_stretch)
film.scene("dance", 5.0, scene_dance)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
