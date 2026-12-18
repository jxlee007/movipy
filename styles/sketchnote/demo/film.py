"""Sketchnote (स्केच-नोट) — How Bees Make Honey: honey-gold thread across 4 boxed diagram steps."""
import math
from movipy import Film, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "sketchnote"
DUR = 18.0
film = Film(title_hi="शहद कैसे बनता है", title_en="How Bees Make Honey", style=STYLE, dur=DUR, still_t=11.8)

film.cue(0.5, 4.3, "एक मधुमक्खी जीवन भर में बस बारहवां चम्मच शहद बनाती है।", "In one lifetime, a single bee makes just 1/12 of a teaspoon.")
film.cue(4.7, 9.0, "फूल का पराग मधुमक्खी के पेट में जाकर दो शक्कर में टूटता है।", "Flower nectar dives into the honey stomach and splits sugars.")
film.cue(9.4, 13.8, "पंखों की हवा ८०% पानी को १८% पर लाती है — और छत्ता भर जाता है।", "Wing fanning drops water 80% -> 18%, filling the golden comb.")
film.cue(14.2, 17.8, "पूरा स्केच-नोट पन्ना खुलता है: मकरंद + एंजाइम − पानी = शहद।", "Full page reveal: Nectar + Enzymes − Water = Pure Honey.")

# 100 BPM F major marimba/harp + pencil + drop plip + whip whooshes
film.hit("pencil_scratch", at=0.4, gain=0.55)
film.hit("pop", at=1.8, gain=0.9)
film.hit("whoosh", at=4.5, gain=0.75)
for k, p in enumerate(("F4", "A4", "C5", "D5", "Bb4", "G4", "C5", "A4", "F4", "D5", "C5", "F5")):
    film.note(4.8 + k * 0.95, "harp" if k % 2 == 0 else "bell", p, dur=0.7, vel=0.72, pan=-0.2 + (k % 3) * 0.2)
film.hit("whoosh", at=9.1, gain=0.7)
film.note(15.6, "pad", "F3", dur=2.2, vel=0.55)


def shot_spoon_drop(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "sn_paper", (251, 250, 246), amp=0.035)
    # Pen-drawn spoon & 1/12 tsp yellow honey drop!
    c.ellipse(c.w * 0.30, c.h * 0.56, 75 * s, 32 * s, stroke="#1E1E22", width=4.0 * s)
    c.line(c.w * 0.37, c.h * 0.56, c.w * 0.58, c.h * 0.58, color="#1E1E22", width=5.5 * s)
    if lt > 1.2:
        dy = lerp(c.h * 0.28, c.h * 0.54, eo(seg(lt, 1.2, 1.8)))
        c.circle(c.w * 0.30, dy, 18 * s, fill="#FFCD28", stroke="#1E1E22", width=2.5 * s)
    c.text("= 1/12 tsp", c.w * 0.38, c.h * 0.68, size=34, color="#1E1E22", role="mono", bold=True, pass_check=True, shadow=None)
    ta = eo(seg(lt, 0.05, 0.35)) * (1.0 - seg(lt, sd - 0.25, sd))
    c.text("शहद कैसे बनता है", c.w * 0.68, c.h * 0.26, size=42, color="#1E1E22", role="hi_sans", bold=True, alpha=ta, track_id="sn_t1", shadow=None)
    c.text("HOW BEES MAKE HONEY", c.w * 0.68, c.h * 0.35, size=22, color="#F5AA00", role="mono", bold=True, alpha=ta, track_id="sn_t2", shadow=None)


def shot_nectar_stomach(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "sn_paper", (251, 250, 246), amp=0.035)
    # 1 SIP flower -> shape match cut to 2 CARRY bee stomach!
    if lt < 2.2:
        ps.sketchnote_box(c, c.w * 0.14, c.h * 0.16, c.w * 0.72, c.h * 0.58, "01", "SIP NECTAR")
        cx, cy = c.w * 0.50, c.h * 0.46
        for k in range(6):
            a = k * (math.pi / 3.0)
            c.circle(cx + math.cos(a) * 62 * s, cy + math.sin(a) * 62 * s, 32 * s, fill="#EAE6DC", stroke="#1E1E22", width=2.4 * s)
        c.circle(cx, cy, 42 * s, fill="#FFCD28", stroke="#1E1E22", width=2.8 * s)
    else:
        ps.sketchnote_box(c, c.w * 0.14, c.h * 0.16, c.w * 0.72, c.h * 0.58, "02", "CARRY + ENZYMES")
        cx, cy = c.w * 0.50, c.h * 0.46
        c.ellipse(cx, cy, 120 * s, 68 * s, fill="#ECE8DF", stroke="#1E1E22", width=3.5 * s)
        c.circle(cx, cy, 44 * s, fill="#FFCD28", stroke="#1E1E22", width=2.5 * s)
        c.text("SUCROSE -> GLUCOSE + FRUCTOSE", cx, cy + 98 * s, size=18, color="#5B5852", role="mono", bold=True, shadow=None)


def shot_fan_and_seal(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "sn_paper", (251, 250, 246), amp=0.035)
    # 3 FAN 80%->18% bar + 4 SEAL golden honeycomb jar!
    ps.sketchnote_box(c, c.w * 0.08, c.h * 0.16, c.w * 0.38, c.h * 0.58, "03", "FAN WATER")
    ps.sketchnote_box(c, c.w * 0.52, c.h * 0.16, c.w * 0.40, c.h * 0.58, "04", "SEAL COMB")
    # 80% -> 18% bar chart inside Box 3
    c.rect(c.w * 0.16, c.h * 0.32, 65 * s, 180 * s, fill="#D4CFC4", stroke="#1E1E22", width=2.5 * s)
    c.text("80%", c.w * 0.19, c.h * 0.62, size=18, color="#1E1E22", role="mono", bold=True, shadow=None)
    c.rect(c.w * 0.30, c.h * 0.52, 65 * s, 54 * s, fill="#FFCD28", stroke="#1E1E22", width=2.5 * s)
    c.text("18%", c.w * 0.33, c.h * 0.62, size=18, color="#1E1E22", role="mono", bold=True, shadow=None)
    # Honey jar filling in Box 4
    fill_h = 150 * s * eo(seg(lt, 0.4, 2.8))
    jx, jy = c.w * 0.65, c.h * 0.30
    c.rect(jx, jy, 140 * s, 190 * s, stroke="#1E1E22", width=3.5 * s, radius=12.0 * s)
    c.rect(jx + 4 * s, jy + 186 * s - fill_h, 132 * s, fill_h, fill="#FFCD28", radius=8.0 * s)
    c.rect(jx + 16 * s, jy - 18 * s, 108 * s, 22 * s, fill="#5B5852", stroke="#1E1E22", width=2.5 * s)


def shot_poster_board(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "sn_paper", (251, 250, 246), amp=0.035)
    # Pull-back whole sketchnote poster with 4 numbered stations + golden takeaway banner
    for idx, (st, lbl) in enumerate((("01", "SIP"), ("02", "CARRY"), ("03", "FAN"), ("04", "SEAL"))):
        bx = c.w * (0.06 + idx * 0.23)
        ps.sketchnote_box(c, bx, c.h * 0.16, c.w * 0.19, c.h * 0.36, st, lbl)
    c.rect(c.w * 0.16, c.h * 0.60, c.w * 0.68, 74 * s, fill="#FFCD28", stroke="#1E1E22", width=3.0 * s, radius=6.0 * s)
    c.text("NECTAR + ENZYMES − WATER = HONEY", c.w * 0.50, c.h * 0.652, size=24, color="#1E1E22", role="mono", bold=True, pass_check=True, shadow=None)


film.scene("spoon", 4.5, shot_spoon_drop)
film.scene("stomach", 4.5, shot_nectar_stomach)
film.scene("fan_seal", 4.8, shot_fan_and_seal)
film.scene("poster", 4.2, shot_poster_board)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
