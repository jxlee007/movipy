"""Twilight Cape Toon (ट्वाइलाइट केप टून) — 15s 2.5D Painterly Parallax Demo."""
from movipy import Film, cam, fx, ui, clamp, eo, lerp, seg

STYLE, DUR = "twilight-cape-toon", 15.0

film = Film(title_hi="कलम की उड़ान", title_en="Flight of the Pen", style=STYLE, dur=DUR)
film.cue(0.3, 4.2, "संध्या के बाज़ार में जगमगाती लालटेनें।", "Twilight lanterns glow above the quiet bazaar.")
film.cue(4.6, 9.2, "कलम और किताबों की चमकती बौछार!", "Spinning books and pens strike the brass drone!")
film.cue(9.7, 14.7, "चाँदनी में लहराता लबादा और सधी लैंडिंग।", "Moonlit cape billows on a rooftop landing.")

# Procedural tabla + sitar + twilight pad score
notes = ("E3", "G3", "A3", "B3", "D4", "E4", "B3", "A3")
for i in range(40):
    t_n = i * 0.36
    if t_n >= DUR - 0.4:
        break
    film.note(t_n, "tabla", "ge" if i % 4 in (0, 2) else "na", dur=0.25, vel=0.72, pan=-0.18 if i % 2 else 0.18)
    if i % 2 == 0:
        film.note(t_n, "sitar", notes[(i // 2) % len(notes)], dur=0.95, vel=0.78, pan=0.14)
    if i % 8 == 0:
        film.note(t_n, "pad", "E2" if (i // 8) % 2 == 0 else "B2", dur=2.6, vel=0.45)

for at, kind, g in ((4.7, "whoosh", 0.85), (5.5, "pop", 0.8), (6.3, "pop", 0.9), (6.9, "pop", 0.95), (9.8, "thump", 1.0), (9.85, "ding", 0.65)):
    film.hit(kind, at=at, gain=g)


def draw_shot1(c, lt, sd):
    fx.twilight_bazaar_sky(c, lt, px=-lt * 34.0 * c.scale)
    fx.twilight_cape_hero(c, c.w * 0.16, c.h * 0.70, lt, pose="watch", scale=1.05)
    fx.post_pass(c, "paper", t=lt, frame_idx=int(lt * 24), grain=0.65)
    ui.twilight_title_card(c, "कलम की उड़ान", "Flight of the Pen", lt, t0=0.4, t1=4.2)


def draw_shot2(c, lt, sd):
    t_abs = 4.5 + lt
    u = clamp(lt / 4.4)
    fx.twilight_bazaar_sky(c, t_abs, px=-145.0 * c.scale - lt * 72.0 * c.scale)
    hx, hy = lerp(c.w * 0.22, c.w * 0.36, eo(u)), lerp(c.h * 0.42, c.h * 0.30, eo(u))
    fx.twilight_cape_hero(c, hx, hy, t_abs, pose="glide", scale=1.22, rim_flash=0.35)
    tx, ty = c.w * 0.77, c.h * 0.44
    fx.pen_book_projectiles(c, hx + 68 * c.scale, hy - 14 * c.scale, tx, ty, seg(lt, 0.55, 4.1))
    fx.truck_art_drone(c, tx, ty, t_abs, hit_p=seg(lt, 1.95, 4.8), scale=1.26)
    fx.post_pass(c, "paper", t=t_abs, frame_idx=int(t_abs * 24), grain=0.65)


def draw_shot3(c, lt, sd):
    t_abs = 9.5 + lt
    sx, sy = cam.shake(lt, amp=14.0, decay_from=0.36, decay_tau=0.28)
    fx.twilight_bazaar_sky(c, t_abs, px=-490.0 * c.scale + sx * 0.4)
    drop = eo(seg(lt, 0.0, 0.38))
    hy = lerp(c.h * 0.24, c.h * 0.66, drop) + sy
    rim = 1.0 - seg(lt, 0.35, 1.85)
    fx.twilight_cape_hero(c, c.w * 0.48 + sx, hy, t_abs, pose="land", scale=1.28, rim_flash=rim)
    fx.post_pass(c, "paper", t=t_abs, frame_idx=int(t_abs * 24), grain=0.65)


film.scene("bazaar_sweep", 4.5, draw_shot1)
film.scene("sky_glide_strike", 5.0, draw_shot2)
film.scene("rooftop_landing", 5.5, draw_shot3)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
