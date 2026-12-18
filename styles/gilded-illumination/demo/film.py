"""Gilded Illumination (स्वर्ण पत्र अलंकरण) — Borrowed Light: gold leaf only reflects light given to it."""
from movipy import Film, lerp, seg, eo
from movipy.engines import crafts

STYLE = "gilded-illumination"
DUR = 18.0
film = Film(title_hi="उधार की रोशनी", title_en="Borrowed Light", style=STYLE, dur=DUR, still_t=12.0)

film.cue(0.5, 4.4, "सोने का अपना कोई प्रकाश नहीं — रात में सूर्य भी बुझ गया।", "Gold has no light of its own; one night, even the sun went out.")
film.cue(4.8, 9.2, "लड़की आख़िरी दीपक लेकर चढ़ी; उसके पास का सोना जाग उठा।", "Where she passed with the last lamp, dark gold remembered how to shine.")
film.cue(9.6, 13.8, "शिखर पर लौ ने ठंडे सूर्य को छुआ — और सारा आकाश दमक उठा!", "At the summit her flame touched the cold leaf — and the sun burned again.")
film.cue(14.2, 17.8, "सोना केवल वही लौटाता है जो उसे दिया जाता है।", "Gold keeps no light of its own; it only gives back what it is given.")

# Medieval D Dorian harp + woodwind + glockenspiel steps waking gold + Picardy D-major resolution
for t_n, p in ((0.4, "D4"), (1.4, "A4"), (2.6, "F4"), (3.8, "E4"), (10.6, "D5"), (11.4, "F#5"), (12.2, "A5"), (14.4, "D5"), (15.4, "A4"), (16.4, "D4")):
    film.note(t_n, "harp", p, dur=1.2, vel=0.78, pan=-0.1)
for k, p in enumerate(("D5", "E5", "F5", "G5", "A5", "B5", "C6", "D6")):
    film.note(5.2 + k * 0.48, "bell", p, dur=0.55, vel=0.68, pan=0.2)
film.hit("bell_chime", at=10.8, gain=0.9, f0=587.33, d=2.2)
film.hit("gong", at=11.0, gain=0.6)


def shot_dark_leaf_open(c, lt, sd):
    crafts.illumination_ground(c, px=lt * 18.0)
    # Dark sun disc losing its last rake glint
    glint = max(0.0, 1.0 - seg(lt, 1.8, 3.6))
    crafts.illumination_gold_sun(c, c.w * 0.56, c.h * 0.30, 82.0, lit_p=0.0, rake_t=glint)
    ta = eo(seg(lt, 0.5, 1.2)) * (1.0 - seg(lt, sd - 0.5, sd))
    c.text("उधार की रोशनी", c.w * 0.34, c.h * 0.36, size=50, color="#E5B84B", role="hi_serif", bold=True, alpha=ta, track_id="gi_t1")
    c.text("BORROWED LIGHT", c.w * 0.34, c.h * 0.45, size=26, color="#F4EBD3", role="en_serif", bold=True, alpha=ta, track_id="gi_t2")


def shot_climb_lit_gold(c, lt, sd):
    s = c.scale
    crafts.illumination_ground(c, px=lt * 55.0)
    crafts.illumination_gold_sun(c, c.w * 0.78, c.h * 0.20, 56.0, lit_p=0.0, rake_t=0.0)
    gx = lerp(c.w * 0.16, c.w * 0.76, lt / sd)
    gy = lerp(c.h * 0.68, c.h * 0.46, lt / sd)
    # Orchard trees with gold fruit that light ONLY near the girl's lamp!
    for k in range(6):
        fx = c.w * (0.16 + k * 0.12)
        fy = c.h * (0.62 - k * 0.035)
        dist = abs(fx - gx)
        lit = dist < c.w * 0.16
        c.circle(fx, fy - 24 * s, 26 * s, fill="#2F7F36", stroke="#171210", width=1.8 * s)
        c.circle(fx, fy - 28 * s, 9 * s, fill="#E5B84B" if lit else "#3D331B", stroke="#171210", width=1.4 * s)
    crafts.illumination_pilgrim(c, gx, gy, halo_p=0.35, scale=1.05)


def shot_summit_touch(c, lt, sd):
    s = c.scale
    crafts.illumination_ground(c, px=200.0)
    touch = seg(lt, 1.4, 2.8)
    crafts.illumination_pilgrim(c, c.w * 0.30, c.h * 0.56, halo_p=0.4 + 0.6 * touch, scale=1.2)
    crafts.illumination_gold_sun(c, c.w * 0.56, c.h * 0.34, 118.0, lit_p=touch, rake_t=1.0)
    if 1.35 <= lt <= 2.3:
        r_ring = eo((lt - 1.35) / 0.95) * 320 * s
        c.circle(c.w * 0.56, c.h * 0.34, r_ring, stroke="#E5B84B", width=4.0 * s)
    crafts.illumination_border(c, grow_p=seg(lt, 0.2, 1.4))


def shot_continuous_painting(c, lt, sd):
    crafts.illumination_ground(c, px=260.0)
    crafts.illumination_gold_sun(c, c.w * 0.72, c.h * 0.24, 88.0, lit_p=1.0)
    # Continuous narration: 5 painted versions of her ascending the zigzag path with gilded halos!
    for k in range(5):
        px = c.w * (0.16 + k * 0.14)
        py = c.h * (0.68 - k * 0.085)
        crafts.illumination_pilgrim(c, px, py, halo_p=seg(lt, k * 0.22, k * 0.22 + 0.7), scale=0.78)
    crafts.illumination_border(c, grow_p=seg(lt, 0.4, 1.8))


film.scene("open", 4.5, shot_dark_leaf_open)
film.scene("climb", 4.5, shot_climb_lit_gold)
film.scene("touch", 4.5, shot_summit_touch)
film.scene("painting", 4.5, shot_continuous_painting)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
