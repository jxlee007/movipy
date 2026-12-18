"""Chinese Ink Wash (पारंपरिक स्याही चित्र) — Xieyi ink scroll & flying-white river cut."""
from movipy import Film, cam, fx, lerp, seg, eo, eio
from movipy.engines import crafts

STYLE = "ink-wash"
DUR = 18.0
film = Film(title_hi="तलवार और नदी", title_en="The Swordsman and the River", style=STYLE, dur=DUR, still_t=13.3)

film.cue(0.5, 4.6, "एक बूंद स्याही से पूरा संसार बनता है।", "From one drop of ink, a mountain river unfolds.")
film.cue(5.0, 9.6, "हल्के क़दमों से योद्धा पानी पर दौड़ता है।", "Light on the water, leaving only open ink rings.")
film.cue(10.0, 14.2, "मौन के बाद एक सूखा प्रहार लहर को चीर देता है।", "After silence, one flying-white stroke splits the wave.")
film.cue(14.6, 17.8, "पानी कटता नहीं — वह फिर बह निकलता है।", "Cut water with a sword, and it only flows on.")

# Guqin F-gong pentatonic (F-G-A-C-D) + breathy flute + literal silence before the cut (11.2-12.5s)
for t_n, p, d in ((0.4, "F3", 1.8), (1.8, "A3", 1.6), (3.4, "C4", 1.8), (5.1, "D4", 0.7), (5.8, "F4", 0.7), (6.5, "A4", 0.8), (7.3, "G4", 0.8), (8.1, "D4", 1.0), (9.2, "C3", 1.6), (13.0, "F4", 1.8), (14.6, "C4", 1.8), (16.0, "F3", 2.0)):
    film.note(t_n, "guqin", p, dur=d, vel=0.82, pan=-0.15)
for t_f, p in ((2.6, "A4"), (6.8, "D5"), (14.0, "A4")):
    film.note(t_f, "bansuri", p, dur=1.6, vel=0.52, pan=0.2)
film.hit("thump", at=0.8, gain=0.45)
film.hit("brush", at=12.55, gain=0.95)
film.hit("gong", at=16.4, gain=0.65)


def shot_drop(c, lt, sd):
    crafts.ink_rice_paper(c)
    drop_u = eo(seg(lt, 0.2, 2.2))
    fx.ink_bloom(c, c.w * 0.5, c.h * 0.44, 155.0, drop_u, color="#231F1C", seed=4)
    crafts.ink_sumi_mountains(c, px=-lt * 20.0, reveal=seg(lt, 0.8, 3.2))
    crafts.ink_vermilion_seal(c, c.w * 0.78, c.h * 0.30, size=46, stamp_p=seg(lt, 1.4, 2.0), label="इ")
    ta = eo(seg(lt, 0.8, 1.5)) * (1.0 - seg(lt, sd - 0.5, sd))
    c.text("तलवार और नदी", c.w * 0.24, c.h * 0.28, size=50, color="#191715", role="hi_serif", bold=True, align="left", alpha=ta, track_id="iw_t1", shadow=None)
    c.text("THE SWORDSMAN & THE RIVER", c.w * 0.24, c.h * 0.37, size=24, color="#5A5248", role="en_serif", align="left", alpha=ta, track_id="iw_t2", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.8)


def shot_qinggong(c, lt, sd):
    s = c.scale
    crafts.ink_rice_paper(c)
    px = lt * 95.0
    crafts.ink_sumi_mountains(c, px=px, cy_base=c.h * 0.55, reveal=1.0)
    # Footfall open ink rings on blank water
    for step_t in (0.4, 1.4, 2.4, 3.4, 4.4):
        if lt >= step_t:
            rx = c.w * (0.22 + (step_t / sd) * 0.55)
            crafts.ink_water_ripples(c, rx, c.h * 0.68, lt - step_t)
    hero_x = lerp(c.w * 0.20, c.w * 0.78, eio(lt / sd))
    leap = (lt * 1.0) % 1.0
    crafts.ink_xieyi_swordsman(c, hero_x, c.h * 0.62, lt, leap=leap, pose="glide", scale=1.25)
    # Foreground reeds passing at bottom
    for k in range(5):
        rx = (c.w * (0.18 + k * 0.22) - px * 1.4) % (c.w * 1.2) - 40 * s
        c.polyline([(rx, c.h), (rx + 18 * s, c.h * 0.80)], color=(26, 24, 22, 160), width=3.0 * s)
    fx.post_pass(c, "paper", t=4.5 + lt, grain=0.8)


def shot_wave_silence_cut(c, lt, sd):
    s = c.scale
    crafts.ink_rice_paper(c)
    if lt < 2.2:
        # Threat: low-angle towering ink wave with slow push-in
        z = cam.dolly(lt, 0.0, 2.2, 0.96, 1.06)
        crafts.ink_towering_wave(c, c.w * 0.64, c.h * 0.50, split_p=0.0, scale=1.18 * z)
        crafts.ink_xieyi_swordsman(c, c.w * 0.24, c.h * 0.66, lt, pose="stand", scale=0.95)
    elif lt < 3.4:
        # Hard cut to extreme close-up of straw hat brim + vermilion tassel in literal silence
        c.polygon([(c.w * 0.14, c.h * 0.44), (c.w * 0.52, c.h * 0.20), (c.w * 0.88, c.h * 0.44)], fill=(38, 36, 34, 210), stroke="#171513", width=5.0 * s)
        c.line(c.w * 0.36, c.h * 0.56, c.w * 0.82, c.h * 0.50, color="#171513", width=6.0 * s)
        c.polyline([(c.w * 0.34, c.h * 0.58), (c.w * 0.26, c.h * 0.72), (c.w * 0.18, c.h * 0.80)], color="#B02E22", width=6.5 * s)
    else:
        # Flying-white dry stroke splits the wave!
        slash_p = seg(lt, 3.4, 3.72)
        split_p = seg(lt, 3.62, 5.0)
        crafts.ink_towering_wave(c, c.w * 0.58, c.h * 0.50, split_p=split_p, scale=1.12)
        crafts.ink_xieyi_swordsman(c, c.w * 0.24, c.h * 0.60, lt, pose="strike", scale=1.1)
        pts = [(lerp(c.w * 0.12, c.w * 0.90, k / 18.0), lerp(c.h * 0.58, c.h * 0.28, k / 18.0)) for k in range(19)]
        crafts.ink_loaded_brush(c, pts, base_w=24.0, dry=0.58, alpha=0.92, progress=slash_p)
    fx.post_pass(c, "paper", t=9.0 + lt, grain=0.8)


def shot_scroll_reveal(c, lt, sd):
    s = c.scale
    pull = eo(seg(lt, 0.0, 2.2))
    crafts.ink_rice_paper(c)
    crafts.ink_sumi_mountains(c, px=180.0, cy_base=c.h * 0.54, reveal=1.0)
    crafts.ink_xieyi_swordsman(c, c.w * 0.42, c.h * 0.62, lt, pose="stand", scale=lerp(1.0, 0.65, pull))
    crafts.ink_vermilion_seal(c, c.w * 0.80, c.h * 0.58, size=48, stamp_p=seg(lt, 1.0, 1.8), label="इ")
    if pull > 0.05:
        # Handscroll silk rollers framing the whole painting
        bw = 54 * s * pull
        c.rect(0, 0, c.w, bw, fill="#2A241E", stroke="#C9B690", width=2.0 * s)
        c.rect(0, c.h - bw, c.w, bw, fill="#2A241E", stroke="#C9B690", width=2.0 * s)
        c.rect(0, 0, bw * 0.7, c.h, fill="#4E3B2B", stroke="#C9B690", width=2.0 * s)
        c.rect(c.w - bw * 0.7, 0, bw * 0.7, c.h, fill="#4E3B2B", stroke="#C9B690", width=2.0 * s)
    fx.post_pass(c, "paper", t=14.0 + lt, grain=0.8)


film.scene("drop", 4.5, shot_drop)
film.scene("qinggong", 4.5, shot_qinggong)
film.scene("cut", 5.0, shot_wave_silence_cut)
film.scene("scroll", 4.0, shot_scroll_reveal)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
