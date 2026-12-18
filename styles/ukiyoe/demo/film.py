"""Ukiyo-e Woodblock Print (उकियो-ए काष्ठमुद्रण) — Five Views Toward the Mountain."""
from movipy import Film, lerp, seg, eo
from movipy.engines import crafts

STYLE = "ukiyoe"
DUR = 18.0
film = Film(title_hi="पर्वत की ओर", title_en="Toward the Mountain", style=STYLE, dur=DUR, still_t=10.6)

film.cue(0.5, 4.4, "भोर के धान खेत — लकड़ी के ब्लॉक एक-एक कर छपते हैं।", "Dawn rice fields: woodblocks print color by color.")
film.cue(4.8, 8.8, "मेहराबदार पुल और गोल खिड़की से पर्वत पास आता है।", "Across the arched bridge and round window, the peak nears.")
film.cue(9.2, 13.6, "विशाल नीली लहर छपाई की सीमा तोड़कर झाग में बदल जाती है।", "The Prussian-blue wave breaks past the border into white foam.")
film.cue(14.0, 17.8, "पांचवां दृश्य: यात्री टोपी उतारकर लाल पर्वत को प्रणाम करता है।", "Fifth view: hat in hand before the dawn-lit mountain.")

# Hyōshigi opening claps + miyako-bushi bansuri/koto + taiko roll into ma silence (12.6-13.6s)
for k in range(4):
    film.hit("woodblock", at=0.35 + k * 0.45, gain=0.8, pitch=1.35)
for t_n, p in ((1.8, "D4"), (2.6, "Eb4"), (3.4, "G4"), (5.0, "A4"), (5.8, "Bb4"), (6.6, "G4"), (7.4, "Eb4"), (8.2, "D4"), (14.0, "G4"), (15.0, "A4"), (16.0, "D5")):
    film.note(t_n, "koto", p, dur=1.1, vel=0.78, pan=0.1)
    if t_n in (1.8, 5.0, 14.0):
        film.note(t_n, "bansuri", p, dur=1.8, vel=0.48, pan=-0.2)
for k in range(6):
    film.hit("thump", at=9.5 + k * 0.45, gain=0.45 + k * 0.08)
film.hit("ignite", at=12.1, gain=0.85)
for k in range(3):
    film.hit("thump", at=13.7 + k * 0.35, gain=0.85)


def _draw_view_fields(c, t, block_p=1.0):
    s = c.scale
    crafts.ukiyoe_sheet(c)
    if block_p > 0.25:
        c.rect(24 * s, c.h * 0.56, c.w - 48 * s, c.h * 0.26, fill="#8AA152")
        c.polygon([(c.w * 0.15, c.h * 0.82), (c.w * 0.42, c.h * 0.56), (c.w * 0.58, c.h * 0.56), (c.w * 0.72, c.h * 0.82)], fill="#CF9F4A")
    if block_p > 0.5:
        crafts.ukiyoe_mountain(c, c.w * 0.72, c.h * 0.56, w_scale=0.52)
    if block_p > 0.75:
        crafts.ukiyoe_traveller(c, lerp(c.w * 0.22, c.w * 0.42, seg(t, 0.0, 4.0)), c.h * 0.68, t, scale=0.85)
    crafts.ukiyoe_cartouche_label(c, c.w * 0.18, c.h * 0.20, "प्रथम दृश्य", "View I · Dawn Fields")


def _draw_view_bridge_window(c, lt):
    s = c.scale
    crafts.ukiyoe_sheet(c)
    if lt < 2.2:
        # View II: Arched taiko bridge in slanted rain
        c.rect(24 * s, c.h * 0.58, c.w - 48 * s, c.h * 0.24, fill="#4D6F98")
        crafts.ukiyoe_mountain(c, c.w * 0.75, c.h * 0.58, w_scale=0.72)
        c.arc(c.w * 0.48, c.h * 0.68, 260 * s, 195, 345, color="#B8412F", width=16.0 * s)
        crafts.ukiyoe_traveller(c, c.w * 0.48, c.h * 0.51, lt, scale=0.95)
        for k in range(28):
            rx = ((k * 97 + lt * 210) % c.w)
            ry = ((k * 61 + lt * 480) % (c.h * 0.78))
            c.line(rx, ry, rx - 18 * s, ry + 54 * s, color=(35, 31, 28, 120), width=1.6 * s)
        crafts.ukiyoe_cartouche_label(c, c.w * 0.18, c.h * 0.20, "द्वितीय दृश्य", "View II · Rain Bridge")
    else:
        # View III: Teahouse round window framing the closer mountain
        c.rect(24 * s, 20 * s, c.w - 48 * s, c.h - 40 * s, fill="#D8C8A6", stroke="#231F1C", width=3.0 * s)
        wx, wy, wr = c.w * 0.58, c.h * 0.42, 185 * s
        c.circle(wx, wy, wr, fill="#8DB0C6", stroke="#231F1C", width=5.0 * s)
        crafts.ukiyoe_mountain(c, wx + 12 * s, wy + 115 * s, w_scale=0.75)
        crafts.ukiyoe_traveller(c, c.w * 0.24, c.h * 0.62, lt, scale=1.1)
        crafts.ukiyoe_cartouche_label(c, c.w * 0.18, c.h * 0.20, "तृतीय दृश्य", "View III · Window")


def shot_blocks_open(c, lt, sd):
    block_p = seg(lt, 0.2, 2.2)
    _draw_view_fields(c, lt, block_p=block_p)
    ta = eo(seg(lt, 0.8, 1.4)) * (1.0 - seg(lt, sd - 0.5, sd))
    c.text("पर्वत की ओर", c.w * 0.48, c.h * 0.24, size=52, color="#231F1C", role="hi_serif", bold=True, alpha=ta, track_id="uk_t1", shadow=None)
    c.text("TOWARD THE MOUNTAIN", c.w * 0.48, c.h * 0.32, size=26, color="#B8412F", role="en_serif", bold=True, alpha=ta, track_id="uk_t2", shadow=None)


def shot_journey(c, lt, sd):
    _draw_view_bridge_window(c, lt)
    if lt < 0.5:
        slide = 1.0 - eo(lt / 0.5)
        c.rect(0, 0, c.w * slide, c.h, fill="#C9B690", stroke="#231F1C", width=3.0 * c.scale)


def shot_wave_climax(c, lt, sd):
    crafts.ukiyoe_sheet(c)
    if lt < 3.5:
        rise = seg(lt, 0.0, 1.8)
        crash = seg(lt, 2.5, 3.5)
        crafts.ukiyoe_mountain(c, c.w * 0.78, c.h * 0.64, w_scale=0.55)
        crafts.ukiyoe_wave(c, rise_p=rise, crash_p=crash)
        crafts.ukiyoe_traveller(c, c.w * 0.84, c.h * 0.68, lt, scale=0.8)
        crafts.ukiyoe_cartouche_label(c, c.w * 0.18, c.h * 0.18, "चतुर्थ दृश्य", "View IV · Great Sea")
    else:
        # Ma silence: blank washi sheet!
        crafts.ukiyoe_sheet(c)


def shot_reprint_scroll(c, lt, sd):
    s = c.scale
    pull = eo(seg(lt, 1.0, 2.4))
    if pull < 0.08:
        crafts.ukiyoe_sheet(c)
        crafts.ukiyoe_mountain(c, c.w * 0.52, c.h * 0.68, w_scale=1.35, dawn_beni=1.0)
        crafts.ukiyoe_traveller(c, c.w * 0.24, c.h * 0.70, lt, hat_off=True, scale=1.2)
        crafts.ukiyoe_cartouche_label(c, c.w * 0.18, c.h * 0.18, "पंचम दृश्य", "View V · Summit")
    else:
        # Scroll pull-back showing all 5 woodblock views lined side-by-side on dark indigo mount
        c.clear("#161A22")
        c.rect(c.w * 0.04, c.h * 0.26, c.w * 0.92, c.h * 0.44, fill="#C9B690", stroke="#231F1C", width=3.0 * s)
        for idx, (col_bg, col_fg, lbl) in enumerate((("#8AA152", "#1D3A66", "I"), ("#4D6F98", "#B8412F", "II"), ("#D8C8A6", "#1D3A66", "III"), ("#1D3A66", "#FBF6E9", "IV"), ("#EEE2C6", "#B8412F", "V"))):
            px = c.w * (0.07 + idx * 0.175)
            pw = c.w * 0.155
            c.rect(px, c.h * 0.30, pw, c.h * 0.36, fill="#EEE2C6", stroke="#231F1C", width=2.0 * s)
            c.rect(px + 8 * s, c.h * 0.48, pw - 16 * s, c.h * 0.15, fill=col_bg)
            c.polygon([(px + pw * 0.2, c.h * 0.48), (px + pw * 0.55, c.h * 0.34), (px + pw * 0.85, c.h * 0.48)], fill=col_fg)
            c.text(lbl, px + pw * 0.5, c.h * 0.61, size=18, color="#231F1C", role="mono", bold=True, pass_check=True, shadow=None)
        ea = eo(seg(lt, 1.0, 1.5))
        c.text("पर्वत की ओर", c.w * 0.5, c.h * 0.12, size=42, color="#EEE2C6", role="hi_serif", bold=True, alpha=ea, track_id="uk_end_hi")
        c.text("TOWARD THE MOUNTAIN", c.w * 0.5, c.h * 0.20, size=24, color="#E2A45E", role="en_serif", bold=True, alpha=ea, track_id="uk_end_en")


film.scene("open", 4.5, shot_blocks_open)
film.scene("journey", 4.5, shot_journey)
film.scene("wave", 4.4, shot_wave_climax)
film.scene("scroll", 4.6, shot_reprint_scroll)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
