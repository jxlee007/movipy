"""Stick-figure Explainer (स्टिक-फिगर व्याख्या) — Six Hands Away: handshakes, rings & Earth circle."""
import math
from movipy import Film, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "stick-explainer"
DUR = 18.0
film = Film(title_hi="छह हाथ दूर", title_en="Six Hands Away", style=STYLE, dur=DUR, still_t=11.8)

film.cue(0.5, 4.3, "आपके और किसी भी अजनबी के बीच बस छह हाथ जुड़े हैं।", "Between you and any stranger stand just six joined hands.")
film.cue(4.7, 9.0, "चार कतारों में चिट्ठियाँ बढ़ीं — तीन टूटीं, पर आपकी कतार पहुँची।", "Letters pass down four chains; three break, yours arrives.")
film.cue(9.4, 13.8, "घेरे १० अरब पार कर धरती से बड़े होते हैं: दूरी ३.५७ तक सिकुड़ी।", "Exponential rings pass 8.2B Earthlings as chain bar shrinks to 3.57.")
film.cue(14.2, 17.8, "सबसे छोटी कतार पूरी धरती को थामकर हाथ उठाती है।", "The shortest chain wraps around Earth and lifts every hand.")

# D major kalimba/harp handshake notes + drop thud + chord on closing Earth circle
for k, p in enumerate(("D5", "E5", "F#5", "A5", "B5", "D6")):
    film.note(1.2 + k * 0.42, "bell", p, dur=0.5, vel=0.72, pan=-0.3 + k * 0.12)
film.hit("thump", at=6.4, gain=0.75)
film.note(9.8, "pad", "D3", dur=3.5, vel=0.55)
for k, p in enumerate(("D4", "F#4", "A4", "D5")):
    film.note(14.4 + k * 0.5, "harp", p, dur=1.2, vel=0.78)
film.hit("bell_chime", at=16.0, gain=0.8, f0=587.3, d=1.8)


def shot_hook_chain(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "st_paper", (243, 240, 234), amp=0.03)
    c.line(c.w * 0.12, c.h * 0.66, c.w * 0.88, c.h * 0.66, color="#24242C", width=3.5 * s)
    n_pop = min(5, int(seg(lt, 0.8, 3.2) * 5.5))
    xs = [c.w * (0.16 + k * 0.113) for k in range(7)]
    pulse_idx = int(seg(lt, 2.8, 4.0) * 7.0)
    lift = seg(lt, 3.8, 4.4)
    for k, px in enumerate(xs):
        if k == 0 or k == 6 or k <= n_pop:
            ps.stick_person(c, px, c.h * 0.66, 98.0, accent=(k <= pulse_idx), lift_arms=lift, reach_l=(k > 0), reach_r=(k < 6))
    c.text("YOU", xs[0], c.h * 0.72, size=15, color="#EB4A2A", role="mono", bold=True, shadow=None)
    c.text("STRANGER", xs[-1], c.h * 0.72, size=15, color="#24242C", role="mono", bold=True, shadow=None)
    ta = eo(seg(lt, 0.05, 0.35)) * (1.0 - seg(lt, sd - 0.25, sd))
    c.text("छह हाथ दूर", c.w * 0.50, c.h * 0.20, size=48, color="#24242C", role="hi_sans", bold=True, alpha=ta, track_id="sk_t1", shadow=None)
    c.text("SIX HANDS AWAY", c.w * 0.50, c.h * 0.29, size=24, color="#EB4A2A", role="mono", bold=True, alpha=ta, track_id="sk_t2", shadow=None)


def shot_four_letters(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "st_paper", (243, 240, 234), amp=0.03)
    prog = seg(lt, 0.3, 3.5)
    for row in range(4):
        ry = c.h * (0.26 + row * 0.145)
        broken = row != 1
        c.line(c.w * 0.14, ry, c.w * 0.74, ry, color="#D8D2C6", width=2.0 * s)
        for col in range(6):
            ps.stick_person(c, c.w * (0.18 + col * 0.105), ry, 54.0, accent=(row == 1 and col == 0), mute=(broken and prog > 0.55))
        ex = lerp(c.w * 0.18, c.w * (0.70 if not broken else 0.44), min(1.0, prog * 1.2))
        ey = ry - 26 * s + (48 * s if broken and prog > 0.55 else 0.0)
        c.rect(ex - 12 * s, ey - 8 * s, 24 * s, 16 * s, fill="#EB4A2A" if not broken else "#9C978C", stroke="#24242C", width=1.6 * s)
    c.text("64 / 296", c.w * 0.85, c.h * 0.42, size=34, color="#EB4A2A", role="mono", bold=True, shadow=None)
    c.text("5.2 STEPS", c.w * 0.85, c.h * 0.50, size=18, color="#24242C", role="mono", bold=True, shadow=None)


def shot_rings_bars(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "st_paper", (243, 240, 234), amp=0.03)
    if lt < 2.1:
        # Fractal concentric rings exploding out past Earth 8.2B
        cx, cy = c.w * 0.38, c.h * 0.44
        n_rings = min(4, int(lt / 0.45) + 1)
        for r_i in range(n_rings):
            c.circle(cx, cy, (55 + r_i * 52) * s, stroke="#EB4A2A" if r_i == 3 else "#24242C", width=2.8 * s)
        ps.stick_person(c, cx, cy + 28 * s, 62.0, accent=True)
        c.text("10,000,000,000", c.w * 0.78, c.h * 0.36, size=24, color="#EB4A2A", role="mono", bold=True, shadow=None)
        c.text("> EARTH 8.2B", c.w * 0.78, c.h * 0.44, size=18, color="#24242C", role="mono", bold=True, shadow=None)
    else:
        # Stick-figure bar chart: 1967 (~6), 2011 (4.74), 2016 (3.57)
        rows = (("1967", 6, "≈ 6"), ("2011", 5, "4.74"), ("2016", 4, "3.57"))
        for r_i, (yr, cnt, val) in enumerate(rows):
            ry = c.h * (0.28 + r_i * 0.20)
            c.text(yr, c.w * 0.14, ry - 20 * s, size=22, color="#24242C", role="mono", bold=True, shadow=None)
            for k in range(cnt):
                ps.stick_person(c, c.w * (0.26 + k * 0.08), ry, 68.0, accent=(k == 0 or r_i == 2))
            c.text(val, c.w * 0.80, ry - 20 * s, size=26, color="#EB4A2A", role="mono", bold=True, shadow=None)


def shot_earth_circle(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "st_paper", (243, 240, 234), amp=0.03)
    cx, cy, rr = c.w * 0.50, c.h * 0.46, 148 * s
    c.circle(cx, cy, rr, fill="#E9E4DA", stroke="#24242C", width=3.5 * s)
    grow = eo(seg(lt, 0.2, 2.2))
    n_p = max(2, int(grow * 12))
    for k in range(n_p):
        ang = -math.pi * 0.5 + k * (2.0 * math.pi / 12.0)
        px = cx + math.cos(ang) * (rr + 24 * s)
        py = cy + math.sin(ang) * (rr + 24 * s)
        c.circle(px, py, 11 * s, fill="#EB4A2A" if k == 0 or grow > 0.9 else "#F3F0EA", stroke="#24242C", width=2.4 * s)
    c.text("CLOSER THAN YOU THINK", cx, cy, size=22, color="#24242C", role="mono", bold=True, pass_check=True, shadow=None)


film.scene("hook", 4.5, shot_hook_chain)
film.scene("chains", 4.5, shot_four_letters)
film.scene("rings", 4.8, shot_rings_bars)
film.scene("globe", 4.2, shot_earth_circle)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
