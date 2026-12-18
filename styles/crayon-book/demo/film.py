"""Crayon Picture Book (क्रेयॉन चित्रपुस्तक) — The Moon Can't Sleep: wax-resist starry reveal & book page turn."""
import math
from movipy import Film, clamp, fx, lerp, seg, eo, hash1
from movipy.engines import painting_sketch as ps

STYLE = "crayon-book"
DUR = 18.0
film = Film(title_hi="चाँद सो नहीं पाया", title_en="The Moon Can't Sleep", style=STYLE, dur=DUR, still_t=11.6)

film.cue(0.5, 4.3, "कोरे पन्ने पर मोम के रंगों से बेचैन चाँद जाग उठा।", "On a blank page, wax crayons draw the sleepless moon.")
film.cue(4.7, 8.8, "उसने तीन भेड़ें गिनीं — पर एक फिसलकर गिर पड़ी!", "She counted three leaping sheep — until one tripped!")
film.cue(9.2, 13.8, "नीले जलरंग के झोंके ने छिपे हुए सफ़ेद सितारे चमका दिए।", "An ultramarine wash reveals white-wax stars in the sky!")
film.cue(14.2, 17.8, "रजाई ओढ़कर सब सो गए — और किताब का पन्ना मुड़ गया।", "Tucked under a crayon quilt, the book turns to The End.")

# 3/4 waltz at 75 BPM: music box + toy piano sheep + glockenspiel star glints + silence breath (8.3-8.8s)
for k, p in enumerate(("D5", "F#5", "A5", "D5", "G5", "B5", "A5", "F#5")):
    film.note(0.6 + k * 0.45, "bell", p, dur=0.75, vel=0.70, pan=-0.15 + k * 0.04)
for k, p in enumerate(("D4", "A4", "F#4")):
    film.note(4.8 + k * 1.0, "harp", p, dur=0.6, vel=0.78, pan=0.1)
    film.hit("pop", at=5.0 + k * 1.0, gain=0.65)
film.hit("whoosh", at=9.5, gain=0.7)
for k, p in enumerate(("A5", "D6", "F#6", "E6", "B5", "A5")):
    film.note(10.0 + k * 0.45, "bell", p, dur=0.9, vel=0.76, pan=-0.3 + k * 0.12)
film.note(14.2, "pad", "D3", dur=3.4, vel=0.45)
film.hit("brush", at=15.6, gain=0.7)

STARS = [(c_x * 1280.0, c_y * 720.0, 2.8 + 2.6 * hash1(i * 17)) for i, (c_x, c_y) in enumerate(((0.08 + 0.84 * hash1(j * 13), 0.06 + 0.62 * hash1(j * 29)) for j in range(110)))]


def shot_blank_moon(c, lt, sd):
    ps.paper_ground(c, "crayon_paper", (244, 239, 227), amp=0.065)
    s = c.scale
    # House and tree drawn progressively in first 2.5s
    if lt > 0.6:
        gx = c.w * 0.78
        gy = c.h * 0.68
        c.polygon([(gx - 70 * s, gy), (gx - 70 * s, gy - 75 * s), (gx, gy - 125 * s), (gx + 70 * s, gy - 75 * s), (gx + 70 * s, gy)], fill="#E7B867", stroke="#2D3263", width=4.0 * s)
        c.rect(gx - 22 * s, gy - 54 * s, 44 * s, 38 * s, fill="#F5C63C", stroke="#2D3263", width=3.0 * s)
    if lt > 1.2:
        ps.crayon_moon_face(c, c.w * 0.34, c.h * 0.34, 88.0, lt, asleep=0.0)
    ta = eo(seg(lt, 0.05, 0.35)) * (1.0 - seg(lt, sd - 0.25, sd))
    c.text("चाँद सो नहीं पाया", c.w * 0.64, c.h * 0.22, size=44, color="#2D3263", role="hi_sans", bold=True, alpha=ta, track_id="cb_t1", shadow=None)
    c.text("THE MOON CAN'T SLEEP", c.w * 0.64, c.h * 0.30, size=24, color="#D4483C", role="en_serif", bold=True, alpha=ta, track_id="cb_t2", shadow=None)


def shot_sheep_count(c, lt, sd):
    ps.paper_ground(c, "crayon_paper", (244, 239, 227), amp=0.065)
    s = c.scale
    ps.crayon_moon_face(c, c.w * 0.22, c.h * 0.32, 78.0, lt, scrunch=1.0 if lt > 3.2 else 0.0)
    # 3 leaping sheep + sky numbers 1, 2, 3!
    for k in range(3):
        t0 = 0.3 + k * 0.95
        if lt > t0:
            u = clamp((lt - t0) / 0.85)
            sx = lerp(c.w * 0.35, c.w * 0.85, u)
            sy = c.h * 0.64 - math.sin(u * math.pi) * (150 * s if k < 2 else 75 * s)
            if k == 2 and u > 0.65:
                sy += 48 * s  # Trips!
            c.circle(sx, sy, 26 * s, fill="#FBFAF4", stroke="#2D3263", width=3.5 * s)
            c.circle(sx + 24 * s, sy - 6 * s, 12 * s, fill="#F4C7A4", stroke="#2D3263", width=3.0 * s)
            c.text(str(k + 1), lerp(c.w * 0.42, c.w * 0.78, k / 2.0), c.h * 0.24, size=34, color="#6A5AA6", role="mono", bold=True, pass_check=True, shadow=None)


def shot_wax_resist_wash(c, lt, sd):
    ps.paper_ground(c, "crayon_paper", (244, 239, 227), amp=0.065)
    s = c.scale
    # Scaled coordinates matching canvas size
    scaled_stars = [(sx * (c.w / 1280.0), sy * (c.h / 720.0), sr) for sx, sy, sr in STARS]
    wash_p = seg(lt, 0.3, 3.6)
    ps.crayon_wax_wash_sky(c, wash_p, scaled_stars, lt)
    ps.crayon_moon_face(c, c.w * 0.28, c.h * 0.34, 82.0, lt)
    # Girl climbing self-drawing ladder on right
    lx = c.w * 0.74
    rungs = max(1, min(6, int(lt / 0.55) + 1))
    c.line(lx - 22 * s, c.h * 0.76, lx - 22 * s, c.h * (0.76 - rungs * 0.08), color="#7A4B31", width=5.0 * s)
    c.line(lx + 22 * s, c.h * 0.76, lx + 22 * s, c.h * (0.76 - rungs * 0.08), color="#7A4B31", width=5.0 * s)
    for r in range(rungs):
        ry = c.h * (0.72 - r * 0.08)
        c.line(lx - 22 * s, ry, lx + 22 * s, ry, color="#7A4B31", width=4.0 * s)
    gy = c.h * (0.70 - rungs * 0.075)
    c.polygon([(lx - 18 * s, gy + 26 * s), (lx, gy - 14 * s), (lx + 18 * s, gy + 26 * s)], fill="#D4483C", stroke="#2D3263", width=3.0 * s)
    c.circle(lx, gy - 26 * s, 14 * s, fill="#F4C7A4", stroke="#2D3263", width=3.0 * s)


def shot_quilt_book_turn(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "crayon_paper", (244, 239, 227), amp=0.065)
    if lt < 2.2:
        scaled_stars = [(sx * (c.w / 1280.0), sy * (c.h / 720.0), sr) for sx, sy, sr in STARS]
        ps.crayon_wax_wash_sky(c, 1.0, scaled_stars, lt * 0.5)
        ps.crayon_moon_face(c, c.w * 0.5, c.h * 0.42, 92.0, lt * 0.5, asleep=1.0)
        # Scribbled patchwork crayon quilt covering moon bottom!
        q_p = eo(seg(lt, 0.0, 1.4))
        ps.crayon_scribble_hatch(c, c.w * 0.34, c.h * 0.46, c.w * 0.32, c.h * 0.24, "#EE8EA4", lt * 0.5, progress=q_p, seed=21)
        ps.crayon_scribble_hatch(c, c.w * 0.44, c.h * 0.46, c.w * 0.22, c.h * 0.24, "#79ACD9", lt * 0.5, progress=q_p, seed=42)
    else:
        # Pull back to physical open picture book on wooden desk + turned page "THE END"
        c.clear("#6D4C37")
        turn = eo(seg(lt, 2.2, 3.3))
        bx, by, bw, bh = c.w * 0.14, c.h * 0.14, c.w * 0.72, c.h * 0.64
        c.rect(bx, by, bw, bh, fill="#F4EFE3", stroke="#2D3263", width=4.0 * s, radius=6.0 * s)
        c.line(c.w * 0.5, by, c.w * 0.5, by + bh, color="#C8BEA6", width=3.0 * s)
        if turn < 0.9:
            c.rect(c.w * 0.5, by, bw * 0.5 * (1.0 - turn), bh, fill="#263070")
        c.text("THE END", c.w * 0.72, c.h * 0.42, size=38, color="#2D3263", role="en_serif", bold=True, pass_check=True, shadow=None)
        c.arc(c.w * 0.72, c.h * 0.55, 22 * s, 30, 290, color="#F5C63C", width=5.0 * s)
    fx.post_pass(c, "paper", t=14.0 + lt, grain=0.55)


film.scene("open", 4.5, shot_blank_moon)
film.scene("sheep", 4.5, shot_sheep_count)
film.scene("wash", 4.8, shot_wax_resist_wash)
film.scene("quilt", 4.2, shot_quilt_book_turn)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
