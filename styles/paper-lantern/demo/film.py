"""Paper-cut Lightbox (पेपर-कट लाइटबॉक्स) — The Last Night Train through snowy halt, tunnel & sea."""
from movipy import Film, lerp, seg, eo
from movipy.engines import crafts

STYLE = "paper-lantern"
DUR = 18.0
film = Film(title_hi="आख़िरी रात की ट्रेन", title_en="The Last Night Train", style=STYLE, dur=DUR, still_t=3.6)

film.cue(0.5, 4.4, "बर्फ़ीले स्टेशन पर ट्रेन के डिब्बे एक-एक कर जगमगा उठे।", "At Pine Halt, the night train lights up car by car.")
film.cue(4.8, 9.0, "चीड़ के जंगल से गुज़रकर ट्रेन सुरंग के अंधेरे में समा जाती है।", "Past forest halts, the train enters the silent tunnel.")
film.cue(9.6, 13.8, "नदी घाटी और समुद्री चट्टानों के पार रोशनी फैलती है।", "Into the river valley and sea cliffs, town lights answer.")
film.cue(14.2, 17.8, "अंतिम स्टेशन पर डिब्बे बुझते हैं — केवल स्टेशन का दीया जलता है।", "At Sea End terminus, only the platform lamp stays lit.")

# Rising glockenspiel notes as cars light (1.0-3.2s) -> harp ostinato -> silent tunnel blink (8.6-9.1s) -> falling glockenspiel notes (14.4-16.4s)
for k, p in enumerate(("D5", "E5", "F#5", "A5", "B5", "D6", "F#6")):
    film.note(0.9 + k * 0.30, "bell", p, dur=0.55, vel=0.72, pan=-0.2 + k * 0.06)
    film.note(14.4 + (6 - k) * 0.28, "bell", p, dur=0.55, vel=0.68, pan=0.2 - k * 0.05)
for idx in range(14):
    t_b = 3.5 + idx * 0.72
    if 8.55 <= t_b <= 9.2:
        continue  # true silence during tunnel blink!
    p = ("D4", "A4", "F#4", "E4")[idx % 4]
    film.note(t_b, "harp", p, dur=0.65, vel=0.65, pan=(-0.15 if idx % 2 == 0 else 0.15))
    film.hit("step", at=t_b, gain=0.22)
film.hit("whoosh", at=8.5, gain=0.55)
film.hit("click", at=0.5, gain=0.7)


def shot_pine_halt(c, lt, sd):
    px = max(0.0, lt - 2.6) * 140.0
    crafts.lightbox_strata(c, ("#060B22", "#1B2650", "#44588E", "#080D24"), px=px)
    crafts.lightbox_station_halt(c, c.w * 0.26 - px * 0.8, c.h * 0.68, "PINE HALT", lamp_on=lt > 0.35)
    lit_cars = min(7, max(0, int((lt - 0.8) / 0.30)))
    x_train = lerp(c.w * 0.56, c.w * 0.88, seg(lt, 2.6, sd))
    crafts.lightbox_night_train(c, x_train, c.h * 0.68, lit_cars=lit_cars, beam_on=lt > 2.3)
    ta = eo(seg(lt, 0.0, 0.22)) * (1.0 - seg(lt, sd - 0.18, sd))
    c.text("आख़िरी रात की ट्रेन", c.w * 0.5, c.h * 0.22, size=50, color="#FFF4DC", role="hi_sans", bold=True, alpha=ta, track_id="pl_t1")
    c.text("THE LAST NIGHT TRAIN", c.w * 0.5, c.h * 0.31, size=26, color="#FFC46A", role="en_serif", bold=True, alpha=ta, track_id="pl_t2")


def shot_forest_tunnel(c, lt, sd):
    s = c.scale
    if lt > sd - 0.45:
        c.clear("#000000")  # True dark tunnel blink!
        return
    px = lt * 260.0
    crafts.lightbox_strata(c, ("#05091B", "#152044", "#2F4272", "#070B1E"), px=px)
    # Stone tunnel arch approaching from right
    portal_x = lerp(c.w * 1.15, c.w * 0.72, seg(lt, 2.4, sd - 0.45))
    c.rect(portal_x, c.h * 0.22, c.w * 0.5, c.h * 0.65, fill="#10152B", stroke="#2B3766", width=3.0 * s)
    c.circle(portal_x + 48 * s, c.h * 0.62, 58 * s, fill="#03050C", stroke="#44588E", width=3.0 * s)
    x_tr = lerp(c.w * 0.38, portal_x + 40 * s, seg(lt, 2.2, sd - 0.45))
    crafts.lightbox_night_train(c, x_tr, c.h * 0.68, lit_cars=7, beam_on=True)


def shot_river_cliffs(c, lt, sd):
    px = lt * 210.0
    if lt < 2.5:
        crafts.lightbox_strata(c, ("#04131C", "#1E4250", "#5F8C94", "#0C212A"), px=px)
    else:
        crafts.lightbox_strata(c, ("#070A26", "#23255C", "#7272B0", "#0C0F2C"), px=px)
    crafts.lightbox_night_train(c, c.w * 0.64, c.h * 0.64, lit_cars=7, beam_on=True)


def shot_sea_end(c, lt, sd):
    crafts.lightbox_strata(c, ("#140F2D", "#3E2F66", "#6A6AAA", "#151A40"), px=0.0)
    crafts.lightbox_station_halt(c, c.w * 0.74, c.h * 0.68, "SEA END", lamp_on=True)
    lit_cars = max(0, 7 - int(seg(lt, 0.4, 2.4) * 7.5))
    crafts.lightbox_night_train(c, c.w * 0.64, c.h * 0.68, lit_cars=lit_cars, beam_on=lt < 0.8)
    if lt > 2.0:
        drop_u = eo(seg(lt, 2.0, 2.7))
        crafts.lightbox_hanging_ticket(c, c.w * 0.46, lerp(-120 * c.scale, c.h * 0.36, drop_u), lt - 2.0, "आख़िरी रात की ट्रेन", "Paper-cut Lightbox")


# Note: helper name typo-check — let's make sure station_halt matches crafts.py (`lightbox_station_halt` vs `station_halt`)!
film.scene("halt", 4.5, shot_pine_halt)
film.scene("tunnel", 4.5, shot_forest_tunnel)
film.scene("river", 4.5, shot_river_cliffs)
film.scene("terminus", 4.5, shot_sea_end)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
