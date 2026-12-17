"""Angular Ninja Toon (एंगुलर निंजा टून) — 15s Action Vector Demo."""
from movipy import Film, cam, fx, ui, clamp, lerp, seg

STYLE, DUR = "angular-ninja-toon", 15.0
SLATE, STEEL, INK, CRIMSON, ACID, WHITE = "#1A1D26", "#2B3040", "#0B0C10", "#E62038", "#7CFF3A", "#F7F9FC"

film = Film(title_hi="छाया की रफ़्तार", title_en="Speed of Shadow", style=STYLE, dur=DUR)
film.cue(0.3, 3.9, "छत की छाया में सधी नज़र।", "Steady gaze across the night skyline.")
film.cue(4.2, 8.8, "बिजली सी तेज़ छलांग और हरा धुआं।", "Diagonal dash into an acid-green smoke wipe.")
film.cue(9.3, 14.7, "छाया की गति, फौलादी प्रहार।", "Speed of shadow, strike of steel.")

for i, p in enumerate(("E2", "E2", "G2", "A2", "B2", "A2", "G2", "D2") * 4):
    if i * 0.45 < DUR - 0.5:
        film.note(i * 0.45, "bass", p, dur=0.38, vel=0.85, pan=-0.12 if i % 2 else 0.12)
        if i % 4 == 0:
            film.note(i * 0.45, "brass", p.replace("2", "3"), dur=0.45, vel=0.65)
for at, kind, g in ((0.4, "whoosh", 0.7), (4.3, "whoosh", 0.9), (6.8, "pop", 0.9), (7.2, "whoosh", 0.8), (9.0, "thump", 1.0), (9.02, "ignite", 0.8)):
    film.hit(kind, at=at, gain=g)


def _rooftop_bg(c, px=0.0):
    s = c.scale
    c.clear(SLATE)
    c.polygon([(c.w * 0.84 + px * 0.2, c.h * 0.08), (c.w * 0.94 + px * 0.2, c.h * 0.14), (c.w * 0.90 + px * 0.2, c.h * 0.30), (c.w * 0.80 + px * 0.2, c.h * 0.23)], fill=WHITE, stroke=INK, width=5.5 * s)
    c.polygon([(0, c.h * 0.58), (c.w * 0.34, c.h * 0.48), (c.w * 0.52, c.h * 0.62), (c.w, c.h * 0.55), (c.w, c.h), (0, c.h)], fill=STEEL, stroke=INK, width=6.0 * s)
    c.polygon([(0, c.h * 0.66), (c.w * 0.46, c.h * 0.66), (c.w * 0.42, c.h), (0, c.h)], fill=INK)


def _alley_bg(c, sx=0.0, sy=0.0):
    s = c.scale
    c.clear(SLATE)
    c.polygon([(c.w * 0.38, 0), (c.w * 0.62, 0), (c.w * 0.56 + sx * 0.2, c.h * 0.44), (c.w * 0.44 + sx * 0.2, c.h * 0.44)], fill=STEEL, stroke=INK, width=5.0 * s)
    c.polygon([(0, 0), (c.w * 0.26, 0), (c.w * 0.34 + sx * 0.4, c.h * 0.74), (0, c.h * 0.88)], fill=STEEL, stroke=INK, width=6.0 * s)
    c.polygon([(c.w, 0), (c.w * 0.74, 0), (c.w * 0.66 + sx * 0.4, c.h * 0.74), (c.w, c.h * 0.88)], fill=STEEL, stroke=INK, width=6.0 * s)
    c.polygon([(c.w * 0.22, c.h * 0.16), (c.w * 0.24, c.h * 0.16), (c.w * 0.29, c.h * 0.62), (c.w * 0.27, c.h * 0.62)], fill=ACID, stroke=INK, width=4.0 * s)
    c.polygon([(c.w * 0.76, c.h * 0.18), (c.w * 0.78, c.h * 0.18), (c.w * 0.73, c.h * 0.64), (c.w * 0.71, c.h * 0.64)], fill=CRIMSON, stroke=INK, width=4.0 * s)
    c.polygon([(0, c.h * 0.74 + sy * 0.5), (c.w, c.h * 0.74 + sy * 0.5), (c.w, c.h), (0, c.h)], fill=INK, stroke=INK, width=6.0 * s)


def draw_shot1(c, lt, sd):
    _rooftop_bg(c, px=-lt * 18.0 * c.scale)
    sx, sy = cam.shake(lt, amp=12.0, decay_from=0.25, decay_tau=0.22)
    fx.angular_ninja_pose(c, c.w * 0.30 + sx, c.h * 0.55 + sy, lt, pose="crouch", scale=1.35)
    ui.skewed_title_card(c, "छाया की रफ़्तार", "Speed of Shadow", lt, t0=0.25, t1=3.95, bg=SLATE, ink=INK, accent=CRIMSON, fg=WHITE)


def draw_shot2(c, lt, sd):
    s = c.scale
    t_abs = 4.0 + lt
    if lt < 3.6:
        _rooftop_bg(c, px=-lt * 110.0 * s)
        u = clamp(lt / 3.2)
        hx, hy = lerp(c.w * 0.18, c.w * 0.84, u), lerp(c.h * 0.58, c.h * 0.26, u)
        fx.smear_wedges(c, c.w * 0.14, c.h * 0.60, c.w * 0.86, c.h * 0.24, u, crimson=CRIMSON, white=WHITE, ink=INK)
        fx.angular_ninja_pose(c, hx, hy, t_abs, pose="dash", scale=1.28)
    else:
        _alley_bg(c)
    fx.smoke_bomb_wipe(c, seg(lt, 2.7, 4.9), green=ACID, white=WHITE, ink=INK)


def draw_shot3(c, lt, sd):
    t_abs = 9.0 + lt
    if fx.impact_flash(c, t_abs, t_hit=9.0, fps=24.0, bg_a=INK, bg_b=CRIMSON):
        return
    sx, sy = cam.shake(lt, amp=18.0, decay_from=0.08, decay_tau=0.30)
    _alley_bg(c, sx=sx, sy=sy)
    fx.angular_ninja_pose(c, c.w * 0.50 + sx, c.h * 0.59 + sy, t_abs, pose="land", scale=1.42)


film.scene("rooftop", 4.0, draw_shot1)
film.scene("dash_smoke", 5.0, draw_shot2)
film.scene("impact_land", 6.0, draw_shot3)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
