"""Red Paper-cut (लाल कागज़ कटौती) — Nian Comes to Town: fold-cut-unfold window rosette."""
import math
from movipy import Film, fx, lerp, seg, eo
from movipy.engines import crafts

STYLE = "papercut-red"
DUR = 18.0
film = Film(title_hi="निएन और लाल रोशनी", title_en="Nian Comes to Town", style=STYLE, dur=DUR, still_t=12.4)

film.cue(0.5, 4.3, "तेज़ कैंची लाल कागज़ से नया साल काटती है।", "Sharp scissors snip red paper into New Year lanterns.")
film.cue(4.7, 8.8, "नीले गाँव पर राक्षस निएन छाया, एक-एक खिड़की बुझती गई।", "Nian towers over the indigo village; lights snap dark.")
film.cue(9.2, 13.6, "तीन तह, एक कट, और आठ लालटेन वाली खिड़की चमक उठी!", "Three folds, one cut — the backlit crimson rosette blooms!")
film.cue(14.0, 17.8, "कतरनें पटाखे बनीं और सुबह की रोशनी में खिड़की खुल गई।", "Scraps spark into firecrackers as paper peels into dawn.")

# Scissors snips + pipa/zheng D-pentatonic + Nian heavy thumps + woodblocks + gong unfold
for t_s in (0.35, 0.95, 1.55):
    film.hit("snip", at=t_s, gain=0.85)
for t_n, p in ((2.0, "D4"), (2.6, "F#4"), (3.2, "A4"), (3.8, "B4"), (4.4, "D5"), (9.6, "A4"), (10.1, "B4"), (10.6, "D5"), (14.4, "B4"), (15.2, "A4"), (16.0, "D4")):
    film.note(t_n, "pipa", p, dur=0.75, vel=0.8, pan=-0.15)
    if t_n in (2.0, 4.4, 10.6, 14.4):
        film.note(t_n, "harp", p, dur=1.4, vel=0.65, pan=0.2)
for k in range(4):
    film.hit("thump", at=5.0 + k * 0.75, gain=0.7)
for k in range(3):
    film.hit("woodblock", at=8.6 + k * 0.35, gain=0.8, pitch=1.1 + k * 0.1)
film.hit("gong", at=10.5, gain=0.9)
for k in range(5):
    film.hit("pop", at=11.6 + k * 0.25, gain=0.75)


def shot_scissors_open(c, lt, sd):
    s = c.scale
    c.clear("#F2E8D0")
    # Cut red sheet + falling triangular scraps
    c.polygon([(0, 0), (c.w * 0.56, 0), (c.w * 0.42, c.h), (0, c.h)], fill="#D2201F", stroke="#8A0C20", width=3.0 * s)
    crafts.papercut_scissors(c, lerp(c.w * 0.25, c.w * 0.58, lt / 2.2), lerp(c.h * 0.65, c.h * 0.34, lt / 2.2), lt * 12.0)
    for k in range(4):
        sx = c.w * (0.48 + k * 0.08)
        sy = (c.h * 0.25 + lt * (160 + k * 45) * s) % c.h
        c.polygon([(sx, sy), (sx + 24 * s, sy + 12 * s), (sx + 6 * s, sy + 32 * s)], fill="#D2201F", stroke="#8A0C20", width=1.6 * s)
    ta = eo(seg(lt, 0.05, 0.35)) * (1.0 - seg(lt, sd - 0.2, sd))
    c.rect(c.w * 0.46, c.h * 0.22, c.w * 0.46, c.h * 0.32, fill="#D2201F", stroke="#D9A93F", width=3.0 * s)
    c.text("निएन और लाल रोशनी", c.w * 0.69, c.h * 0.33, size=42, color="#FFF1D6", role="hi_sans", bold=True, alpha=ta, track_id="pc_t1")
    c.text("NIAN COMES TO TOWN", c.w * 0.69, c.h * 0.43, size=24, color="#FFE3AE", role="en_serif", bold=True, alpha=ta, track_id="pc_t2")


def shot_nian_village(c, lt, sd):
    s = c.scale
    c.clear("#0F142A")
    # Indigo layered hills + Nian beast standing up from sawtooth ridge
    crafts.papercut_nian_beast(c, c.w * 0.54, c.h * 0.40, rise_p=seg(lt, 0.2, 1.8), dazzle_p=0.0)
    c.polygon([(0, c.h * 0.64), (c.w * 0.36, c.h * 0.56), (c.w * 0.68, c.h * 0.62), (c.w, c.h * 0.54), (c.w, c.h), (0, c.h)], fill="#29356E", stroke="#1C2446", width=2.5 * s)
    # 5 village houses whose red window flowers snap out one per beat
    lit_out = int(lt / 0.72)
    for k in range(5):
        hx = c.w * (0.12 + k * 0.19)
        hy = c.h * 0.68
        c.polygon([(hx - 54 * s, hy), (hx, hy - 34 * s), (hx + 54 * s, hy), (hx + 46 * s, hy + 72 * s), (hx - 46 * s, hy + 72 * s)], fill="#35457F", stroke="#1C2446", width=2.2 * s)
        if k >= lit_out:
            crafts.papercut_rosette(c, hx, hy + 28 * s, 20.0, petals=6, color="#D2201F", glow=0.7)
        else:
            c.rect(hx - 14 * s, hy + 14 * s, 28 * s, 28 * s, fill="#161C38")


def shot_fold_unfold(c, lt, sd):
    s = c.scale
    if lt < 2.2:
        # Tabletop fold-cut-unfold
        c.clear("#2C1C18")
        fold = seg(lt, 0.0, 1.0)
        sz = lerp(260 * s, 130 * s, fold)
        cx, cy = c.w * 0.5, c.h * 0.44
        c.polygon([(cx - sz, cy - sz), (cx + sz, cy - sz * (1.0 - 0.8 * fold)), (cx + sz * 0.3, cy + sz), (cx - sz, cy + sz)], fill="#D2201F", stroke="#8A0C20", width=3.0 * s)
        crafts.papercut_scissors(c, cx + 20 * s, cy - 10 * s, lt * 15.0, open_ang=0.35)
    else:
        # Backlit rosette blooms on window + dazzles Nian + firecrackers!
        c.clear("#0F142A")
        unfold = eo(seg(lt, 2.2, 3.0))
        crafts.papercut_nian_beast(c, c.w * 0.74, c.h * 0.44, rise_p=1.0, dazzle_p=seg(lt, 2.6, 3.8))
        crafts.papercut_rosette(c, c.w * 0.32, c.h * 0.42, 135.0 * unfold, petals=8, color="#D2201F", glow=unfold)
        # Firecracker scrap bursts
        for k in range(10):
            ang = k * 0.62 + lt * 2.5
            rad = (45 + 140 * ((lt - 2.4) % 1.0)) * s
            c.circle(c.w * 0.56 + math.cos(ang) * rad, c.h * 0.36 + math.sin(ang) * rad * 0.7, 7 * s, fill="#D9A93F" if k % 2 else "#D2201F")


def shot_dawn_peel(c, lt, sd):
    s = c.scale
    peel = eo(seg(lt, 0.0, 2.2))
    # Warm sunlit rice paper + gold foil sun revealed beneath peeling night indigo sheet
    c.clear("#F2E8D0")
    c.circle(c.w * 0.78, c.h * 0.24, 58 * s, fill="#D9A93F", stroke="#B57B1C", width=3.0 * s)
    crafts.papercut_rosette(c, c.w * 0.50, c.h * 0.44, 132.0, petals=8, color="#D2201F", glow=0.35)
    # Wooden lattice window frame pulling in
    pull = eo(seg(lt, 1.5, 3.4))
    if pull > 0.05:
        c.rect(0, 0, c.w, 34 * s * pull, fill="#543322")
        c.rect(0, c.h - 34 * s * pull, c.w, 34 * s * pull, fill="#543322")
        c.line(c.w * 0.26, 0, c.w * 0.26, c.h, color="#543322", width=10 * s * pull)
        c.line(c.w * 0.74, 0, c.w * 0.74, c.h, color="#543322", width=10 * s * pull)
    if peel < 0.99:
        c.polygon([(0, 0), (c.w * (1.0 - peel), 0), (0, c.h * (1.0 - peel))], fill="#1C2446", stroke="#F2E8D0", width=3.0 * s)
    fx.post_pass(c, "paper", t=14.0 + lt, grain=0.6)


film.scene("open", 4.5, shot_scissors_open)
film.scene("village", 4.4, shot_nian_village)
film.scene("unfold", 4.6, shot_fold_unfold)
film.scene("dawn", 4.5, shot_dawn_peel)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
