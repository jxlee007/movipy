"""Impasto Oil Painting (इम्पास्टो ऑयल पेंटिंग) — The Colour of Rain (39.7s Full Opus):
Grey rain square transformed by one crimson umbrella and a 132-BPM street-musette waltz mandala."""
from __future__ import annotations

import math

from movipy import Film, TAU, clamp, eio, eo, lerp, seg
from movipy.canvas import Canvas, Color, parse_color
from movipy.engines.impasto_knife import ImpastoFramePainter, ImpastoPlate, make_stroke
from movipy.math import hash1

STYLE = "impasto"
DUR = 39.7

# Beat grids shared between animation & score
BPM_A = 80.0
BEAT_A = 60.0 / BPM_A  # 0.75 s
BEAT0_B = 18.03  # Downbeat when colour pours from cello
BPM_B = 132.0
BEAT_B = 60.0 / BPM_B  # 0.454545... s

# Palettes from DEMO.md
SKY_TOP = "#34507E"
SKY_MID = "#D99A78"
SKY_LOW = "#F7DCA0"
FACADE_OCHRE = "#DCA064"
FACADE_ROSE = "#C98D7E"
SHUTTER_GREEN = "#3F7A6C"
AWNING_RED = "#B8342A"
COBBLE_DARK = "#2B3242"
COBBLE_MID = "#47526A"
COBBLE_HI = "#75829D"
LAMP_WARM = "#F9D67A"
CADMIUM_RED = "#DC2F28"

UMBRELLA_CHROMA = (
    "#DC2F28",  # Crimson
    "#F4BC2A",  # Cadmium Yellow
    "#2F62C0",  # Cobalt Blue
    "#23906C",  # Viridian
    "#CC3A82",  # Magenta
    "#EE7A2A",  # Cadmium Orange
    "#26AAB4",  # Turquoise
    "#6E4CC0",  # Violet
    "#E4B934",  # Warm Ochre Gold
)

film = Film(
    title_hi="वर्षा के रंग",
    title_en="The Colour of Rain",
    style=STYLE,
    dur=DUR,
    still_t=28.58,
)

# Bilingual captions (readcheck-safe durations across narrative beats, silent on Shot 9 End Card)
film.cue(0.4, 4.8, "भीगी धूसर सड़क पर एक अकेला वादक बजाता है — और थम जाता है।", "In the grey rain square, a solo cellist plays — then stops.")
film.cue(5.8, 10.1, "भीड़ गुज़रती रहती है, और सन्नाटे में आख़िरी सुर अधूरा छूटता है।", "Passers-by rush past; his phrase breaks off unresolved on E.")
film.cue(12.5, 16.4, "ख़ामोशी में पहली लाल छतरी खुलती है — संसार का पहला रंग।", "Out of the quiet, one crimson umbrella snaps open — first colour.")
film.cue(17.1, 22.8, "धनुष फिर उठता है, और वाल्ट्ज़ की हर ताल पर छतरियाँ खिल उठती हैं।", "The bow drops onto the downbeat; nine canopies pop into full chroma.")
film.cue(23.7, 29.5, "ऊपर से घूमती छतरियाँ भीगे पत्थर पर रंगीन मंडला रचती हैं।", "Overhead, waltzing trails weave a spinning mandala across wet cobbles.")
film.cue(31.8, 35.5, "अंतिम सुर पर बारिश थम जाती है — सुनहरी धूप हर रेखा को चमकाती है।", "On the final chord, rain ceases and raking sunset gold hits every ridge.")

# Exact digital zero grand pause before final chord (31.21 - 31.66 s)
film.silence(31.21, 31.66)

# ---------------------------------------------------------------------------
# SCORE & FOLEY (Part A D-minor solo -> Silence J-cut -> Part B Waltz -> Grand Pause -> Tutti Coda)
# ---------------------------------------------------------------------------

# Rain ambience beds (continuous 0.0 -> 10.42s, lowered under silence 10.45-12.40s, resuming 12.4-31.1s)
for rt in (0.0, 3.4, 6.8):
    film.hit("rain_bed", at=rt, d=3.65, bright=0.85 if rt < 6.5 else 0.55, gain=0.28 if rt < 6.5 else 0.20, pan=0.0)
for rt in (12.4, 16.2, 20.0, 23.8, 27.4):
    film.hit("rain_bed", at=rt, d=3.8, bright=0.90, gain=0.20 if rt > 18.0 else 0.24, pan=0.0)

# Part A: Solo cello D minor 3/4 @ 80 BPM (0.4s -> 10.15s stopping unresolved on E3!)
_SOLO_CELLO = (
    (0.40, "D3", 1.35, 0.78),
    (1.90, "F3", 0.70, 0.74),
    (2.65, "A3", 1.35, 0.80),
    (4.15, "G3", 0.70, 0.75),
    (4.90, "F3", 1.35, 0.76),
    (6.40, "D3", 0.70, 0.72),
    (7.15, "A3", 1.15, 0.78),
    (8.45, "G3", 0.75, 0.70),
    (9.25, "F3", 0.70, 0.65),
    (9.95, "E3", 0.38, 0.58),  # Breaks off unresolved at 10.3s
)
for t_n, p, nd, vel in _SOLO_CELLO:
    film.note(t_n, "cello", p, dur=nd, vel=vel, pan=-0.08)
    if t_n in (0.40, 2.65, 7.15):
        film.hit("knife_scrape", at=t_n, d=0.26, pitch=1.15, gain=0.14, pan=-0.2)

# Commuter wet footsteps in Shot 2 & 3
for ft, pn in ((3.2, -0.5), (3.65, -0.35), (4.1, -0.15), (4.55, 0.05), (5.05, 0.25), (7.85, -0.6), (8.3, -0.2), (9.1, 0.45), (9.55, 0.1)):
    film.hit("wet_footstep", at=ft, pitch=0.95 + (ft % 0.15), gain=0.28, pan=pn)

# Silence (10.45-12.40s): one raindrop + tiny steps J-cutting into Shot 4 -> big splash!
film.hit("rain_drop", at=11.15, f0=1080.0, gain=0.45, pan=0.12)
film.hit("wet_footstep", at=11.50, pitch=1.35, gain=0.22, pan=-0.25)
film.hit("wet_footstep", at=11.95, pitch=1.42, gain=0.26, pan=-0.12)
film.hit("puddle_splash", at=12.40, d=0.48, gain=0.82, pan=0.05)

# Girl red umbrella anticipation + POP at 15.30s (pickup bar!)
film.hit("knife_scrape", at=2.65, d=0.40, pitch=0.92, gain=0.35, pan=-0.1)
film.hit("knife_scrape", at=14.95, d=0.22, pitch=1.25, gain=0.24, pan=0.25)
film.hit("umbrella_fwump", at=15.26, gain=0.88, pan=0.18)
film.note(15.30, "glockenspiel", "D5", dur=0.55, vel=0.72, pan=0.18)
film.note(15.48, "glockenspiel", "F#5", dur=0.55, vel=0.74, pan=0.20)
film.note(15.66, "glockenspiel", "A5", dur=0.65, vel=0.78, pan=0.22)
film.note(15.85, "harp", "D5", dur=1.2, vel=0.65, pan=-0.15)
film.note(16.00, "harp", "A5", dur=1.1, vel=0.68, pan=0.15)

# Part B: 132 BPM Street-Musette Waltz in D major (16.66s -> 31.10s)
_HARMONY_B = (
    ("D3", "F#4", "A4"),
    ("G2", "G4", "B4"),
    ("A2", "E4", "A4"),
    ("D3", "F#4", "A4"),
)
bar_t = 16.66
bar_idx = 0
while bar_t < 30.85:
    b1, c_a, c_b = _HARMONY_B[bar_idx % len(_HARMONY_B)]
    # Beat 1: Upright pizz bass + low accordion + overhead water-step thump
    film.note(bar_t, "upright_bass_pizz", b1, dur=0.42, vel=0.78, pan=-0.12)
    film.note(bar_t, "accordion", c_a, dur=0.26, vel=0.46, pan=-0.32)
    if bar_t >= 23.48 and bar_t < 30.6:
        film.hit("wet_footstep", at=bar_t, pitch=0.82, gain=0.30, pan=0.0)
    # Beats 2 & 3: Accordion oom-pah-pah + harp shimmer in overhead section
    for sub in (1, 2):
        bt = bar_t + sub * BEAT_B
        if bt < 30.85:
            film.note(bt, "accordion", c_a, dur=0.22, vel=0.42, pan=-0.28)
            film.note(bt, "accordion", c_b, dur=0.22, vel=0.40, pan=0.28)
    if bar_t >= 23.48 and bar_t < 30.5:
        film.note(bar_t + 0.04, "harp", c_a.replace("4", "5"), dur=0.85, vel=0.52, pan=0.25 if bar_idx % 2 == 0 else -0.25)
    bar_t += 3.0 * BEAT_B
    bar_idx += 1

# Cello soaring melody enters cleanly on Beat 1 downbeat at 18.03 s!
_WALTZ_MELODY = (
    (18.03, "D4", 0.90),
    (18.94, "F#4", 0.44),
    (19.39, "A4", 0.90),
    (20.30, "B4", 0.44),
    (20.75, "A4", 0.90),
    (21.66, "G4", 0.44),
    (22.12, "F#4", 0.90),
    (23.03, "E4", 0.44),
    (23.48, "D4", 0.90),
    (24.39, "A4", 0.44),
    (24.84, "D5", 0.90),
    (25.75, "C#5", 0.44),
    (26.21, "B4", 0.90),
    (27.12, "A4", 0.44),
    (27.57, "G4", 0.90),
    (28.48, "F#4", 0.44),
    (28.94, "E4", 0.90),
    (29.85, "F#4", 0.44),
    (30.30, "A4", 0.65),
)
for mt, mp, md in _WALTZ_MELODY:
    film.note(mt, "cello", mp, dur=md, vel=0.76, pan=0.05)

# Climbing glockenspiel + umbrella fwump across 9 popping umbrellas (19.39 - 23.03 s)
_POP_NOTES = ("G4", "B4", "D5", "A4", "C#5", "E5", "D5", "F#5", "A5")
for k in range(9):
    pt = 19.39 + k * BEAT_B
    film.note(pt, "glockenspiel", _POP_NOTES[k], dur=0.55, vel=0.68, pan=-0.55 + k * 0.13)
    film.hit("umbrella_fwump", at=pt, gain=0.45, pan=-0.55 + k * 0.13)
    if k in (0, 3, 6):
        film.hit("knife_scrape", at=pt, d=0.22, pitch=1.1 + k * 0.04, gain=0.20, pan=0.0)

# Transitions scrapes
film.hit("knife_scrape", at=19.39, d=0.35, pitch=1.05, gain=0.34)
film.hit("knife_scrape", at=35.75, d=0.40, pitch=0.88, gain=0.32)

# Grand Pause (31.21-31.66s) -> Final Chord + Timpani + Cymbal + Unresolved E->D Coda + Birdsong!
film.hit("timpani_roll", at=31.52, f0=73.42, d=0.46, gain=0.75)
film.hit("cymbal_swell", at=31.66, d=2.2, gain=0.52)
for p, oct_v in (("D2", 0.85), ("D3", 0.82), ("A3", 0.75), ("F#4", 0.72), ("A4", 0.72), ("D5", 0.76)):
    film.note(31.66, "cello" if oct_v < 0.8 else "accordion", p, dur=1.9, vel=oct_v, pan=0.0)
film.note(31.68, "harp", "D5", dur=2.2, vel=0.72, pan=-0.2)
film.note(31.74, "harp", "F#5", dur=2.1, vel=0.72, pan=0.2)

# Resolution coda: F# -> E -> D (answering the broken E3 from 10.15s!)
film.note(33.30, "cello", "F#4", dur=0.70, vel=0.75, pan=-0.05)
film.note(34.05, "cello", "E4", dur=0.70, vel=0.72, pan=-0.05)
film.note(34.80, "cello", "D4", dur=1.65, vel=0.82, pan=0.0)
film.note(35.75, "upright_bass_pizz", "D3", dur=1.4, vel=0.72, pan=0.0)
film.note(35.75, "harp", "D5", dur=2.2, vel=0.68, pan=0.0)
film.hit("birdsong", at=32.45, f0=2380.0, d=1.1, gain=0.45, pan=0.35)
film.hit("birdsong", at=34.25, f0=2720.0, d=0.95, gain=0.38, pan=-0.38)


# ---------------------------------------------------------------------------
# RESOLUTION-AWARE STATIC PLATE CACHE + REUSABLE PAINTER
# ---------------------------------------------------------------------------

_RES_CACHE: dict[tuple[int, int], dict] = {}


def _build_cello_cu_plate(w: int, h: int) -> ImpastoPlate:
    pw, ph = int(round(w * 1.38)), int(round(h * 1.38))
    pl = ImpastoPlate(pw, ph, bg_col="#2A303C")
    pl.scale = min(w / 1920.0, h / 1080.0)
    s = pl.scale
    cx, cy = pw * 0.48, ph * 0.56
    # Deep stormy rain backdrop planes
    pl.add_rect(0, 0, pw, ph * 0.54, "#34507E", "#466294", group_id=1, stroke_r=52.0, angle_deg=-6.0, spec=0.14)
    pl.add_rect(0, ph * 0.54, pw, ph * 0.46, "#2B3242", "#47526A", group_id=2, stroke_r=44.0, angle_deg=4.0, spec=0.26)
    # Curved hourglass cello figure-8 bout (rounded upper bout -> pinched C-waist -> broad lower bout)
    cello_poly = []
    # Trace curved outline rotated 18 degrees
    ca, sa = math.cos(0.32), math.sin(0.32)
    outline_local = [
        (-160, 380), (-235, 250), (-220, 110), (-115, 20), (-110, -55),
        (-168, -145), (-145, -245), (-48, -285), (48, -285), (145, -245),
        (168, -145), (110, -55), (115, 20), (220, 110), (235, 250), (160, 380),
    ]
    for lx, ly in outline_local:
        cello_poly.append((cx + (lx * ca - ly * sa) * s, cy + (lx * sa + ly * ca) * s))
    pl.add_poly(cello_poly, "#9E5329", "#CE7E3E", group_id=20, stroke_r=26.0, angle_deg=22.0, spec=0.28, run_out=0.10, seed=21)
    # Ebony fingerboard angled upward along body center
    fb_pts = []
    for lx, ly in ((-28, -320), (28, -320), (36, 40), (-36, 40)):
        fb_pts.append((cx + (lx * ca - ly * sa) * s, cy + (lx * sa + ly * ca) * s))
    pl.add_poly(fb_pts, "#1F1B1A", "#38312E", group_id=21, stroke_r=11.0, angle_deg=108.0, run_out=0.05, seed=22)
    # Carved maple bridge crosswise under bow path
    br_pts = []
    for lx, ly in ((-65, 92), (65, 92), (58, 112), (-58, 112)):
        br_pts.append((cx + (lx * ca - ly * sa) * s, cy + (lx * sa + ly * ca) * s))
    pl.add_poly(br_pts, "#E6CE9E", "#B6935E", group_id=22, stroke_r=8.0, angle_deg=18.0, run_out=0.02, seed=23)
    # Tailpiece below bridge anchoring the 4 strings
    tp_pts = []
    for lx, ly in ((-14, 175), (14, 175), (26, 330), (-26, 330)):
        tp_pts.append((cx + (lx * ca - ly * sa) * s, cy + (lx * sa + ly * ca) * s))
    pl.add_poly(tp_pts, "#1C1817", "#342E2B", group_id=24, stroke_r=9.0, angle_deg=108.0, run_out=0.04, seed=29)
    # Two curved S-shape f-hole cutouts flanking the bridge
    for side in (-1.0, 1.0):
        fh = []
        for lx, ly in ((side * 86, 45), (side * 102, 75), (side * 96, 130), (side * 116, 165), (side * 98, 172), (side * 78, 130), (side * 84, 75), (side * 70, 48)):
            fh.append((cx + (lx * ca - ly * sa) * s, cy + (lx * sa + ly * ca) * s))
        pl.add_poly(fh, "#18120E", "#2C211A", group_id=23, stroke_r=6.0, angle_deg=108.0, run_out=0.02, seed=24 + int(side + 2))
    pl.build(chroma=0.0)
    return pl


def _build_square_plate(w: int, h: int, chroma: float) -> ImpastoPlate:
    """Extreme-wide Italianate/European cobblestone plaza with sky gradient bands, facades, lamps & reflection dab stacks."""
    pw, ph = int(round(w * 1.38)), int(round(h * 1.38))
    pl = ImpastoPlate(pw, ph, bg_col=SKY_TOP)
    pl.scale = min(w / 1920.0, h / 1080.0)
    s = pl.scale
    # Sunset-planned sky bands (three calm coarse stroke bands, grey=0 removes chroma cleanly)
    pl.add_rect(0, 0, pw, ph * 0.22, SKY_TOP, "#4E6A96", group_id=1, stroke_r=56.0, angle_deg=-5.0, spec=0.12, seed=10)
    pl.add_rect(0, ph * 0.20, pw, ph * 0.20, SKY_MID, "#E6B48E", group_id=1, stroke_r=52.0, angle_deg=-3.0, spec=0.12, seed=20)
    pl.add_rect(0, ph * 0.36, pw, ph * 0.16, SKY_LOW, "#F6E2B0", group_id=1, stroke_r=46.0, angle_deg=-2.0, spec=0.14, seed=30)

    # Distant center stone archway & receding street (group 2)
    arch_x = pw * 0.50
    pl.add_rect(arch_x - 210 * s, ph * 0.29, 420 * s, ph * 0.27, "#A8907C", "#7F6D5F", group_id=2, stroke_r=30.0, angle_deg=88.0, spec=0.15, seed=40)
    pl.add_poly(
        [(arch_x - 75 * s, ph * 0.56), (arch_x - 75 * s, ph * 0.39), (arch_x, ph * 0.34), (arch_x + 75 * s, ph * 0.39), (arch_x + 75 * s, ph * 0.56)],
        "#687CA8",
        "#F5D99B",
        group_id=3,
        stroke_r=18.0,
        angle_deg=-10.0,
        spec=0.16,
        seed=50,
    )

    # Left & Right multi-plane ochre & rose facades framing the square
    pl.add_rect(0, ph * 0.10, pw * 0.28, ph * 0.48, FACADE_OCHRE, "#B67C46", group_id=4, stroke_r=40.0, angle_deg=86.0, spec=0.16, seed=60)
    pl.add_rect(pw * 0.26, ph * 0.18, pw * 0.14, ph * 0.38, FACADE_ROSE, "#9B645A", group_id=5, stroke_r=34.0, angle_deg=88.0, spec=0.16, seed=70)
    pl.add_rect(pw * 0.61, ph * 0.17, pw * 0.15, ph * 0.39, FACADE_OCHRE, "#C48A52", group_id=6, stroke_r=34.0, angle_deg=92.0, spec=0.16, seed=80)
    pl.add_rect(pw * 0.74, ph * 0.08, pw * 0.26, ph * 0.50, FACADE_ROSE, "#A06256", group_id=7, stroke_r=42.0, angle_deg=94.0, spec=0.16, seed=90)

    # Viridian shutters & red cafe awning (signature Afremov accents!)
    for wx in (pw * 0.14, pw * 0.21, pw * 0.66, pw * 0.81):
        for wy in (ph * 0.20, ph * 0.33):
            pl.add_rect(wx, wy, 48 * s, 72 * s, "#F8D878", "#E68E36", group_id=8, stroke_r=14.0, angle_deg=0.0, spec=0.22, seed=int(wx))
            pl.add_rect(wx - 22 * s, wy, 20 * s, 72 * s, SHUTTER_GREEN, "#295248", group_id=8, stroke_r=10.0, angle_deg=90.0, spec=0.18, seed=int(wx) + 3)
            pl.add_rect(wx + 50 * s, wy, 20 * s, 72 * s, SHUTTER_GREEN, "#295248", group_id=8, stroke_r=10.0, angle_deg=90.0, spec=0.18, seed=int(wx) + 7)
    pl.add_poly(
        [(pw * 0.11, ph * 0.45), (pw * 0.33, ph * 0.45), (pw * 0.36, ph * 0.51), (pw * 0.08, ph * 0.51)],
        AWNING_RED,
        "#8B211A",
        group_id=8,
        stroke_r=18.0,
        angle_deg=-6.0,
        spec=0.20,
        seed=120,
    )

    # Streetlamp posts + glowing warm globes
    lamps = [(pw * 0.29, ph * 0.31), (pw * 0.42, ph * 0.36), (pw * 0.58, ph * 0.36), (pw * 0.72, ph * 0.30)]
    for idx, (lx, ly) in enumerate(lamps):
        pl.add_rect(lx - 5 * s, ly, 10 * s, ph * 0.55 - ly, "#1C212A", "#384152", group_id=10, stroke_r=7.0, angle_deg=90.0, spec=0.22, seed=200 + idx)
        for ring in range(6):
            ang = ring * 60.0
            pl.strokes.append(make_stroke(lx, ly - 10 * s, 28 * s, 18 * s, ang, "#FFF2B2", LAMP_WARM, group_id=0, height=1.35, spec=0.32, run_out=0.10, seed=220 + idx * 10 + ring))

    # Wet Cobblestone Square Ground (group 9, high wet specularity!)
    pl.add_rect(0, ph * 0.54, pw, ph * 0.46, COBBLE_MID, COBBLE_DARK, group_id=9, stroke_r=30.0, angle_deg=2.0, spec=0.29, run_out=0.22, seed=300)
    # Curved radial cobble rows in rich warm/cool impasto chunks
    for r_i in range(9):
        yy = lerp(ph * 0.56, ph * 0.96, (r_i / 8.0) ** 1.15)
        n_stones = 16 + r_i * 2
        for c_i in range(n_stones):
            xx = (c_i + 0.5 * (r_i % 2)) * (pw / n_stones)
            sc = COBBLE_HI if (r_i + c_i) % 3 == 0 else (COBBLE_MID if (r_i + c_i) % 2 else COBBLE_DARK)
            c2 = "#8C7876" if r_i > 3 and (c_i % 5 == 0) else "#364058"
            pl.strokes.append(
                make_stroke(
                    xx,
                    yy,
                    (54 + r_i * 5) * s,
                    (18 + r_i * 2) * s,
                    (hash1(r_i * 31 + c_i) - 0.5) * 14.0,
                    sc,
                    c2,
                    skew=0.32,
                    group_id=9,
                    alpha=0.82,
                    height=0.95 + 0.4 * hash1(r_i * 19 + c_i),
                    spec=0.30,
                    run_out=0.24,
                    seed=500 + r_i * 40 + c_i,
                )
            )

    # Explicit stacks of short horizontal wet knife reflections under each streetlamp & window!
    for idx, (lx, _) in enumerate(lamps):
        pl.add_wet_reflection_stack(lx, ph * 0.56, ph * 0.93, 62.0, LAMP_WARM, "#EA8C44", group_id=9, seed=700 + idx * 50)
    for wx in (pw * 0.16, pw * 0.68, pw * 0.83):
        pl.add_wet_reflection_stack(wx, ph * 0.58, ph * 0.88, 52.0, "#EAB866", "#788BB0", group_id=9, seed=900 + int(wx))

    pl.build(chroma=chroma)
    return pl


def _build_puddle_cu_plate(w: int, h: int) -> ImpastoPlate:
    pw, ph = int(round(w * 1.38)), int(round(h * 1.38))
    pl = ImpastoPlate(pw, ph, bg_col="#272D38")
    pl.scale = min(w / 1920.0, h / 1080.0)
    s = pl.scale
    # Upper blurred arcade foot wall + warm grey stone plinth
    pl.add_rect(0, 0, pw, ph * 0.48, "#6E7686", "#4B5260", group_id=2, stroke_r=38.0, angle_deg=-4.0, spec=0.18, seed=10)
    # Wet cobble ground with reflective puddle sheen in foreground
    pl.add_rect(0, ph * 0.46, pw, ph * 0.54, "#3A4252", "#262B36", group_id=9, stroke_r=32.0, angle_deg=2.0, spec=0.32, seed=20)
    # Oval glossy rain puddle pool at bottom-center (group 14)
    pts = []
    cx, cy = pw * 0.52, ph * 0.72
    for k in range(28):
        a = k * TAU / 28.0
        pts.append((cx + math.cos(a) * 320 * s, cy + math.sin(a) * 85 * s))
    pl.add_poly(pts, "#5D6980", "#8CA0BA", group_id=14, stroke_r=22.0, angle_deg=0.0, spec=0.38, run_out=0.18, seed=30)
    pl.add_wet_reflection_stack(cx - 80 * s, cy - 30 * s, cy + 55 * s, 90.0, "#B8C4D8", "#6C7890", group_id=14, seed=40)
    pl.build(chroma=0.0)
    return pl


def _build_overhead_plate(w: int, h: int) -> ImpastoPlate:
    """Square overscanned cobble ground plate with organic overlapping radial cobbles."""
    side = int(round(w * 1.38))
    pl = ImpastoPlate(side, side, bg_col="#1E2430")
    pl.scale = min(w / 1920.0, h / 1080.0)
    s = pl.scale
    cx, cy = side * 0.5, side * 0.5
    pl.add_rect(0, 0, side, side, "#262D3B", "#364054", group_id=9, stroke_r=42.0, angle_deg=8.0, spec=0.28, seed=10)
    # Dense organic overlapping concentric plaza stones
    for ring in range(1, 16):
        rad = ring * 74.0 * s
        n_st = 16 + ring * 6
        for k in range(n_st):
            a = (k + (ring % 2) * 0.5) * (TAU / n_st)
            sx = cx + math.cos(a) * rad + (hash1(ring * 19 + k) - 0.5) * 14 * s
            sy = cy + math.sin(a) * rad + (hash1(ring * 23 + k) - 0.5) * 14 * s
            col = "#4E5A72" if (ring + k) % 3 == 0 else ("#3A4458" if k % 2 else "#5E6B84")
            pl.strokes.append(
                make_stroke(
                    sx,
                    sy,
                    78 * s,
                    38 * s,
                    math.degrees(a) + 90.0 + (hash1(ring * 11 + k) - 0.5) * 10.0,
                    col,
                    "#2A3140",
                    skew=0.24,
                    group_id=9,
                    alpha=0.86,
                    height=1.05,
                    spec=0.28,
                    run_out=0.20,
                    seed=1000 + ring * 70 + k,
                )
            )
    pl.build(chroma=1.0)
    return pl


def _build_end_card_plate(w: int, h: int) -> ImpastoPlate:
    pw, ph = int(round(w * 1.38)), int(round(h * 1.38))
    pl = ImpastoPlate(pw, ph, bg_col="#18264A")
    pl.scale = min(w / 1920.0, h / 1080.0)
    pl.add_rect(0, 0, pw, ph, "#1A2950", "#2A3E72", group_id=1, stroke_r=54.0, angle_deg=-12.0, spec=0.18, seed=777)
    pl.build(chroma=1.0)
    return pl


def _get_plate(w: int, h: int, name: str):
    key = (w, h)
    entry = _RES_CACHE.setdefault(key, {})
    if name not in entry:
        if name == "painter":
            entry[name] = ImpastoFramePainter(w, h)
        elif name == "cello_cu":
            entry[name] = _build_cello_cu_plate(w, h)
        elif name == "square_grey":
            entry[name] = _build_square_plate(w, h, chroma=0.0)
        elif name == "square_colour":
            entry[name] = _build_square_plate(w, h, chroma=1.0)
        elif name == "puddle_cu":
            entry[name] = _build_puddle_cu_plate(w, h)
        elif name == "overhead":
            entry[name] = _build_overhead_plate(w, h)
        elif name == "endcard":
            entry[name] = _build_end_card_plate(w, h)
    return entry[name]


# ---------------------------------------------------------------------------
# DYNAMIC KNIFE ACTOR RIGS (Cellist IK, Faces, Umbrellas, Pedestrians, Ribbons, Rain, Title)
# ---------------------------------------------------------------------------

def _append_knife_segment(
    strokes: list,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    width: float,
    c1: Color,
    c2: Color | None = None,
    *,
    height: float = 1.25,
    spec: float = 0.22,
    run_out: float = 0.08,
    seed: int = 1,
) -> None:
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 1.5:
        return
    ang = math.degrees(math.atan2(dy, dx))
    n = max(1, int(math.ceil(ln / max(6.0, width * 1.1))))
    seg_l = (ln / n) * 1.25
    for k in range(n):
        u = (k + 0.5) / n
        strokes.append(
            make_stroke(
                lerp(x0, x1, u),
                lerp(y0, y1, u),
                max(seg_l, width * 1.4),
                width,
                ang,
                c1,
                c2,
                skew=0.14,
                group_id=0,
                height=height,
                spec=spec,
                run_out=run_out,
                seed=seed + k * 7,
            )
        )


def _draw_umbrella_strokes(
    strokes: list,
    cx: float,
    cy: float,
    r: float,
    color: Color,
    open_p: float,
    *,
    top_down: bool = True,
    spin_ang: float = 0.0,
    tilt: float = 0.0,
    chroma: float = 1.0,
    seed: int = 1,
) -> None:
    if open_p <= 0.04:
        return
    op = eo(clamp(open_p))
    bounce = 1.0 + 0.14 * math.sin(clamp(open_p) * math.pi) if open_p < 0.98 else 1.0
    rad = r * op * bounce
    rgb = parse_color(color)[:3]
    dark = _rgb_scale(rgb, 0.72)
    hi = _rgb_scale(rgb, 1.20)
    if top_down:
        # Outer smooth circular-scalloped rim ring + inner 8 gore petals so silhouette has zero awkward gaps
        for k in range(16):
            a = spin_ang + k * (TAU / 16.0)
            lit = math.cos(a + 2.3) > 0.0
            rx = cx + math.cos(a) * rad * 0.68
            ry = cy + math.sin(a) * rad * 0.68 * 0.92
            strokes.append(
                make_stroke(
                    rx,
                    ry,
                    rad * 0.62,
                    rad * 0.44,
                    math.degrees(a) + 90.0,
                    hi if lit else rgb,
                    rgb if lit else dark,
                    skew=0.14,
                    height=1.42,
                    spec=0.25,
                    run_out=0.04,
                    seed=seed + k * 3,
                )
            )
        for k in range(8):
            a = spin_ang + k * (TAU / 8.0)
            gx = cx + math.cos(a) * rad * 0.42
            gy = cy + math.sin(a) * rad * 0.42 * 0.92
            lit = math.cos(a + 2.3) > 0.0
            strokes.append(
                make_stroke(
                    gx,
                    gy,
                    rad * 0.74,
                    rad * 0.42,
                    math.degrees(a),
                    hi if lit else rgb,
                    rgb if lit else dark,
                    skew=0.12,
                    height=1.48,
                    spec=0.26,
                    run_out=0.04,
                    seed=seed + 100 + k * 5,
                )
            )
            # Crisp dark rib seam radiating to canopy edge
            strokes.append(
                make_stroke(
                    cx + math.cos(a + TAU / 16.0) * rad * 0.50,
                    cy + math.sin(a + TAU / 16.0) * rad * 0.50 * 0.92,
                    rad * 0.92,
                    max(2.0, rad * 0.045),
                    math.degrees(a + TAU / 16.0),
                    "#1A1D24",
                    height=1.54,
                    run_out=0.0,
                    seed=seed + 200 + k,
                )
            )
        # Ferrule silver/brass center cap
        strokes.append(make_stroke(cx, cy, rad * 0.16, rad * 0.16, 0.0, "#EFE0B4", "#8A7652", height=1.68, spec=0.30, run_out=0.0, seed=seed + 299))
    else:
        # Handle stick & top brass ferrule finial
        _append_knife_segment(strokes, cx, cy - rad * 0.48, cx, cy + rad * 0.58, max(2.8, rad * 0.07), "#2A211B", "#7A5838", height=1.35, run_out=0.0, seed=seed + 300)
        # Side-view dome canopy
        n_gore = 7
        span = rad * 1.95
        for k in range(n_gore):
            u = (k / (n_gore - 1)) - 0.5
            px = cx + u * span * 0.72
            py = cy - math.cos(u * math.pi) * rad * 0.34
            ang = math.degrees(tilt) + u * 36.0
            strokes.append(
                make_stroke(
                    px,
                    py,
                    rad * 0.62,
                    rad * 0.48,
                    ang,
                    hi if u < 0 else rgb,
                    rgb if u < 0 else dark,
                    skew=0.14,
                    height=1.48,
                    spec=0.25,
                    run_out=0.04,
                    seed=seed + k * 11,
                )
            )


def _rgb_scale(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return (
        int(clamp(rgb[0] * factor, 0, 255)),
        int(clamp(rgb[1] * factor, 0, 255)),
        int(clamp(rgb[2] * factor, 0, 255)),
    )


def _draw_cellist_strokes(
    strokes: list,
    cx: float,
    ground_y: float,
    s: float,
    bow_phase: float,
    head_lift: float = 0.0,
    bow_dropped: float = 0.0,
    chroma: float = 0.0,
) -> None:
    """Articulated seated cellist with dark coat, rich wood cello, IK bow arm flipping per note, and face dabs."""
    # Stool & seated legs
    _append_knife_segment(strokes, cx - 26 * s, ground_y - 6 * s, cx - 20 * s, ground_y - 72 * s, 26 * s, "#202530", "#141820", seed=10)
    _append_knife_segment(strokes, cx + 12 * s, ground_y - 4 * s, cx + 8 * s, ground_y - 68 * s, 24 * s, "#222732", "#161A22", seed=20)
    # Coat torso with lit shoulder dab
    _append_knife_segment(strokes, cx - 8 * s, ground_y - 64 * s, cx - 2 * s, ground_y - 168 * s, 54 * s, "#262C38", "#363E4E", height=1.35, seed=30)
    strokes.append(make_stroke(cx - 18 * s, ground_y - 156 * s, 32 * s, 16 * s, -18.0, "#4B566C", "#2C3342", height=1.40, run_out=0.06, seed=35))

    # Expressive Head & Face (brows/eyes/mouth as crisp small dabs)
    hx = cx + 4 * s
    hy = ground_y - 196 * s - head_lift * 7.0 * s
    strokes.append(make_stroke(hx, hy, 34 * s, 28 * s, 84.0, "#D8A886", "#9E6E52", height=1.42, run_out=0.04, seed=40))
    # Dark hair cap
    strokes.append(make_stroke(hx - 4 * s, hy - 14 * s, 30 * s, 14 * s, -12.0, "#241E1C", "#3A2E2A", height=1.45, run_out=0.06, seed=41))
    # Eyes & brows reacting to head_lift
    brow_y = hy - 4 * s - head_lift * 4.0 * s
    strokes.append(make_stroke(hx + 6 * s, brow_y, 12 * s, 3.8 * s, -8.0 * head_lift, "#1B1818", height=1.50, run_out=0.0, seed=42))
    strokes.append(make_stroke(hx + 7 * s, hy + 1 * s, 5 * s, 4.0 * s, 0.0, "#141418", height=1.52, run_out=0.0, seed=43))

    # Cello body (tailpin -> lower bout -> upper bout -> neck -> scroll!)
    _append_knife_segment(strokes, cx + 22 * s, ground_y - 2 * s, cx + 18 * s, ground_y - 36 * s, 4.0 * s, "#9BA4B4", seed=50)
    strokes.append(make_stroke(cx + 16 * s, ground_y - 82 * s, 68 * s, 50 * s, 82.0, "#9E5329", "#C97B3E", height=1.50, spec=0.26, run_out=0.05, seed=51))
    strokes.append(make_stroke(cx + 14 * s, ground_y - 122 * s, 50 * s, 38 * s, 82.0, "#8D4823", "#B96C35", height=1.50, spec=0.26, run_out=0.05, seed=52))
    _append_knife_segment(strokes, cx + 12 * s, ground_y - 144 * s, cx + 10 * s, ground_y - 224 * s, 10 * s, "#3A2318", "#643B24", height=1.48, seed=53)
    strokes.append(make_stroke(cx + 12 * s, ground_y - 228 * s, 14 * s, 12 * s, 25.0, "#8F5028", height=1.55, run_out=0.0, seed=54))
    # Bridge + left hand on fingerboard
    strokes.append(make_stroke(cx + 16 * s, ground_y - 96 * s, 18 * s, 5 * s, 0.0, "#E5CFA2", height=1.58, run_out=0.0, seed=55))
    _append_knife_segment(strokes, cx - 10 * s, ground_y - 158 * s, cx + 10 * s, ground_y - 184 * s, 13 * s, "#2C3340", "#D8A886", height=1.46, seed=56)

    # IK Bow Arm & Horsehair Bow (oscillates back & forth across strings unless dropped onto lap!)
    bow_slide = math.sin(bow_phase) * 52.0 * s * (1.0 - bow_dropped)
    wrist_x = lerp(cx + 38 * s + bow_slide, cx + 12 * s, bow_dropped)
    wrist_y = lerp(ground_y - 96 * s, ground_y - 52 * s, bow_dropped)
    elbow_x = lerp(cx - 24 * s + bow_slide * 0.45, cx - 18 * s, bow_dropped)
    elbow_y = lerp(ground_y - 126 * s, ground_y - 102 * s, bow_dropped)
    _append_knife_segment(strokes, cx - 2 * s, ground_y - 156 * s, elbow_x, elbow_y, 16 * s, "#2A303D", "#3B4354", height=1.46, seed=60)
    _append_knife_segment(strokes, elbow_x, elbow_y, wrist_x, wrist_y, 13 * s, "#323846", "#D8A886", height=1.48, seed=61)
    # Long tapered bow stick + white horsehair
    bx1 = wrist_x - lerp(110.0 * s, 26.0 * s, bow_dropped)
    by1 = wrist_y + lerp(-10.0 * s, 74.0 * s, bow_dropped)
    _append_knife_segment(strokes, wrist_x, wrist_y, bx1, by1, 4.2 * s, "#8F5A32", "#E8D2A4", height=1.58, run_out=0.0, seed=62)


def _draw_commuter_strokes(
    strokes: list,
    x: float,
    ground_y: float,
    scale_f: float,
    walk_phase: float,
    u_col: Color,
    coat_col: Color,
    facing: float = 1.0,
    open_p: float = 1.0,
    seed: int = 1,
) -> None:
    s = scale_f
    stride = math.sin(walk_phase) * 16.0 * s
    _append_knife_segment(strokes, x, ground_y - 54 * s, x + stride, ground_y - 4 * s, 13 * s, "#191D26", seed=seed + 1)
    _append_knife_segment(strokes, x, ground_y - 54 * s, x - stride, ground_y - 4 * s, 13 * s, "#242A36", seed=seed + 2)
    # Tapered raincoat silhouette (hem wider than shoulders) + warm lit rim dab on shoulder
    _append_knife_segment(strokes, x, ground_y - 52 * s, x + facing * 3 * s, ground_y - 110 * s, 44 * s, coat_col, "#181C24", height=1.35, seed=seed + 3)
    _append_knife_segment(strokes, x + facing * 2 * s, ground_y - 108 * s, x + facing * 4 * s, ground_y - 138 * s, 32 * s, coat_col, "#4C586E", height=1.38, seed=seed + 5)
    strokes.append(make_stroke(x - facing * 12 * s, ground_y - 126 * s, 24 * s, 12 * s, -22.0, "#6E7B92", coat_col, height=1.42, run_out=0.04, seed=seed + 6))
    # Head & hair dab
    strokes.append(make_stroke(x + facing * 4 * s, ground_y - 150 * s, 20 * s, 18 * s, 85.0, "#C8A084", "#8F664E", height=1.42, run_out=0.04, seed=seed + 4))
    strokes.append(make_stroke(x + facing * 2 * s, ground_y - 158 * s, 18 * s, 9 * s, 0.0, "#241E1C", height=1.45, run_out=0.04, seed=seed + 7))
    if open_p > 0.28:
        _draw_umbrella_strokes(strokes, x + facing * 8 * s, ground_y - 168 * s, 68.0 * s, u_col, open_p, top_down=False, tilt=facing * 0.14, seed=seed + 10)
    else:
        # Folded umbrella held neatly angled at the walker's side!
        _append_knife_segment(strokes, x + facing * 16 * s, ground_y - 118 * s, x + facing * 34 * s, ground_y - 46 * s, 12 * s, u_col, "#1A1D24", height=1.48, run_out=0.02, seed=seed + 11)


def _draw_rain_strokes(strokes: list, w: int, h: int, t: float, count: int = 58, frozen: bool = False, fade: float = 1.0) -> None:
    if fade <= 0.04:
        return
    s = min(w / 1920.0, h / 1080.0)
    tt = t if not frozen else 31.21
    for k in range(count):
        rx = ((hash1(k * 17) * w + tt * (185.0 + (k % 5) * 32.0) * s) % (w + 120 * s)) - 60 * s
        ry = ((hash1(k * 29) * h + tt * (720.0 + (k % 7) * 85.0) * s) % (h + 120 * s)) - 60 * s
        ln = (38.0 + (k % 4) * 14.0) * s
        strokes.append(
            make_stroke(
                rx,
                ry,
                ln,
                3.2 * s,
                104.0,
                "#B8C8DC",
                "#7D90A8",
                skew=0.0,
                alpha=0.42 * fade,
                height=0.55,
                spec=0.28,
                run_out=0.18,
                seed=8000 + k,
            )
        )


def _draw_sound_ribbon_strokes(
    strokes: list,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    t: float,
    progress: float,
    s: float,
    c1: Color = "#F4BC2A",
    c2: Color = "#DC2F28",
    amp: float = 28.0,
    seed: int = 500,
) -> tuple[float, float]:
    p = clamp(progress)
    if p <= 0.02:
        return x0, y0
    steps = 18
    lim = max(2, int(round(steps * p)))
    last_x, last_y = x0, y0
    for k in range(lim):
        u = k / float(steps)
        px = lerp(x0, x1, u)
        py = lerp(y0, y1, u) + math.sin(u * 9.0 - t * 5.2) * amp * s * math.sin(u * math.pi)
        if k > 0:
            ang = math.degrees(math.atan2(py - last_y, px - last_x))
            col = c1 if k % 2 == 0 else c2
            strokes.append(
                make_stroke(
                    (px + last_x) * 0.5,
                    (py + last_y) * 0.5,
                    max(24.0 * s, math.hypot(px - last_x, py - last_y) * 1.45),
                    (11.0 + 4.0 * math.sin(u * math.pi)) * s,
                    ang,
                    col,
                    c1,
                    skew=0.25,
                    alpha=0.90,
                    height=1.55,
                    spec=0.26,
                    run_out=0.12,
                    seed=seed + k,
                )
            )
        last_x, last_y = px, py
    return last_x, last_y


def _stamp_knife_title(strokes: list, w: int, h: int, lt: float) -> None:
    """Title strokes laid in across grey sky (3.1-4.1s), then carried downward by rain (5.4-6.9s)."""
    s = min(w / 1920.0, h / 1080.0)
    app = eo(seg(lt, 0.35, 1.35))
    wash = seg(lt, 2.75, 4.35)
    if app <= 0.01 or wash >= 0.99:
        return
    drift_y = wash * wash * 195.0 * s
    fade = 1.0 - wash
    # Double-row warm ivory/cream sculpted knife backing centered cleanly behind both title lines
    cx = w * 0.50
    cy = h * 0.206 + drift_y
    n_slabs = 10
    vis = int(math.ceil(n_slabs * app))
    for k in range(vis):
        sx = lerp(cx - 280 * s, cx + 280 * s, k / (n_slabs - 1))
        for row_off in (-26.0 * s, 24.0 * s):
            sy = cy + row_off + ((k % 2) - 0.5) * 10 * s + wash * (hash1(k + 91) * 45.0 * s)
            strokes.append(
                make_stroke(
                    sx,
                    sy,
                    124 * s,
                    68 * s,
                    -8.0 + (k % 3) * 4.0,
                    "#ECE4CF",
                    "#CBC3B0",
                    skew=0.32,
                    alpha=0.88 * fade,
                    height=1.58,
                    spec=0.20,
                    run_out=0.24 if wash < 0.1 else 0.55,
                    seed=6100 + k + int(abs(row_off)),
                )
            )


# ---------------------------------------------------------------------------
# MAIN FRAME RENDERER (9 SHOTS, 6 CAMERA MOVES, FULL 39.7s DEMO.md OPUS)
# ---------------------------------------------------------------------------

def render_impasto_film(c: Canvas, t: float, total_dur: float) -> None:
    painter: ImpastoFramePainter = _get_plate(c.w, c.h, "painter")
    s = min(c.w / 1920.0, c.h / 1080.0)
    strokes: list[list[float]] = []

    # Default overcast rainy lighting
    light = (-0.55, -0.60, 0.70)
    norm_str = 3.2
    amb = 0.80
    dif = 0.28
    spec_boost = 1.25
    spec_col = (220, 228, 244)

    # Shot routing matching DEMO.md exact shot table
    if t < 2.65:
        # SHOT 1 (0 - 2.65s): CU cello body + bow, slow push, lone amber sound ribbon washed by rain
        lt = t
        zoom = lerp(1.02, 1.16, eio(lt / 2.65))
        cam_xn, cam_yn = 0.49, 0.51
        painter.load_plate(_get_plate(c.w, c.h, "cello_cu"), cam_x_norm=cam_xn, cam_y_norm=cam_yn, zoom=zoom)
        ca, sa = math.cos(0.32), math.sin(0.32)
        pw, ph = c.w * 1.38, c.h * 1.38
        cx_p, cy_p = pw * 0.48, ph * 0.56

        def _cello_pt(lx: float, ly: float) -> tuple[float, float]:
            px = cx_p + (lx * ca - ly * sa) * s
            py = cy_p + (lx * sa + ly * ca) * s
            return (
                c.w * 0.50 + (px - pw * cam_xn) * zoom,
                c.h * 0.50 + (py - ph * cam_yn) * zoom,
            )

        bow_ph = lt * (TAU / (2.0 * BEAT_A))
        # 4 taut silver cello strings aligned strictly along neck -> bridge -> tailpiece
        for sk in range(4):
            off = (sk - 1.5) * 9.5
            sx0, sy0 = _cello_pt(off * 0.65, -310.0)
            sx1, sy1 = _cello_pt(off * 1.05, 195.0)
            _append_knife_segment(strokes, sx0, sy0, sx1, sy1, 2.7 * s * zoom, "#DDE2EC", "#8B93A4", height=1.60, run_out=0.0, seed=80 + sk * 5)
        # Left hand fingers gripping ebony neck
        lhx, lhy = _cello_pt(-6.0, -210.0)
        strokes.append(make_stroke(lhx, lhy, 46 * s * zoom, 28 * s * zoom, 18.0, "#C99F84", "#8F654E", height=1.64, run_out=0.03, seed=96))
        # Animated foreground horsehair bow across strings perpendicular to neck
        bx0, by0 = _cello_pt(math.sin(bow_ph) * 115.0, 26.0)
        b_dx = ca * 255.0 * s * zoom
        b_dy = sa * 255.0 * s * zoom
        _append_knife_segment(strokes, bx0 - b_dx, by0 - b_dy, bx0 + b_dx, by0 + b_dy, 9.5 * s * zoom, "#E6D2A2", "#784C2C", height=1.66, spec=0.25, run_out=0.02, seed=101)
        # Only colour in the grey world: amber note ribbon fading out into rain
        rib_fade = 1.0 - seg(lt, 1.85, 2.55)
        if rib_fade > 0.04:
            rx0, ry0 = _cello_pt(0.0, 26.0)
            _draw_sound_ribbon_strokes(strokes, rx0, ry0, c.w * 0.90, c.h * 0.24, lt, seg(lt, 0.35, 1.65), s, c1="#F4BC2A", c2="#EE7A2A", amp=36.0)
        _draw_rain_strokes(strokes, c.w, c.h, t, count=52, fade=1.0)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light, norm_strength=norm_str, amb=amb, dif=dif, spec_boost=spec_boost, spec_col=spec_col)
        c.sync_from_buf()

    elif t < 7.15:
        # SHOT 2 (2.65 - 7.15s): Extreme Wide grey square, paint-over scrape in, slow truck + push, knife-laid title washed by rain
        lt = t - 2.65
        zoom = lerp(1.00, 1.09, eio(lt / 4.5))
        cam_x = lerp(0.47, 0.515, eio(lt / 4.5))
        if lt < 0.38:
            painter.load_plate(_get_plate(c.w, c.h, "cello_cu"), cam_x_norm=0.49, cam_y_norm=0.51, zoom=1.16)
            painter.load_plate(_get_plate(c.w, c.h, "square_grey"), cam_x_norm=cam_x, cam_y_norm=0.50, zoom=zoom, into_alt=True)
            painter.apply_paint_over_from_alt(eo(lt / 0.38), tilt=0.26)
        else:
            painter.load_plate(_get_plate(c.w, c.h, "square_grey"), cam_x_norm=cam_x, cam_y_norm=0.50, zoom=zoom)

        _draw_cellist_strokes(strokes, c.w * 0.35, c.h * 0.72, s * 0.84, lt * (TAU / (2.0 * BEAT_A)), chroma=0.0)
        for idx, (vx, x0, gy, f_dir, sc) in enumerate((
            (115.0, 0.12, 0.78, 1.0, 0.90),
            (-125.0, 0.88, 0.75, -1.0, 0.84),
            (95.0, 0.45, 0.67, 1.0, 0.66),
            (-85.0, 0.74, 0.66, -1.0, 0.62),
        )):
            px = ((x0 * c.w + vx * s * lt) % (c.w * 1.15)) - c.w * 0.08
            _draw_commuter_strokes(strokes, px, c.h * gy, s * sc, lt * 6.5 + idx, "#444B58", "#2B303B", facing=f_dir, seed=300 + idx * 30)

        _stamp_knife_title(strokes, c.w, c.h, lt)
        _draw_rain_strokes(strokes, c.w, c.h, t, count=64, fade=1.0)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light, norm_strength=norm_str, amb=amb, dif=dif, spec_boost=1.35, spec_col=spec_col)
        c.sync_from_buf()

        ta = eo(seg(lt, 0.50, 1.15)) * (1.0 - seg(lt, 2.75, 4.10))
        if ta > 0.03:
            drift_y = seg(lt, 2.75, 4.20) ** 2 * 180.0 * s
            c.text("वर्षा के रंग", c.w * 0.50, c.h * 0.172 + drift_y, size=56, color="#141822", role="hi_serif", bold=True, alpha=ta, track_id="imp_t_hi", shadow=(250, 244, 224, 150))
            c.text("THE COLOUR OF RAIN", c.w * 0.50, c.h * 0.236 + drift_y, size=27, color="#252C38", role="en_serif", bold=True, alpha=ta, track_id="imp_t_en", shadow=(250, 244, 224, 140))

    elif t < 12.18:
        # SHOT 3 (7.15 - 12.18s): Medium cellist push-in through silence; commuters block him; drops bow at 10.3s
        lt = t - 7.15
        zoom = lerp(1.12, 1.32, eio(lt / 5.03))
        painter.load_plate(_get_plate(c.w, c.h, "square_grey"), cam_x_norm=0.41, cam_y_norm=0.56, zoom=zoom)
        bow_drop = eo(seg(t, 10.05, 10.65))
        head_drop = -0.55 * eo(seg(t, 10.15, 10.95))
        _draw_cellist_strokes(strokes, c.w * 0.48, c.h * 0.77, s * 1.48 * zoom * 0.85, t * (TAU / (2.0 * BEAT_A)), head_lift=head_drop, bow_dropped=bow_drop, chroma=0.0)
        for idx, (at_t, dir_s) in enumerate(((0.55, 1.0), (1.85, -1.0), (3.45, 1.0))):
            if at_t <= lt <= at_t + 1.35:
                u = (lt - at_t) / 1.35
                fx = lerp(-0.18 * c.w, 1.18 * c.w, u if dir_s > 0 else 1.0 - u)
                _draw_commuter_strokes(strokes, fx, c.h * 1.04, s * 2.15, lt * 7.2 + idx, "#323742", "#1C2029", facing=dir_s, seed=420 + idx * 30)
        rain_fade = 1.0 - 0.75 * seg(t, 10.30, 11.20)
        _draw_rain_strokes(strokes, c.w, c.h, t, count=48, fade=rain_fade)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light, norm_strength=norm_str, amb=amb, dif=dif, spec_boost=1.20, spec_col=spec_col)
        c.sync_from_buf()

    elif t < 16.66:
        # SHOT 4 (12.18 - 16.66s): Low CU puddle + boot splash -> tilt-up to centered girl -> crimson umbrella anticipation & POP!
        lt = t - 12.18
        tilt = eio(seg(lt, 0.45, 1.85))
        impact_z = 1.0 + 0.08 * eo(seg(lt, 3.08, 3.45))
        cam_y = lerp(0.62, 0.44, tilt)
        painter.load_plate(_get_plate(c.w, c.h, "puddle_cu"), cam_x_norm=0.50, cam_y_norm=cam_y, zoom=impact_z)

        # Boot splash rings at puddle (moves downward cleanly out of frame as camera tilts up)
        sp_p = seg(lt, 0.22, 1.45)
        ry_ring = c.h * lerp(0.70, 0.94, tilt)
        if sp_p > 0.01 and ry_ring < c.h * 1.05:
            for ring_k in range(3):
                rr = (18.0 + eo(clamp(sp_p - ring_k * 0.14)) * 135.0) * s
                for seg_k in range(12):
                    a = seg_k * TAU / 12.0
                    strokes.append(make_stroke(c.w * 0.50 + math.cos(a) * rr, ry_ring + math.sin(a) * rr * 0.28, 22 * s, 6.5 * s, math.degrees(a) + 90.0, "#B8C6DA", "#6B7C96", alpha=0.8 * (1.0 - sp_p), height=1.35, spec=0.32, seed=900 + ring_k * 20 + seg_k))

        # As camera tilts up (tilt 0->1), girl rises cleanly from puddle boots into hero center framing!
        girl_base_y = c.h * lerp(1.06, 0.74, tilt)
        dip = math.sin(seg(lt, 2.05, 3.05) * math.pi) * 28.0 * s
        # Boots + flared grey raincoat + dark hair & rosy cheek
        _append_knife_segment(strokes, c.w * 0.485, girl_base_y - 10 * s, c.w * 0.485, girl_base_y - 68 * s, 16 * s, "#1C2029", seed=956)
        _append_knife_segment(strokes, c.w * 0.515, girl_base_y - 10 * s, c.w * 0.515, girl_base_y - 68 * s, 16 * s, "#242A36", seed=957)
        _append_knife_segment(strokes, c.w * 0.50, girl_base_y - 66 * s + dip * 0.3, c.w * 0.50, girl_base_y - 195 * s + dip, 64 * s, "#2D3340", "#454D5E", height=1.38, seed=960)
        _append_knife_segment(strokes, c.w * 0.50, girl_base_y - 140 * s + dip * 0.6, c.w * 0.50, girl_base_y - 210 * s + dip, 44 * s, "#3A4252", "#556076", height=1.40, seed=962)
        strokes.append(make_stroke(c.w * 0.50, girl_base_y - 226 * s + dip, 32 * s, 28 * s, 82.0, "#E6B498", "#B07A60", height=1.44, run_out=0.04, seed=961))
        strokes.append(make_stroke(c.w * 0.495, girl_base_y - 240 * s + dip, 30 * s, 14 * s, -6.0, "#241D1A", "#382C26", height=1.46, run_out=0.04, seed=963))

        # Closed red bundle before 3.08s (15.26s), then POP! vivid crimson canopy with paint-dab burst!
        open_p = seg(lt, 3.08, 3.42)
        ux, uy = c.w * 0.51, girl_base_y - 275 * s + dip
        if open_p <= 0.04:
            _append_knife_segment(strokes, ux, uy - 48 * s, ux + 8 * s, uy + 55 * s, 18 * s, CADMIUM_RED, "#9A1C16", height=1.55, seed=970)
        else:
            _draw_umbrella_strokes(strokes, ux, uy, 178.0 * s * impact_z, CADMIUM_RED, open_p, top_down=False, seed=980)
            burst_p = seg(lt, 3.08, 4.10)
            if burst_p < 0.96:
                for dk in range(14):
                    ang = dk * (TAU / 14.0)
                    dist = (130.0 + eo(burst_p) * 210.0) * s
                    strokes.append(make_stroke(ux + math.cos(ang) * dist, uy + math.sin(ang) * dist * 0.58, 24 * s * (1.0 - burst_p * 0.55), 10 * s, math.degrees(ang), CADMIUM_RED, "#F4BC2A", alpha=1.0 - burst_p, height=1.52, spec=0.26, seed=990 + dk))

        _draw_rain_strokes(strokes, c.w, c.h, t, count=50, fade=0.85)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light, norm_strength=norm_str, amb=amb, dif=dif, spec_boost=1.30, spec_col=spec_col)
        c.sync_from_buf()

    elif t < 19.39:
        # SHOT 5 (16.66 - 19.39s): Face CU -> lifts bow -> pull-back on 18.03s downbeat as colour pours from cello!
        lt = t - 16.66
        downbeat = seg(t, BEAT0_B, 19.39)
        zoom = lerp(1.38, 1.08, eo(downbeat))
        chroma_spread = eo(downbeat)
        painter.load_plate(_get_plate(c.w, c.h, "square_grey"), cam_x_norm=0.41, cam_y_norm=0.54, zoom=zoom)
        if chroma_spread > 0.02:
            painter.load_plate(_get_plate(c.w, c.h, "square_colour"), cam_x_norm=0.41, cam_y_norm=0.54, zoom=zoom, into_alt=True)
            painter.apply_paint_over_from_alt(chroma_spread * 0.55, tilt=-0.18)

        head_lift = eo(seg(lt, 0.25, 0.95))
        bow_drop = 1.0 - eo(seg(lt, 0.45, 1.25))
        _draw_cellist_strokes(strokes, c.w * 0.46, c.h * 0.80, s * 1.45 * (zoom / 1.2), max(0.0, t - BEAT0_B) * (TAU / (2.0 * BEAT_B)), head_lift=head_lift, bow_dropped=bow_drop, chroma=chroma_spread)
        if downbeat > 0.02:
            for rk, col in enumerate(("#F4BC2A", "#DC2F28", "#2F62C0", "#23906C")):
                _draw_sound_ribbon_strokes(strokes, c.w * 0.48, c.h * 0.62, c.w * 0.96, c.h * (0.28 + rk * 0.13), t + rk, downbeat, s, c1=col, c2="#F7DCA0", amp=38.0, seed=1100 + rk * 30)
        _draw_rain_strokes(strokes, c.w, c.h, t, count=50, fade=0.80)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light, norm_strength=norm_str, amb=lerp(0.80, 0.84, chroma_spread), dif=dif, spec_boost=1.35, spec_col=(244, 228, 200), lum_warmth=chroma_spread * 0.5)
        c.sync_from_buf()

    elif t < 23.48:
        # SHOT 6 (19.39 - 23.48s): Closer wide square, paint-over scrape in, 9 umbrellas pop to full chroma on 132 BPM beats!
        lt = t - 19.39
        zoom = lerp(1.06, 1.14, eio(lt / 4.09))
        if lt < 0.35:
            painter.load_plate(_get_plate(c.w, c.h, "square_grey"), cam_x_norm=0.50, cam_y_norm=0.52, zoom=zoom)
            painter.load_plate(_get_plate(c.w, c.h, "square_colour"), cam_x_norm=0.50, cam_y_norm=0.52, zoom=zoom, into_alt=True)
            painter.apply_paint_over_from_alt(eo(lt / 0.35), tilt=0.22)
        else:
            painter.load_plate(_get_plate(c.w, c.h, "square_colour"), cam_x_norm=0.50, cam_y_norm=0.52, zoom=zoom)

        _draw_cellist_strokes(strokes, c.w * 0.33, c.h * 0.72, s * 0.88, (t - BEAT0_B) * (TAU / (2.0 * BEAT_B)), head_lift=0.8, bow_dropped=0.0, chroma=1.0)

        pop_spots = (
            (0.45, 0.74, 0.90),
            (0.54, 0.77, 0.95),
            (0.64, 0.72, 0.88),
            (0.74, 0.79, 0.98),
            (0.83, 0.74, 0.90),
            (0.59, 0.65, 0.74),
            (0.69, 0.66, 0.75),
            (0.42, 0.64, 0.72),
            (0.79, 0.65, 0.73),
        )
        rib_prog = clamp((lt + 0.25) / 3.85)
        _draw_sound_ribbon_strokes(strokes, c.w * 0.35, c.h * 0.62, c.w * 0.88, c.h * 0.56, t, rib_prog, s, c1="#F4BC2A", c2="#DC2F28", amp=44.0, seed=1400)
        for k, (ux_f, uy_f, sc_f) in enumerate(pop_spots):
            pop_t = 19.39 + k * BEAT_B
            is_lit = t >= pop_t
            local_p = clamp((t - pop_t) / 0.32) if is_lit else 0.0
            u_col = UMBRELLA_CHROMA[k % len(UMBRELLA_CHROMA)] if is_lit else "#555B66"
            pop_bounce = (1.0 + 0.22 * math.sin(local_p * math.pi)) if is_lit else 1.0
            _draw_commuter_strokes(strokes, c.w * ux_f, c.h * uy_f, s * sc_f * pop_bounce, (t * 2.5 if is_lit else 0.0) + k, u_col, "#272C38", facing=-1.0 if k % 2 else 1.0, seed=1500 + k * 25)
            if is_lit and local_p < 0.95:
                for dk in range(5):
                    da = dk * TAU / 5.0 + k
                    dr = eo(local_p) * 58 * s
                    strokes.append(make_stroke(c.w * ux_f + math.cos(da) * dr, c.h * (uy_f - 0.14 * sc_f) + math.sin(da) * dr * 0.6, 16 * s, 7 * s, math.degrees(da), u_col, "#FFF4D2", alpha=1.0 - local_p, height=1.45, seed=1600 + k * 10 + dk))

        _draw_rain_strokes(strokes, c.w, c.h, t, count=54, fade=0.75)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light, norm_strength=norm_str, amb=0.83, dif=dif, spec_boost=1.45, spec_col=(248, 232, 204), lum_warmth=0.45)
        c.sync_from_buf()

    elif t < 31.66:
        # SHOT 7 (23.48 - 31.66s): SIGNATURE OVERHEAD ROTATING + CRANE-OUT WALTZ MANDALA!
        lt = min(t, 31.21) - 23.48
        frozen = t >= 31.21
        dur_dance = 31.21 - 23.48
        u_rot = lt / dur_dance
        rot_rad = u_rot * 1.15
        zoom = lerp(1.30, 0.94, eio(u_rot))
        painter.load_plate(_get_plate(c.w, c.h, "overhead"), cam_x_norm=0.50, cam_y_norm=0.50, zoom=zoom, rot_rad=rot_rad)

        cx, cy = c.w * 0.50, c.h * 0.48
        beat_pulse = 1.0 + 0.08 * math.exp(-(((max(0.0, lt) % (3.0 * BEAT_B))) / 0.18))
        n_trail_steps = 30
        for k in range(8):
            col = UMBRELLA_CHROMA[k % len(UMBRELLA_CHROMA)]
            c_mix = UMBRELLA_CHROMA[(k + 1) % len(UMBRELLA_CHROMA)]
            for tr in range(n_trail_steps):
                past_lt = lerp(0.0, lt, tr / float(n_trail_steps))
                p_ang = k * (TAU / 8.0) + past_lt * 0.88 - rot_rad * 0.45 + 0.28 * math.sin(past_lt * 2.1 + k)
                p_rad = lerp(345.0 * s, 215.0 * s, past_lt / dur_dance) * (1.0 + 0.10 * math.sin(past_lt * 3.1 + k * 0.8)) * (zoom / 1.05)
                tx = cx + math.cos(p_ang) * p_rad
                ty = cy + math.sin(p_ang) * p_rad
                trail_fade = 0.35 + 0.62 * (tr / float(n_trail_steps))
                strokes.append(
                    make_stroke(
                        tx,
                        ty,
                        42 * s * (zoom / 1.05),
                        19 * s * (zoom / 1.05),
                        math.degrees(p_ang) + 90.0,
                        col,
                        c_mix,
                        skew=0.30,
                        alpha=0.72 * trail_fade,
                        height=1.22,
                        spec=0.30,
                        run_out=0.22,
                        seed=2200 + k * 50 + tr,
                    )
                )

        for k in range(8):
            col = UMBRELLA_CHROMA[k % len(UMBRELLA_CHROMA)]
            p_ang = k * (TAU / 8.0) + lt * 0.88 - rot_rad * 0.45 + 0.28 * math.sin(lt * 2.1 + k)
            p_rad = lerp(345.0 * s, 215.0 * s, u_rot) * (1.0 + 0.10 * math.sin(lt * 3.1 + k * 0.8)) * (zoom / 1.05)
            ux = cx + math.cos(p_ang) * p_rad
            uy = cy + math.sin(p_ang) * p_rad
            if not frozen and (lt % (3.0 * BEAT_B)) < 0.35:
                rw = ((lt % (3.0 * BEAT_B)) / 0.35)
                for rk in range(6):
                    ra = rk * TAU / 6.0
                    strokes.append(make_stroke(ux + math.cos(ra) * 78 * s * rw, uy + math.sin(ra) * 78 * s * rw, 16 * s, 4 * s, math.degrees(ra) + 90.0, "#D8E4F8", alpha=0.55 * (1.0 - rw), height=1.15, seed=2900 + k * 10 + rk))
            _draw_umbrella_strokes(strokes, ux, uy, 76.0 * s * beat_pulse * (zoom / 1.05), col, 1.0, top_down=True, spin_ang=p_ang + lt * 0.9, seed=3100 + k * 20)

        _draw_umbrella_strokes(strokes, cx, cy, 86.0 * s * beat_pulse * (zoom / 1.05), CADMIUM_RED, 1.0, top_down=True, spin_ang=-lt * 0.75, seed=3300)
        _draw_rain_strokes(strokes, c.w, c.h, t, count=48, frozen=frozen, fade=0.65)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light, norm_strength=norm_str, amb=0.84, dif=dif, spec_boost=1.45, spec_col=(246, 234, 210), lum_warmth=0.50)
        c.sync_from_buf()

    elif t < 35.75:
        # SHOT 8 (31.66 - 35.75s): Rhyme with Shot 2 extreme wide! Rain stops; grazing sunset raking light sweeps ridges!
        lt = t - 31.66
        zoom = lerp(1.01, 1.14, eio(lt / 4.09))
        painter.load_plate(_get_plate(c.w, c.h, "square_colour"), cam_x_norm=0.50, cam_y_norm=0.49, zoom=zoom)
        rake = 1.0 - 0.55 * eo(seg(lt, 0.8, 3.6))
        light_sunset = (-0.88 * rake - 0.35 * (1.0 - rake), -0.26, 0.36 + 0.35 * (1.0 - rake))
        close_p = 1.0 - 0.85 * eo(seg(lt, 0.6, 2.8))
        _draw_cellist_strokes(strokes, c.w * 0.35, c.h * 0.72, s * 0.88, (t - BEAT0_B) * (TAU / (2.0 * BEAT_B)), head_lift=1.0, bow_dropped=0.0, chroma=1.0)
        for k, (ux_f, uy_f, sc_f) in enumerate(((0.46, 0.75, 0.88), (0.58, 0.72, 0.85), (0.68, 0.76, 0.90), (0.78, 0.73, 0.84), (0.52, 0.67, 0.75))):
            _draw_commuter_strokes(strokes, c.w * ux_f, c.h * uy_f, s * sc_f, 0.4 + k, UMBRELLA_CHROMA[k], "#2A3042", facing=-1.0 if k % 2 else 1.0, open_p=close_p, seed=4100 + k * 25)

        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=light_sunset, norm_strength=3.6, amb=0.86, dif=0.38, spec_boost=2.15, spec_col=(255, 224, 152), lum_warmth=1.0)
        c.sync_from_buf()

    else:
        # SHOT 9 (35.75 - 39.66s): Paint-over into deep ultramarine knife End Card + crimson overhead umbrella dot
        lt = t - 35.75
        if lt < 0.45:
            painter.load_plate(_get_plate(c.w, c.h, "square_colour"), cam_x_norm=0.50, cam_y_norm=0.49, zoom=1.14)
            painter.load_plate(_get_plate(c.w, c.h, "endcard"), cam_x_norm=0.50, cam_y_norm=0.50, zoom=1.0, into_alt=True)
            painter.apply_paint_over_from_alt(eo(lt / 0.45), tilt=-0.22)
        else:
            painter.load_plate(_get_plate(c.w, c.h, "endcard"), cam_x_norm=0.50, cam_y_norm=0.50, zoom=1.0)
        u_app = eo(seg(lt, 0.25, 0.85))
        _draw_umbrella_strokes(strokes, c.w * 0.50, c.h * 0.30, 82.0 * s, CADMIUM_RED, u_app, top_down=True, spin_ang=lt * 0.38, seed=5500)
        painter.stamp_strokes(strokes, chroma=1.0)
        painter.finish(c.buf, light=(-0.55, -0.60, 0.70), norm_strength=3.2, amb=0.86, dif=0.30, spec_boost=1.40, spec_col=(250, 226, 175), lum_warmth=0.4)
        c.sync_from_buf()
        ta = eo(seg(lt, 0.45, 1.05))
        if ta > 0.02:
            c.text("वर्षा के रंग", c.w * 0.50, c.h * 0.53, size=62, color="#F7DCA0", role="hi_serif", bold=True, alpha=ta, track_id="imp_end_hi")
            c.text("The Colour of Rain", c.w * 0.50, c.h * 0.62, size=34, color="#E6E1D6", role="en_serif", bold=False, alpha=ta, track_id="imp_end_en")
            c.text("AN IMPASTO PALETTE-KNIFE STUDY", c.w * 0.50, c.h * 0.74, size=18, color="#DCA064", role="mono", bold=True, alpha=ta * 0.9, track_id="imp_end_sub", pass_check=True)


film.on_frame(render_impasto_film)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
