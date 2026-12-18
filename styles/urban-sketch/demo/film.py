"""Urban Sketch · Pen & Wash (पेन और जलरंग) — Where the Wind Went: monochrome ink washed by a gust."""
import math
from movipy import Film, clamp, fx, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "urban-sketch"
DUR = 18.0
film = Film(title_hi="हवा कहाँ गई", title_en="Where the Wind Went", style=STYLE, dur=DUR, still_t=11.4)

film.cue(0.5, 4.3, "पार्क की स्याही रेखांकन में केवल एक पुआल की टोपी रंगीन है।", "In the sepia ink sketch, only one straw hat holds colour.")
film.cue(4.7, 9.0, "तेज़ हवा टोपी उड़ा ले जाती है — और उसके पीछे रंग खिलते हैं।", "A gust steals the hat, blooming watercolour everywhere it flies.")
film.cue(9.4, 13.8, "शहर की इमारतों पर आधा रेखाचित्र, आधा जलरंग उभरता है।", "Across the skyline, loose wash spreads right behind the spinning hat.")
film.cue(14.2, 17.8, "कैमरा पीछे हटकर पूरा खुला स्केचबुक पन्ना दिखाता है।", "Pull-back reveals the entire fringed sketchbook page on the bench.")

# Jazz waltz (bass + clarinet + brush ticks) + bar of silence before catch (13.4-14.0s)
for k in range(26):
    t_b = 0.4 + k * 0.50
    if 13.2 <= t_b <= 14.0:
        continue
    p = ("F2", "C3", "A2", "Bb2")[k % 4]
    film.note(t_b, "bass", p, dur=0.45, vel=0.7)
    if k % 2 == 0:
        film.hit("pencil_scratch", at=t_b, gain=0.4, d=0.14, pitch=1.1)
    if k % 3 == 0:
        film.note(t_b, "woodwind", ("F4", "A4", "C5", "G4")[k % 4], dur=0.75, vel=0.65, pan=0.15)
film.hit("whoosh", at=4.6, gain=0.7)
film.hit("brush", at=10.4, gain=0.7)
film.hit("pop", at=14.1, gain=0.8)


def _draw_wind_curls(c, hx, hy, t):
    s = c.scale
    pts = [(hx - (35 + k * 16) * s, hy + math.sin(k * 0.9 + t * 8.0) * 14 * s) for k in range(9)]
    c.polyline(pts, color="#2B2520", width=2.2 * s)


def shot_ink_park(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "urban_paper", (245, 238, 222), amp=0.055)
    # Ink-only park bench & scalloped foliage (NO wash yet!)
    c.rect(c.w * 0.24, c.h * 0.56, c.w * 0.28, 12 * s, stroke="#2B2520", width=2.2 * s)
    c.rect(c.w * 0.24, c.h * 0.62, c.w * 0.28, 10 * s, stroke="#2B2520", width=2.2 * s)
    c.arc(c.w * 0.72, c.h * 0.44, 95 * s, 140, 390, color="#2B2520", width=2.2 * s)
    c.line(c.w * 0.72, c.h * 0.44, c.w * 0.72, c.h * 0.72, color="#2B2520", width=3.0 * s)
    # The ONE coloured thing: straw hat on bench!
    ps.urban_hat(c, c.w * 0.36, c.h * 0.53, tilt=0.0)
    c.text("Sun. 3:40 pm — windy", c.w * 0.18, c.h * 0.12, size=18, color="#4E4237", role="en_serif", pass_check=True, shadow=None)
    ta = eo(seg(lt, 0.05, 0.35)) * (1.0 - seg(lt, sd - 0.25, sd))
    c.text("हवा कहाँ गई", c.w * 0.52, c.h * 0.22, size=48, color="#2B2520", role="hi_serif", bold=True, alpha=ta, track_id="us_t1", shadow=None)
    c.text("WHERE THE WIND WENT", c.w * 0.52, c.h * 0.31, size=24, color="#B8412F", role="mono", bold=True, alpha=ta, track_id="us_t2", shadow=None)


def shot_gust_blooms(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "urban_paper", (245, 238, 222), amp=0.055)
    hx = lerp(c.w * 0.16, c.w * 0.86, lt / sd)
    hy = c.h * 0.42 - math.sin(lt * 3.8) * 55 * s
    # Foliage washes bloom outward as the hat passes their x!
    for k, (tx, col) in enumerate(((0.24, "#D6D56F"), (0.48, "#AABF57"), (0.72, "#7FA04A"))):
        px = c.w * tx
        wp = clamp((hx - px + 90 * s) / (180 * s))
        if wp > 0.05:
            c.circle(px + 4 * s, c.h * 0.46 + 4 * s, 72 * s * wp, fill=col)
        c.arc(px, c.h * 0.46, 74 * s, 140, 390, color="#2B2520", width=2.2 * s)
        c.line(px, c.h * 0.46, px, c.h * 0.72, color="#2B2520", width=2.8 * s)
    _draw_wind_curls(c, hx, hy, lt)
    ps.urban_hat(c, hx, hy, tilt=math.sin(lt * 7.0) * 0.45)


def shot_skyline_wash(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "urban_paper", (245, 238, 222), amp=0.055)
    hx = lerp(c.w * 0.12, c.w * 0.88, lt / sd)
    hy = c.h * 0.34 + math.cos(lt * 4.5) * 40 * s
    cols = ("#D8C6A0", "#CFAA72", "#98B1C8", "#C49A7A", "#D8C6A0")
    for k in range(5):
        bx = c.w * (0.10 + k * 0.17)
        bh = (180 + (k % 3) * 55)
        wp = clamp((hx - bx + 60 * s) / (140 * s))
        ps.urban_sketch_building(c, bx, c.h * 0.68 - bh * s, 125.0, bh, cols[k], wash_p=wp, seed=k + 3)
    _draw_wind_curls(c, hx, hy, lt)
    ps.urban_hat(c, hx, hy, tilt=math.sin(lt * 9.0) * 0.5)


def shot_page_margin(c, lt, sd):
    s = c.scale
    c.clear("#D8CEBC")
    # Fringed cream sketchbook page framed on bench
    c.rect(c.w * 0.10, c.h * 0.10, c.w * 0.80, c.h * 0.68, fill="#F5EEDE", stroke="#2B2520", width=2.4 * s, radius=4.0 * s)
    ps.urban_sketch_building(c, c.w * 0.36, c.h * 0.24, 120.0, 175.0, "#D8C6A0", wash_p=1.0, seed=7)
    ps.urban_sketch_building(c, c.w * 0.52, c.h * 0.20, 130.0, 200.0, "#C49A7A", wash_p=1.0, seed=9)
    ps.urban_hat(c, c.w * 0.26, c.h * 0.48, tilt=0.0, scale=0.95)
    c.text("Where the wind went.", c.w * 0.26, c.h * 0.64, size=24, color="#2B2520", role="en_serif", bold=True, pass_check=True, shadow=None)
    fx.post_pass(c, "paper", t=14.0 + lt, grain=0.5)


film.scene("park", 4.5, shot_ink_park)
film.scene("gust", 4.6, shot_gust_blooms)
film.scene("skyline", 4.7, shot_skyline_wash)
film.scene("page", 4.2, shot_page_margin)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
