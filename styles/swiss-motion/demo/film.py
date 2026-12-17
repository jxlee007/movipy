"""Swiss Motion Graphics (स्विस मोशन ग्राफ़िक्स) — 2D Vector & Typography Demo."""
from movipy import Film, cam, ui, seg, lerp, eio, eo

STYLE = "swiss-motion"
DUR = 14.0
BG, INK, RED, BLUE = "#f2efe8", "#111111", "#e1251b", "#1c4e80"

film = Film(title_hi="पोस्टर के पांच नियम", title_en="Five Rules for a Poster", style=STYLE, dur=DUR)
film.cue(0.3, 4.7, "पहला नियम: सटीक ग्रिड और साफ़ अनुपात।", "Rule 1: Strict Swiss grid and clean proportion.")
film.cue(4.9, 9.3, "तीसरा नियम: गति से डेटा में लय आती है।", "Rule 3: Motion brings rhythm to typography.")
film.cue(9.5, 13.7, "पांचवां नियम: असर के लिए एक नियम तोड़ें।", "Rule 5: Break just one rule for impact.")

for k, p in enumerate(("C4", "G4", "B4", "D5", "C5", "G4", "E4", "C4")):
    film.note(0.3 + k * 1.65, "piano", p, dur=0.9, vel=0.76, pan=(-0.2 if k % 2 == 0 else 0.2))
    if k % 2 == 0:
        film.note(0.3 + k * 1.65, "upright_bass", "C2", dur=1.4, vel=0.62)
film.hit("click", at=4.8, gain=0.7)
film.hit("whoosh", at=9.4, gain=0.65)
film.hit("ding", at=10.2, gain=0.6)


def draw_grid(c, lt, sd):
    s = c.scale
    c.clear(BG)
    c.grid(120.0, color=(17, 17, 17, 26), width=1.4)
    u = eo(seg(lt, 0.0, 1.4))
    z = cam.dolly(lt, 0.0, sd, 0.94, 1.04)
    c.rect(c.w * 0.14, c.h * 0.14, c.w * 0.34 * u, c.h * 0.50, fill=RED)
    c.rect(c.w * 0.52, c.h * 0.14, c.w * 0.34 * u, 28 * s, fill=INK)
    c.text("01 / स्विस ग्रिड", c.w * 0.52, c.h * 0.26, size=48 * z, color=INK, role="hi_sans", bold=True, align="left", track_id="r1")
    c.text("FIVE RULES FOR A POSTER", c.w * 0.52, c.h * 0.37, size=28, color=BLUE, role="mono", bold=True, align="left", track_id="r1en")


def draw_data(c, lt, sd):
    c.clear(BG)
    c.grid(120.0, color=(17, 17, 17, 24), width=1.4)
    u = eio(seg(lt, 0.0, 1.5))
    vals = [0.35, 0.58, 0.84, 0.48, 0.95, 0.66]
    c.chart_bar(c.w * 0.14, c.h * 0.20, c.w * 0.52, c.h * 0.46, vals, colors=[INK, RED, BLUE], progress=u)
    ui.stat_callout(c, "1:1.41", "अनुपात और लय", "Ratio & Rhythm", c.w * 0.78, c.h * 0.42, color=RED, alpha=u, track_id="r3")


def draw_break(c, lt, sd):
    s = c.scale
    c.clear(BG)
    c.grid(120.0, color=(17, 17, 17, 22), width=1.4)
    u = eo(seg(lt, 0.0, 1.0))
    sx, sy = cam.shake(lt, amp=10.0, decay_from=0.8, decay_tau=0.3)
    cx, cy = c.w * 0.5 + sx * s, c.h * 0.42 + sy * s
    c.circle(cx, cy, lerp(20, 155, u) * s, fill=RED)
    c.line(c.w * 0.18, c.h * 0.64, c.w * 0.82, c.h * 0.22, color=BLUE, width=10 * s)
    c.text("नियम तोड़ो · BREAK ONE", cx, cy, size=44, color="#ffffff", role="hi_sans", bold=True, alpha=u, track_id="r5")


film.scene("grid", 4.7, draw_grid)
film.scene("data", 4.7, draw_data)
film.scene("break", 4.6, draw_break)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
