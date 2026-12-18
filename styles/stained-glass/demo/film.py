"""Stained Glass (रंगीन काँच) — The Dragon of the East Window: sunbeams, floor duel & mending leads."""
from movipy import Film, lerp, seg, eo
from movipy.engines import crafts

STYLE = "stained-glass"
DUR = 18.0
film = Film(title_hi="पूर्वी खिड़की का ड्रैगन", title_en="The Dragon of the East Window", style=STYLE, dur=DUR, still_t=11.4)

film.cue(0.5, 4.3, "भोर की पहली किरण काँच के शूरवीर को जगाती है।", "A knife-thin dawn ray wakes the knight in Lancet I.")
film.cue(4.7, 8.8, "दोपहर का रंगीन प्रकाश पत्थर के फ़र्श पर युद्ध रचता है।", "Coloured glass casts the dragon duel onto stone flagstones.")
film.cue(9.2, 13.6, "प्रहार से काँच चटकता है — ड्रैगन सूर्य की चिंगारी बचा रहा था!", "The pane cracks: the dragon was guarding the sun's last ember.")
film.cue(14.0, 17.8, "सीसे की रेखाएँ फिर जुड़ती हैं और रात में भी चौथा काँच दमकता है।", "Mending leads weld shut; only Pane IV glows warm through the night.")

# D Dorian recorder/organ/harp + glass shatter + hard silence (10.5-11.6s) + rising weld chimes + final tubular bell
for t_n, p in ((0.6, "D4"), (1.6, "A4"), (2.6, "B4"), (3.6, "D5"), (5.0, "F4"), (5.8, "G4"), (6.6, "A4"), (7.4, "C5"), (8.2, "D5"), (13.8, "D4"), (14.4, "E4"), (15.0, "F4"), (15.6, "G4"), (16.2, "A4")):
    film.note(t_n, "woodwind" if t_n < 4.5 else "harp", p, dur=1.0, vel=0.75, pan=0.0)
film.note(0.5, "pad", "D2", dur=9.8, vel=0.55)
film.hit("bell_chime", at=0.5, gain=0.7, f0=1174.6)
film.hit("thump", at=6.0, gain=0.75)
film.hit("thump", at=7.2, gain=0.8)
film.hit("glass_shatter", at=10.45, gain=0.95)
film.hit("bell_chime", at=16.5, gain=0.85, f0=293.66, d=2.4)


def shot_dawn_ray(c, lt, sd):
    sun_u = lerp(0.05, 0.25, eo(seg(lt, 0.4, 3.8)))
    crafts.stained_glass_lancets(c, sun_u=sun_u, crack_p=0.0, mend_p=0.0, night_p=0.25)
    ta = eo(seg(lt, 0.0, 0.20)) * (1.0 - seg(lt, sd - 0.15, sd))
    c.rect(c.w * 0.14, c.h * 0.34, c.w * 0.72, c.h * 0.24, fill=(22, 20, 24, int(225 * ta)), stroke=(220, 154, 34, int(230 * ta)), width=2.4 * c.scale)
    c.text("पूर्वी खिड़की का ड्रैगन", c.w * 0.5, c.h * 0.42, size=44, color="#F3EADB", role="hi_serif", bold=True, alpha=ta, track_id="sg_t1")
    c.text("THE DRAGON OF THE EAST WINDOW", c.w * 0.5, c.h * 0.50, size=24, color="#DC9A22", role="en_serif", bold=True, alpha=ta, track_id="sg_t2")


def shot_floor_duel(c, lt, sd):
    if lt < 1.6:
        crafts.stained_glass_lancets(c, sun_u=lerp(0.28, 0.65, lt / 1.6), night_p=0.0)
    else:
        crafts.stained_glass_floor_duel(c, lt, seg(lt, 1.6, sd))


def shot_crack_ember(c, lt, sd):
    sun_u = 0.88
    crack_p = seg(lt, 1.4, 1.8)
    flash = lt >= 1.4 and lt <= 1.56
    crafts.stained_glass_lancets(c, sun_u=sun_u, crack_p=max(0.05, crack_p), mend_p=0.0, night_p=0.1)
    if flash:
        c.rect(0, 0, c.w, c.h, fill=(255, 244, 214, 170))


def shot_mend_night(c, lt, sd):
    mend_p = eo(seg(lt, 0.2, 2.2))
    night_p = eo(seg(lt, 1.6, 3.6))
    crafts.stained_glass_lancets(c, sun_u=0.88, crack_p=1.0, mend_p=mend_p, night_p=night_p)
    if lt > 0.9:
        c.text("THE DRAGON OF THE EAST WINDOW", c.w * 0.5, c.h * 0.80, size=26, color="#FFBA5A", role="en_serif", bold=True, alpha=eo(seg(lt, 0.9, 1.4)), track_id="sg_end")


film.scene("dawn", 5.0, shot_dawn_ray)
film.scene("duel", 4.1, shot_floor_duel)
film.scene("crack", 4.1, shot_crack_ember)
film.scene("mend", 4.8, shot_mend_night)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
