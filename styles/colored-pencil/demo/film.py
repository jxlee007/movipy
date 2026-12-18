"""Colored-Pencil Science Illustration (रंगीन पेंसिल विज्ञान) — The Other Half: root-fungus trade."""
from movipy import Film, fx, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "colored-pencil"
DUR = 18.0
film = Film(title_hi="ज़मीन के नीचे का आधा संसार", title_en="The Other Half", style=STYLE, dur=DUR, still_t=11.5)

film.cue(0.5, 4.3, "क्या जंगल के पेड़ ज़मीन के नीचे एक-दूसरे को पोषण देते हैं?", "Do forest trees feed each other beneath the meadow?")
film.cue(4.7, 9.0, "रंगीन मिट्टी की परतों में जड़ें धीरे-धीरे नीचे फैलती हैं।", "Soil horizons shade in as tree roots reach down into dark earth.")
film.cue(9.4, 13.8, "आवर्धक में श्वेत कवक धागों पर शक्कर और जल का विनिमय दिखता है।", "Under the lens, white hyphae trade amber sugar for blue water.")
film.cue(14.2, 17.8, "पांचों पेड़ों को जोड़ता यह श्वेत जाल समूचे वन को थामता है।", "Pulled back across the wood, a white network links every tree.")

# Harp + woodwind meadow -> soil hatching ticks -> marimba/bell trade -> full forest chord
for t_n, p in ((0.6, "D4"), (1.5, "F#4"), (2.4, "A4"), (3.3, "E4"), (5.0, "B3"), (6.0, "G3"), (7.0, "E3"), (14.4, "D4"), (15.4, "A4"), (16.4, "D5")):
    film.note(t_n, "harp", p, dur=1.1, vel=0.72)
for k in range(4):
    film.hit("pencil_scratch", at=5.0 + k * 0.9, gain=0.45, pitch=0.9 + k * 0.1)
for k in range(4):
    film.note(9.8 + k * 0.8, "bell", ("A5", "D5", "G5", "E5")[k], dur=0.55, vel=0.7, pan=(-0.3 if k % 2 == 0 else 0.3))


def shot_blank_meadow(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "cp_paper", (248, 244, 234), amp=0.05)
    gy = c.h * 0.56
    # Meadow colored above ground line; BLANK WHITE PAPER below ground!
    c.rect(0, 0, c.w, gy, fill="#E9EFF0")
    c.line(0, gy, c.w, gy, color="#6E8E4B", width=6.0 * s)
    ps.cp_tree_and_roots(c, c.w * 0.34, gy, h_scale=1.15, root_p=0.0)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("ज़मीन के नीचे आधा संसार", c.w * 0.64, c.h * 0.26, size=38, color="#33241C", role="hi_serif", bold=True, alpha=ta, track_id="cp_t1", shadow=None)
    c.text("THE OTHER HALF", c.w * 0.64, c.h * 0.35, size=24, color="#BD763B", role="en_serif", bold=True, alpha=ta, track_id="cp_t2", shadow=None)


def shot_soil_horizons(c, lt, sd):
    ps.paper_ground(c, "cp_paper", (248, 244, 234), amp=0.05)
    # Horizons hatch in left-to-right!
    sweep = eo(seg(lt, 0.0, 2.2))
    sw = c.w * sweep
    for y0, y1, col in ((0.18, 0.30, "#B38C5C"), (0.30, 0.48, "#BD763B"), (0.48, 0.66, "#66402A"), (0.66, 0.86, "#4D3018")):
        c.rect(0, c.h * y0, sw, c.h * (y1 - y0), fill=col)
    ps.cp_tree_and_roots(c, c.w * 0.28, c.h * 0.18, h_scale=0.85, root_p=seg(lt, 0.4, 3.4), hypha_p=seg(lt, 2.2, 4.2))
    ps.cp_tree_and_roots(c, c.w * 0.72, c.h * 0.18, h_scale=0.78, root_p=seg(lt, 0.8, 3.6), hypha_p=seg(lt, 2.4, 4.2))


def shot_magnifier_trade(c, lt, sd):
    s = c.scale
    c.clear("#3E2715")
    for y0, y1, col in ((0.0, 0.25, "#B38C5C"), (0.25, 0.55, "#BD763B"), (0.55, 0.85, "#66402A")):
        c.rect(0, c.h * y0, c.w, c.h * (y1 - y0), fill=col)
    # Soil stones + pencil magnifier rim
    for k in range(12):
        c.circle(c.w * (0.08 + k * 0.08), c.h * (0.2 + 0.5 * ((k * 3) % 5) / 5.0), 16 * s, fill="#4D3018", stroke="#33241C", width=2.0 * s)
    cx, cy, r = c.w * 0.50, c.h * 0.46, 225 * s
    c.circle(cx, cy, r, fill="#4D3018", stroke="#33241C", width=6.0 * s)
    # Root tip + winding white fungal hyphal threads
    c.polygon([(cx - 190 * s, cy - 28 * s), (cx - 55 * s, cy - 16 * s), (cx - 45 * s, cy + 18 * s), (cx - 190 * s, cy + 32 * s)], fill="#DCB990", stroke="#33241C", width=2.5 * s)
    for b in (-1, 0, 1):
        c.polyline([(cx - 55 * s, cy + b * 12 * s), (cx + 45 * s, cy + b * 34 * s), (cx + 185 * s, cy + b * 22 * s)], color="#FCFAF0", width=3.5 * s)
    # Amber SUGAR grain going right; blue-green WATER going left!
    u = (lt % 2.4) / 2.4
    sx = lerp(cx - 50 * s, cx + 175 * s, u)
    wx = lerp(cx + 175 * s, cx - 50 * s, u)
    c.circle(sx, cy - 22 * s, 11 * s, fill="#ED9E33", stroke="#33241C", width=2.0 * s)
    c.text("SUGAR", sx, cy - 42 * s, size=14, color="#ED9E33", role="mono", bold=True, shadow=None)
    c.circle(wx, cy + 24 * s, 11 * s, fill="#549EB8", stroke="#33241C", width=2.0 * s)
    c.text("WATER + NUTRIENTS", wx, cy + 46 * s, size=13, color="#8ED0E8", role="mono", bold=True, shadow=None)


def shot_wood_network(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "cp_paper", (248, 244, 234), amp=0.05)
    c.rect(0, c.h * 0.44, c.w, c.h * 0.40, fill="#4D3018")
    # 5 trees connected by radiant white underground fungal network
    net_p = eo(seg(lt, 0.2, 2.2))
    xs = [c.w * (0.14 + k * 0.18) for k in range(5)]
    for k in range(4):
        c.line(xs[k], c.h * 0.62, lerp(xs[k], xs[k + 1], net_p), c.h * 0.64, color="#FCFAF0", width=3.5 * s)
        c.line(xs[k], c.h * 0.68, lerp(xs[k], xs[k + 1], net_p), c.h * 0.72, color="#FCFAF0", width=2.2 * s)
    for k, tx in enumerate(xs):
        ps.cp_tree_and_roots(c, tx, c.h * 0.44, h_scale=0.68 + 0.12 * (k % 2), root_p=1.0, hypha_p=net_p)
    fx.post_pass(c, "paper", t=14.0 + lt, grain=0.5)


film.scene("meadow", 4.8, shot_blank_meadow)
film.scene("descent", 4.5, shot_soil_horizons)
film.scene("trade", 4.6, shot_magnifier_trade)
film.scene("wood", 4.1, shot_wood_network)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
