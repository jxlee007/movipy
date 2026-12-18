"""Shadow Puppetry (चमड़ा कठपुतली) — Hou Yi Shoots the Suns behind a translucent hide screen."""
from movipy import Film, lerp, seg, eo
from movipy.engines import crafts

STYLE = "shadow-puppet"
DUR = 18.0
film = Film(title_hi="हौ यी और दस सूर्य", title_en="Hou Yi Shoots the Suns", style=STYLE, dur=DUR, still_t=8.2)

film.cue(0.6, 4.4, "पर्दे के पीछे तेल का पहला दीया जल उठता है।", "Behind the hide screen, the first oil lamp flares alive.")
film.cue(4.8, 9.2, "दस सूर्य आकाश को झुलसाते हैं — धनुर्धर लक्ष्य साधता है।", "Ten suns bleach the sky; Hou Yi draws his carved bow.")
film.cue(9.6, 13.8, "एक-एक तीर से नौ सूर्य बुझते हैं, पर दसवें पर हाथ थम जाता है।", "Nine suns fall dark; on the tenth arrow, silence stays his hand.")
film.cue(14.2, 17.8, "एक बचा हुआ सूर्य — और पर्दे के पीछे वही एक दीया।", "One sun left in the sky, lit by a single lamp backstage.")

# Gong & drum theatre score + bow twang + literal silence on 10th arrow (12.0-13.2s)
film.hit("woodblock", at=0.25, gain=0.85, pitch=1.3)
film.hit("ignite", at=0.7, gain=0.6)
for t_d in (1.2, 2.2, 3.2, 4.6, 5.4, 6.2, 7.0, 7.8, 8.6, 9.4, 10.2, 11.0):
    film.hit("thump", at=t_d, gain=0.55)
for t_s in (6.8, 8.0, 9.2, 10.4):
    film.hit("whoosh", at=t_s, gain=0.7)
    film.hit("click", at=t_s + 0.18, gain=0.6)
for t_n, p in ((1.0, "D4"), (2.6, "F4"), (4.0, "A4"), (5.6, "G4"), (7.4, "D5"), (13.4, "A4"), (14.4, "F4"), (15.4, "D4")):
    film.note(t_n, "pipa", p, dur=1.0, vel=0.75, pan=-0.1)
film.hit("gong", at=13.3, gain=0.75)
film.hit("woodblock", at=17.3, gain=0.8, pitch=1.2)


def shot_lamp_open(c, lt, sd):
    s = c.scale
    if lt < 0.8:
        c.clear("#0C0806")
        crafts.shadow_cloth_screen(c, lamps_lit=1 if lt > 0.3 else 0, t=lt, heat=seg(lt, 0.3, 0.8))
    else:
        crafts.shadow_cloth_screen(c, lamps_lit=1, t=lt, heat=0.4)
    # Carved mountain ridge + hide title plaque lifted on two rods
    c.polygon([(0, c.h * 0.78), (c.w * 0.25, c.h * 0.54), (c.w * 0.52, c.h * 0.68), (c.w * 0.78, c.h * 0.52), (c.w, c.h * 0.78), (c.w, c.h), (0, c.h)], fill="#2A170D", stroke="#1A100A", width=3.0 * s)
    drop = eo(seg(lt, 0.9, 1.6)) * (1.0 - seg(lt, sd - 0.5, sd))
    py = lerp(-120 * s, c.h * 0.34, drop)
    c.line(c.w * 0.34, 0, c.w * 0.34, py, color="#1A100A", width=3.0 * s)
    c.line(c.w * 0.66, 0, c.w * 0.66, py, color="#1A100A", width=3.0 * s)
    c.rect(c.w * 0.22, py - 68 * s, c.w * 0.56, 136 * s, fill="#1A100A", stroke="#B8211A", width=4.0 * s, radius=6.0 * s)
    c.rect(c.w * 0.23, py - 58 * s, c.w * 0.54, 116 * s, stroke="#2F8A5C", width=2.0 * s, radius=4.0 * s)
    c.text("हौ यी और दस सूर्य", c.w * 0.5, py - 18 * s, size=44, color="#E2BD80", role="hi_sans", bold=True, alpha=drop, track_id="sp_t1")
    c.text("HOU YI SHOOTS THE SUNS", c.w * 0.5, py + 28 * s, size=24, color="#DC9D1E", role="en_serif", bold=True, alpha=drop, track_id="sp_t2")
    crafts.shadow_lacquer_stage(c)


def shot_ten_suns_shoot(c, lt, sd):
    s = c.scale
    shot_down = int(lt / 0.95)
    lamps = max(1, 10 - min(9, shot_down))
    crafts.shadow_cloth_screen(c, lamps_lit=lamps, t=lt, heat=lamps / 10.0)
    # Carved mountain strata + cracked scorching ground
    c.polygon([(0, c.h * 0.78), (c.w * 0.38, c.h * 0.62), (c.w * 0.64, c.h * 0.70), (c.w * 0.92, c.h * 0.56), (c.w, c.h * 0.78), (c.w, c.h), (0, c.h)], fill="#2E1B11", stroke="#1A100A", width=2.8 * s)
    for k in range(10):
        sx = c.w * (0.28 + (k % 5) * 0.14)
        sy = c.h * (0.16 + (k // 5) * 0.13)
        if k == 9:
            drop_p = 0.0
        else:
            drop_p = seg(lt, 0.95 * k + 0.5, 0.95 * k + 1.4)
        crafts.shadow_sun_crow(c, sx, sy, 32.0, lt + k, drop_p=drop_p)
    draw_cycle = (lt * 1.1) % 1.0
    aim = -32.0 + 12.0 * math.sin(lt * 1.8)
    crafts.shadow_hou_yi(c, c.w * 0.16, c.h * 0.62, lt, aim_deg=aim, draw_p=draw_cycle, scale=1.08)
    crafts.shadow_lacquer_stage(c)


def shot_silence_tenth(c, lt, sd):
    crafts.shadow_cloth_screen(c, lamps_lit=1, t=lt, heat=0.25)
    # Hero left, empty golden sky, single tenth sun right: music stops as bow eases down
    crafts.shadow_sun_crow(c, c.w * 0.80, c.h * 0.24, 40.0, lt, drop_p=0.0)
    ease_draw = lerp(0.9, 0.15, eo(seg(lt, 0.4, 2.2)))
    crafts.shadow_hou_yi(c, c.w * 0.20, c.h * 0.58, lt, aim_deg=-24.0, draw_p=ease_draw, scale=1.2)
    crafts.shadow_lacquer_stage(c)


def shot_backstage_reveal(c, lt, sd):
    truck = eo(seg(lt, 0.0, 1.5))
    if truck < 0.5:
        crafts.shadow_cloth_screen(c, lamps_lit=1, t=lt, heat=0.2)
        crafts.shadow_sun_crow(c, c.w * 0.72, c.h * 0.28, 36.0, lt)
        crafts.shadow_hou_yi(c, c.w * 0.26, c.h * 0.60, lt, aim_deg=-20.0, draw_p=0.1, scale=1.0)
        px = lerp(c.w * 1.1, c.w * 0.5, truck * 2.0)
        crafts.shadow_lacquer_stage(c, pillar_x=px)
    else:
        crafts.shadow_backstage_lamps(c, lit_idx=5, t=lt)
        if truck < 0.92:
            px = lerp(c.w * 0.5, -c.w * 0.2, (truck - 0.5) * 2.3)
            crafts.shadow_lacquer_stage(c, pillar_x=px)


import math  # noqa: E402
film.scene("open", 4.5, shot_lamp_open)
film.scene("shoot", 6.5, shot_ten_suns_shoot)
film.scene("tenth", 3.0, shot_silence_tenth)
film.scene("backstage", 4.0, shot_backstage_reveal)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
