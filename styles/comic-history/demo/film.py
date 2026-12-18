"""Comic History Cartoon — The Border Island of Veridia (pinned paper puppets, engraved atlas comic panels, slapped map patches)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.canvas import parse_color
from movipy.engines.cartoons_games import draw_brass_pin, draw_engraved_map_bg

STYLE = "comic-history"

film = Film(
    title_hi="वेरिडिया द्वीप का नक्शा",
    title_en="THE BORDER ISLAND",
    style=STYLE,
    dur=18.5,
    still_t=7.6,
)

film.cue(0.4, 4.4, "1871: पीतल के पिन से जुड़े कागज़ी सेनापति नक्शे पर झगड़ते हैं।", "1871: Paper-puppet generals quarrel over a printed archipelago.")
film.cue(4.8, 9.2, "एक नया कागज़ी पैच द्वीप पर चिपका — 'कब्ज़ा' मुहर लग गई!", "Scissors snip and a new paper patch slams onto the island!")
film.cue(9.6, 13.8, "तंग काले पैनल में तूफ़ान आता है — कागज़ के कोने उखड़ने लगते हैं।", "A narrow dark panel brings the storm — taped edges begin to peel.")
film.cue(14.2, 18.2, "दोनों परतें खिसकीं — असल में द्वीप का प्रकाशस्तंभ साझा है।", "Both paper layers part to reveal one shared harbor beacon.")

# Crisp fife-and-snare satirical march + paper-action foley
_march = [55, 59, 62, 64, 62, 59, 57, 55]
for i in range(44):
    t0 = i * 0.42
    if 9.6 <= t0 <= 11.4:
        continue  # somber narrow storm panel drops rhythm
    p = _march[i % len(_march)]
    film.note(t0, "clarinet", p + 12, dur=0.22, vel=0.38, pan=-0.2)
    film.note(t0, "upright_bass", p - 12, dur=0.28, vel=0.45)

film.hit("snip", at=5.0, gain=0.62)
film.hit("press_stamp", at=6.4, gain=0.68)
film.hit("thump", at=9.8, gain=0.58)
film.hit("bell_chime", at=15.0, gain=0.50)


def _draw_puppet_general(c, cx: float, fy: float, coat_col: str, hat_col: str, flip: bool = False) -> None:
    s = c.scale
    dir_x = -1 if flip else 1
    ink = "#241C14"
    # Cardboard body with slight drop shadow
    c.polygon([(cx - 34 * s, fy), (cx - 26 * s, fy - 110 * s), (cx + 26 * s, fy - 110 * s), (cx + 34 * s, fy)], fill=coat_col, stroke=ink, width=3.5 * s)
    # Oversized round paper head + bicorn hat
    c.circle(cx, fy - 142 * s, 32 * s, fill="#F3D8BE", stroke=ink, width=3.5 * s)
    c.circle(cx + 10 * dir_x * s, fy - 148 * s, 4.5 * s, fill=ink)
    c.polygon([(cx - 44 * s, fy - 166 * s), (cx, fy - 200 * s), (cx + 44 * s, fy - 166 * s)], fill=hat_col, stroke=ink, width=3.5 * s)
    # Articulated paper arm pinned with real brass split pin!
    ax, ay = cx + 18 * dir_x * s, fy - 88 * s
    c.polygon([(ax, ay - 9 * s), (ax + 68 * dir_x * s, ay - 16 * s), (ax + 68 * dir_x * s, ay + 6 * s), (ax, ay + 9 * s)], fill=coat_col, stroke=ink, width=3.0 * s)
    draw_brass_pin(c, ax, ay, 7.5 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#E7DEC8")  # comic table page
    px, py, pw, ph = c.w * 0.12, c.h * 0.14, c.w * 0.76, c.h * 0.64
    c.rect(px + 8 * s, py + 8 * s, pw, ph, fill=parse_color("#1E1710", 0.25))
    draw_engraved_map_bg(c, px, py, pw, ph, lt)
    # Central island in sea channel
    ix, iy = c.w * 0.50, c.h * 0.48
    c.polygon([(ix - 66 * s, iy - 12 * s), (ix - 18 * s, iy - 48 * s), (ix + 58 * s, iy - 20 * s), (ix + 48 * s, iy + 36 * s), (ix - 42 * s, iy + 40 * s)], fill="#CBB88A", stroke="#2C2115", width=3.2 * s)
    _draw_puppet_general(c, c.w * 0.28, c.h * 0.68, "#4A6FA5", "#243654", flip=False)
    _draw_puppet_general(c, c.w * 0.72, c.h * 0.68, "#B84336", "#5E1F19", flip=True)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.28, c.h * 0.05, c.w * 0.44, 96 * s, fill=(247, 237, 210, int(245 * ta)), stroke=(36, 28, 20, int(255 * ta)), width=3 * s)
    c.text("वेरिडिया द्वीप", c.w * 0.5, c.h * 0.082, size=42, color="#1D1710", role="hi_sans", bold=True, alpha=ta, track_id="ch_t_hi")
    c.text("THE BORDER ISLAND · 1871", c.w * 0.5, c.h * 0.122, size=20, color="#6B4E31", role="en_serif", bold=True, alpha=ta, track_id="ch_t_en")


def scene_slap(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#E7DEC8")
    # Two-panel comic page spread with cream gutter
    p1x, p1w = c.w * 0.09, c.w * 0.40
    p2x, p2w = c.w * 0.52, c.w * 0.39
    py, ph = c.h * 0.14, c.h * 0.63
    draw_engraved_map_bg(c, p1x, py, p1w, ph, lt)
    draw_engraved_map_bg(c, p2x, py, p2w, ph, lt)
    # Left panel: pinned puppets & island patch slapped down
    _draw_puppet_general(c, p1x + p1w * 0.28, py + ph * 0.86, "#4A6FA5", "#243654", flip=False)
    _draw_puppet_general(c, p1x + p1w * 0.78, py + ph * 0.86, "#B84336", "#5E1F19", flip=True)
    slap = eo(seg(lt, 0.2, 0.75))
    ix, iy = p2x + p2w * 0.50, py + ph * 0.48
    c.polygon([(ix - 92 * s, iy - 40 * s), (ix + 82 * s, iy - 52 * s), (ix + 96 * s, iy + 38 * s), (ix - 74 * s, iy + 52 * s)], fill=parse_color("#C84638", slap), stroke=parse_color("#241C14", slap), width=3.5 * s)
    draw_brass_pin(c, ix - 68 * s, iy - 28 * s, 6.5 * s)
    draw_brass_pin(c, ix + 68 * s, iy + 26 * s, 6.5 * s)
    if lt > 0.7:
        c.rect(ix - 82 * s, iy - 24 * s, 164 * s, 48 * s, stroke="#FFF2D6", width=3 * s)
        c.text("CLAIMED!", ix, iy, size=26, color="#FFF2D6", role="en_sans", bold=True, track_id="ch_clm")


def scene_storm(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#1E1A16")  # narrow serious dark panel register
    px, py, pw, ph = c.w * 0.28, c.h * 0.12, c.w * 0.44, c.h * 0.66
    c.rect(px, py, pw, ph, fill="#2A2724", stroke="#F3E7C8", width=4.5 * s)
    # Stacked peeling map corner
    c.polygon([(px + 60 * s, py + 90 * s), (px + pw - 60 * s, py + 90 * s), (px + pw - 60 * s, py + ph - 90 * s), (px + 60 * s, py + ph - 90 * s)], fill="#C84638", stroke="#120F0C", width=3 * s)
    c.polygon([(px + pw - 130 * s, py + 90 * s), (px + pw - 60 * s, py + 90 * s), (px + pw - 60 * s, py + 165 * s)], fill="#EFE3C6", stroke="#120F0C", width=2.5 * s)
    c.text("PEELING BORDERS", c.w * 0.5, py + ph * 0.55, size=28, color="#F3E7C8", role="en_serif", bold=True, track_id="ch_peel")


def scene_shared(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#E7DEC8")
    px, py, pw, ph = c.w * 0.14, c.h * 0.13, c.w * 0.72, c.h * 0.64
    draw_engraved_map_bg(c, px, py, pw, ph, lt)
    # Shared golden lighthouse on Veridia Island
    lx, ly = c.w * 0.50, py + ph * 0.52
    c.polygon([(lx - 18 * s, ly + 40 * s), (lx - 10 * s, ly - 55 * s), (lx + 10 * s, ly - 55 * s), (lx + 18 * s, ly + 40 * s)], fill="#F7EDD2", stroke="#241C14", width=3.2 * s)
    c.circle(lx, ly - 62 * s, 14 * s, fill="#FFD166", stroke="#241C14", width=2.8 * s)
    c.polygon([(lx, ly - 62 * s), (lx - 180 * s, ly - 105 * s), (lx - 180 * s, ly - 25 * s)], fill=(255, 224, 110, 90))
    c.polygon([(lx, ly - 62 * s), (lx + 180 * s, ly - 105 * s), (lx + 180 * s, ly - 25 * s)], fill=(255, 224, 110, 90))
    draw_brass_pin(c, lx, ly + 22 * s, 8 * s)


film.scene("open", 4.5, scene_open)
film.scene("slap", 4.5, scene_slap)
film.scene("storm", 4.5, scene_storm)
film.scene("shared", 5.0, scene_shared)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
