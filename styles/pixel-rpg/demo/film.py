"""16-bit Pixel RPG — The Ember Save Crystal (true 320x180 Bayer-dithered framebuffer scaled 6x nearest-neighbor, protected red scarf)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.cartoons_games import PixelFrameBuffer

STYLE = "pixel-rpg"

film = Film(
    title_hi="अंतिम सेव क्रिस्टल",
    title_en="THE SAVE CRYSTAL",
    style=STYLE,
    dur=18.5,
    still_t=9.4,
)

film.cue(0.4, 4.4, "320×180 पिक्सेल दुनिया — नीले सेव क्रिस्टल के पास यात्री रुकता है।", "320x180 indexed sanctuary — a lone traveler approaches the crystal.")
film.cue(4.8, 9.2, "क्रिस्टल छूते ही पुरानी यादें धूसर 8-बिट रंगों में उतरती हैं।", "Touching the crystal collapses the palette to sepia — only the red scarf stays.")
film.cue(9.6, 13.8, "खोया हुआ साथी सामने दिखता है — स्कार्फ़ का रंग अब भी जीवित है।", "Through fading memories, the protected crimson scarf binds both silhouettes.")
film.cue(14.2, 18.2, "सोलह-बिट सुनहरे रंग लौटते हैं और पत्थर के द्वार खुल जाते हैं।", "Full 16-bit golden hues flood back as the great sanctuary gate opens.")

# Authentic 16-bit pulse + harp-like save-crystal arpeggio
_arp = [60, 64, 67, 71, 74, 71, 67, 64, 57, 60, 64, 67, 72, 67, 64, 60]
for i in range(44):
    t0 = i * 0.40
    if 9.0 <= t0 <= 9.8:
        continue
    p = _arp[i % len(_arp)]
    film.note(t0, "chip", p, dur=0.22, vel=0.40, pan=-0.18 if i % 2 == 0 else 0.18)
    if i % 4 == 0:
        film.note(t0, "bass", p - 24, dur=0.65, vel=0.50)

film.hit("coin_pickup", at=5.0, gain=0.42)
film.hit("bell_chime", at=9.9, gain=0.55)
film.hit("thump", at=14.5, gain=0.55)
film.hit("coin_pickup", at=15.6, gain=0.50)

_SCARF_RED = (232, 42, 54)
_HERO_SPRITE = [
    "...OOOO...",
    "..OBBBBO..",
    "..OBFFBO..",
    "..ORRRRO..",
    ".ORRRRRRO.",
    "..OBBBBO..",
    "..OCCCCO..",
    "..OB..BO..",
]
_PAL_HERO = {
    "O": (20, 18, 32),
    "B": (46, 74, 138),
    "F": (244, 206, 172),
    "R": _SCARF_RED,
    "C": (82, 118, 178),
}


def _draw_rpg_scene(c, t: float, walk_x: int, sepia_amt: float, gate_open: float, show_ally: bool = False) -> None:
    fb = PixelFrameBuffer(320, 180)
    fb.bayer_sky(0, 108, (18, 22, 58), (64, 48, 102), bands=5)
    # Distant dithered mountain peaks
    fb.poly([(0, 108), (48, 66), (98, 108)], fill=(38, 34, 72))
    fb.poly([(80, 108), (154, 54), (228, 108)], fill=(30, 28, 62))
    fb.poly([(204, 108), (272, 70), (320, 108)], fill=(42, 36, 76))
    # Pixel stars
    for i in range(18):
        sx = (i * 53 + 17) % 316
        sy = (i * 29 + 7) % 52
        fb.pix(sx, sy, (240, 240, 255) if i % 3 else (255, 220, 130))
    # Stone sanctuary temple floor & carved pillars
    fb.rect(0, 108, 320, 72, fill=(44, 46, 68))
    for tx in range(0, 320, 16):
        fb.rect(tx, 108, 15, 10, fill=(68, 72, 102), outline=(28, 30, 48))
    for px in (24, 280):
        fb.rect(px, 44, 16, 66, fill=(78, 82, 114), outline=(28, 30, 48))
        fb.rect(px - 2, 40, 20, 6, fill=(104, 108, 144), outline=(28, 30, 48))
    # Great stone sanctuary door in center-right
    door_w = int(28 * (1.0 - gate_open * 0.75))
    fb.rect(224, 58, 32, 50, fill=(16, 12, 24), outline=(28, 30, 48))
    if door_w > 2:
        fb.rect(224, 58, door_w, 50, fill=(116, 108, 134), outline=(34, 30, 48))
    if gate_open > 0.25:
        fb.rect(228, 62, 24, 44, fill=(255, 214, 102))
    # Save crystal pedestal at center (160, 88)
    bob = int(round(math.sin(t * 4.5) * 3))
    fb.rect(148, 96, 24, 12, fill=(88, 94, 128), outline=(24, 24, 40))
    cx, cy = 160, 74 + bob
    fb.poly([(cx, cy - 16), (cx + 10, cy), (cx, cy + 16), (cx - 10, cy)], fill=(64, 232, 255), outline=(20, 42, 72))
    fb.poly([(cx, cy - 12), (cx + 5, cy - 1), (cx, cy + 10), (cx - 3, cy - 1)], fill=(215, 252, 255))
    # Hero sprite + protected red scarf pixel index
    fb.draw_sprite(walk_x, 84, _HERO_SPRITE, _PAL_HERO, scale=3)
    if show_ally:
        fb.draw_sprite(194, 84, _HERO_SPRITE, _PAL_HERO, scale=3, flip_x=True)
    # Apply authentic indexed palette fade while keeping _SCARF_RED intact!
    fb.palette_fade_sepia(sepia_amt, protect_colors=(_SCARF_RED,))
    fb.blit_to(c)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    walk_x = int(52 + 64 * (lt / sd))
    _draw_rpg_scene(c, lt, walk_x, sepia_amt=0.0, gate_open=0.0)
    # Pixel-sharp console top status bar
    c.rect(c.w * 0.06, c.h * 0.06, c.w * 0.28, 66 * s, fill="#14245C", stroke="#F2F4F8", width=4 * s)
    c.text("LV 12 · SAVE SHRINE", c.w * 0.20, c.h * 0.092, size=22, color="#FFE066", role="mono", bold=True, track_id="rpg_lv")
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.36, c.h * 0.06, c.w * 0.58, 92 * s, fill=(20, 36, 92, int(235 * ta)), stroke=(242, 244, 248, int(255 * ta)), width=4 * s)
    c.text("अंतिम सेव क्रिस्टल", c.w * 0.65, c.h * 0.095, size=38, color="#FFFFFF", role="hi_sans", bold=True, alpha=ta, track_id="rpg_t_hi")
    c.text("THE SAVE CRYSTAL · 16-BIT", c.w * 0.65, c.h * 0.135, size=20, color="#FFE066", role="mono", bold=True, alpha=ta, track_id="rpg_t_en")


def scene_memory_fade(c, lt: float, sd: float) -> None:
    sepia = eo(seg(lt, 0.5, 2.5))
    _draw_rpg_scene(c, lt + 4.5, 116, sepia_amt=sepia, gate_open=0.0, show_ally=(lt > 2.2))


def scene_companion(c, lt: float, sd: float) -> None:
    _draw_rpg_scene(c, lt + 9.0, 116, sepia_amt=0.92, gate_open=0.0, show_ally=True)
    # Console RPG prompt badge top center
    s = c.scale
    c.rect(c.w * 0.26, c.h * 0.07, c.w * 0.48, 68 * s, fill="#14245C", stroke="#F2F4F8", width=4 * s)
    c.text("MEMORY SYNCED: SCARF HELD", c.w * 0.50, c.h * 0.105, size=22, color="#FF6B6B", role="mono", bold=True, track_id="rpg_mem")


def scene_gate_open(c, lt: float, sd: float) -> None:
    sepia = 1.0 - eo(seg(lt, 0.1, 1.4))
    gate_u = eo(seg(lt, 1.0, 3.4))
    _draw_rpg_scene(c, lt + 13.5, 116 + int(32 * gate_u), sepia_amt=sepia, gate_open=gate_u, show_ally=False)


film.scene("open", 4.5, scene_open)
film.scene("memory_fade", 4.5, scene_memory_fade)
film.scene("companion", 4.5, scene_companion)
film.scene("gate_open", 5.0, scene_gate_open)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
