"""Tablet Sketch Explainer (टैबलेट स्केच व्याख्या) — From Cherry to Cup: colour flood, roast & shatter."""
import math
from movipy import Film, lerp, seg, eo, hash1
from movipy.engines import painting_sketch as ps

STYLE = "ipad-sketch"
DUR = 18.0
film = Film(title_hi="चेरी से प्याले तक", title_en="From Cherry to Cup", style=STYLE, dur=DUR, still_t=11.4)

film.cue(0.5, 4.3, "कहवा प्याले से शुरू होता है — पर असल में यह एक लाल फल का बीज है।", "It starts as a cup of coffee, yet began inside a red fruit.")
film.cue(4.7, 9.0, "टहनी पर चेरी पकती है और धूप में सूखकर दो हरे बीजों में बँटती है।", "Cherries ripen on the branch, dry in the sun, and split into twin green beans.")
film.cue(9.4, 13.8, "आवर्धक में भुनते हुए १९६°C पर पहली दरार पड़ती है और चूर्ण उड़ता है!", "Under heat: yellow, cinnamon, roast — first crack shatters into flying grounds!")
film.cue(14.2, 17.8, "गर्म पानी से भाप उठती है और पूरा पोस्टर तैयार हो जाता है।", "Hot water brews the cup and pulls back to the finished sketch card.")

# Cafe bossa guitar/harp + bass + dry crack pops + pour brush
for k, p in enumerate(("D4", "A4", "F#4", "G4", "E4", "A4", "D5", "B4")):
    film.note(0.6 + k * 1.1, "harp", p, dur=0.9, vel=0.72, pan=-0.15)
    film.note(0.6 + k * 1.1, "bass", ("D2", "A2", "G2", "A2")[k % 4], dur=0.8, vel=0.55)
film.hit("thump", at=3.2, gain=0.75)
for k in range(5):
    film.hit("pop", at=11.3 + k * 0.22, gain=0.85)
film.hit("brush", at=14.4, gain=0.75, d=0.55)
film.note(15.8, "harp", "D5", dur=1.8, vel=0.8)


def shot_cup_flood_cherry(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "ip_paper", (243, 234, 219), amp=0.04)
    if lt < 2.6:
        # Coffee cup & liquid rim -> push zoom into brown flood!
        zoom = 1.0 + eo(seg(lt, 1.5, 2.6)) * 2.8
        cx, cy = c.w * 0.48, c.h * 0.48
        c.ellipse(cx, cy + 72 * s * zoom, 118 * s * zoom, 28 * s * zoom, fill="#E98A6E", stroke="#43362E", width=3.5 * s)
        c.polygon([(cx - 90 * s * zoom, cy - 35 * s * zoom), (cx + 90 * s * zoom, cy - 35 * s * zoom), (cx + 68 * s * zoom, cy + 68 * s * zoom), (cx - 68 * s * zoom, cy + 68 * s * zoom)], fill="#FAF6EE", stroke="#43362E", width=3.5 * s)
        c.ellipse(cx, cy - 35 * s * zoom, 88 * s * zoom, 22 * s * zoom, fill="#4A2A1C", stroke="#43362E", width=3.0 * s)
        ps.ipad_stylus(c, cx + 65 * s, cy - 35 * s)
    else:
        # Red flood shrinks cleanly into coffee cherry!
        sh = eo(seg(lt, 2.6, 3.8))
        r = lerp(540 * s, 68 * s, sh)
        c.circle(c.w * 0.50, c.h * 0.46, r, fill="#D9463C", stroke="#43362E", width=3.5 * s)
        c.line(c.w * 0.50, c.h * 0.46 - r, c.w * 0.52, c.h * 0.46 - r - 48 * s, color="#43362E", width=3.0 * s)
    ta = eo(seg(lt, 0.05, 0.35)) * (1.0 - seg(lt, sd - 0.25, sd))
    c.text("चेरी से प्याले तक", c.w * 0.50, c.h * 0.16, size=46, color="#43362E", role="hi_serif", bold=True, alpha=ta, track_id="ip_t1", shadow=None)
    c.text("FROM CHERRY TO CUP", c.w * 0.50, c.h * 0.24, size=22, color="#DC6A4C", role="mono", bold=True, alpha=ta, track_id="ip_t2", shadow=None)


def shot_branch_split(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "ip_paper", (243, 234, 219), amp=0.04)
    # Branch with ripening cherries (green -> orange -> red) + twin green beans below
    c.line(c.w * 0.15, c.h * 0.34, c.w * 0.82, c.h * 0.28, color="#A9875F", width=8.0 * s)
    cols = ("#C3C75E", "#EC8D3E", "#D9463C")
    for k in range(3):
        cx = c.w * (0.28 + k * 0.18)
        cy = c.h * 0.42
        col = cols[min(2, int(k + seg(lt, 0.4, 2.2) * 2.0))]
        c.circle(cx, cy, 34 * s, fill=col, stroke="#43362E", width=2.8 * s)
    # Twin green coffee seeds
    for dx in (-38 * s, 38 * s):
        c.ellipse(c.w * 0.50 + dx, c.h * 0.64, 26 * s, 36 * s, fill="#BFCD8C", stroke="#43362E", width=2.8 * s)
    ps.ipad_stylus(c, c.w * 0.68, c.h * 0.46)


def shot_roast_shatter(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "ip_paper", (243, 234, 219), amp=0.04)
    # Roast swatch strip top: Yellow -> Cinnamon -> Brown -> Dark Roast
    swatches = ("#E9C85A", "#C98A4B", "#8A5433", "#5F3720")
    step = min(3, int(seg(lt, 0.2, 2.0) * 4.0))
    for k, sw in enumerate(swatches):
        c.rect(c.w * (0.24 + k * 0.13), c.h * 0.16, c.w * 0.11, 26 * s, fill=sw, stroke="#43362E", width=2.2 * s, radius=4.0 * s)
    # Magnifier + shattering coffee grounds!
    cx, cy = c.w * 0.50, c.h * 0.48
    c.circle(cx, cy, 155 * s, fill="#FBF8F1", stroke="#43362E", width=4.5 * s)
    crack = seg(lt, 2.0, 3.6)
    if crack < 0.15:
        for dx in (-42 * s, 42 * s):
            c.ellipse(cx + dx, cy, 34 * s, 48 * s, fill=swatches[step], stroke="#43362E", width=3.0 * s)
        c.text("196 °C", cx, cy + 88 * s, size=22, color="#DC6A4C", role="mono", bold=True, shadow=None)
    else:
        for k in range(32):
            ang = k * 0.39 + hash1(k) * 0.4
            dist = eo(crack) * (40 + 180 * hash1(k * 7)) * s
            c.rect(cx + math.cos(ang) * dist, cy + math.sin(ang) * dist, 10 * s, 10 * s, fill="#5F3720", stroke="#43362E", width=1.2 * s)
        c.text("FIRST CRACK!", cx, cy - 182 * s, size=24, color="#DC6A4C", role="mono", bold=True, shadow=None)
    ps.ipad_stylus(c, cx + 150 * s, cy + 40 * s)


def shot_brew_poster(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "ip_paper", (243, 234, 219), amp=0.04)
    cx, cy = c.w * 0.48, c.h * 0.50
    c.ellipse(cx, cy + 82 * s, 118 * s, 26 * s, fill="#E98A6E", stroke="#43362E", width=3.2 * s)
    c.polygon([(cx - 84 * s, cy - 32 * s), (cx + 84 * s, cy - 32 * s), (cx + 62 * s, cy + 72 * s), (cx - 62 * s, cy + 72 * s)], fill="#FAF6EE", stroke="#43362E", width=3.2 * s)
    c.ellipse(cx, cy - 32 * s, 82 * s, 20 * s, fill="#3E2116", stroke="#43362E", width=2.5 * s)
    # Rising steam curls
    for k in (-1, 0, 1):
        c.polyline([(cx + k * 28 * s, cy - 54 * s), (cx + k * 28 * s + math.sin(lt * 5.0 + k) * 14 * s, cy - 105 * s), (cx + k * 28 * s, cy - 148 * s)], color="#A8998A", width=3.0 * s)
    c.rect(c.w * 0.62, c.h * 0.16, c.w * 0.28, c.h * 0.22, fill="#8FB47C", stroke="#43362E", width=2.4 * s, radius=6.0 * s)
    c.text("FROM CHERRY TO CUP", c.w * 0.76, c.h * 0.27, size=20, color="#43362E", role="mono", bold=True, pass_check=True, shadow=None)


film.scene("open", 4.5, shot_cup_flood_cherry)
film.scene("branch", 4.5, shot_branch_split)
film.scene("roast", 4.8, shot_roast_shatter)
film.scene("brew", 4.2, shot_brew_poster)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
