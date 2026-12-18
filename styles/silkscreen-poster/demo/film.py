"""Silkscreen Travel Poster (सिल्कस्क्रीन पोस्टर) — Around the World: stepped flat inks, off-register slivers, pass stub."""
from __future__ import annotations

from movipy import Film, eo, fx, lerp, seg
from movipy.engines.print_type import draw_paper_stock, draw_registration_marks

STYLE = "silkscreen-poster"
DUR = 18.5
CREAM = "#F4ECE0"
VERMILION = "#D93B2B"
COBALT = "#1B498A"
OCHRE = "#ECA426"
SAGE = "#386E58"
INK = "#161B24"

film = Film(title_hi="धरती का चक्कर", title_en="Around the World", style=STYLE, dur=DUR, still_t=10.8)

film.cue(0.5, 4.4, "पहली छपाई: सिंदूरी सूरज और घर से शून्य किलोमीटर।", "First screen pull: vermilion sun and 0 km from home.")
film.cue(5.0, 9.5, "इस्तांबुल से पेरिस — हर रंग के साथ दूरी बढ़ती गई।", "Istanbul to Paris — each city pulls another flat ink layer.")
film.cue(9.9, 13.8, "उन्नीस हज़ार दो सौ सत्तर किमी पर गोल धरती मुड़ती है।", "At 19,270 km, every road beyond begins pointing back.")
film.cue(14.3, 18.0, "सारे रंग फिर एक हुए — यात्रा पूरी, घर वापस।", "Layers snap into register: 39,630 km, back where it began.")

for k, p in enumerate(("F3", "A3", "C4", "F4", "D4", "C4")):
    film.note(0.5 + k * 0.7, "banjo", p, dur=0.55, vel=0.68, pan=-0.15)
for k, p in enumerate(("F4", "G4", "A4", "C5", "D5", "C5")):
    film.note(5.2 + k * 0.65, "kalimba", p, dur=0.6, vel=0.72, pan=0.2)
for k, p in enumerate(("F3", "C4", "F4", "A4")):
    film.note(14.1 + k * 0.75, "pad", p, dur=2.4, vel=0.45, pan=0.0)

film.hit("press_stamp", at=0.5, gain=0.52)
film.hit("press_stamp", at=5.0, gain=0.58)
film.hit("press_stamp", at=9.7, gain=0.62)
film.hit("gong", at=14.0, f0=174.6, d=1.5, gain=0.45)


def _draw_stub(c, city: str, km: str, day: str) -> None:
    s = c.scale
    sx, sy, sw, sh = c.w * 0.72, c.h * 0.14, c.w * 0.23, c.h * 0.56
    c.rect(sx + 6 * s, sy + 6 * s, sw, sh, fill=INK)
    c.rect(sx, sy, sw, sh, fill=CREAM, stroke=INK, width=3.5 * s)
    c.rect(sx, sy, sw, 68 * s, fill=VERMILION)
    c.text("TRANSIT PASS", sx + sw * 0.5, sy + 34 * s, size=22, color=CREAM, role="mono", bold=True, track_id="stub_hdr", shadow=None)
    c.text(day, sx + sw * 0.5, sy + 128 * s, size=24, color=COBALT, role="mono", bold=True, track_id="stub_day", shadow=None)
    c.text(city, sx + sw * 0.5, sy + 205 * s, size=32, color=INK, role="en_sans", bold=True, track_id="stub_city", shadow=None)
    c.text(km, sx + sw * 0.5, sy + 295 * s, size=36, color=VERMILION, role="mono", bold=True, track_id="stub_km", shadow=None)


def shot_beijing_pull(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, CREAM, "#CFC5B2", seed=41)
    p1 = eo(seg(lt, 0.1, 1.0))
    px, py, pw, ph = 64 * s, 54 * s, c.w * 0.62, c.h * 0.68
    c.rect(px, py, pw, ph, fill="#F3D999", stroke=INK, width=3.5 * s)
    c.rect(px, py + ph * 0.35, pw, ph * 0.25, fill=OCHRE)
    c.circle(px + pw * 0.50, py + ph * 0.34, 98 * s * p1, fill=VERMILION)
    c.rect(px + pw * 0.32 + 4 * s, py + ph * 0.44, pw * 0.36, ph * 0.32, fill=COBALT)
    c.polygon([(px + pw * 0.24, py + ph * 0.44), (px + pw * 0.50, py + ph * 0.26), (px + pw * 0.76, py + ph * 0.44)], fill=COBALT)
    c.rect(px, py + ph * 0.74, pw, ph * 0.26, fill=SAGE)
    _draw_stub(c, "HOME BASE", "0 KM", "DAY 01")
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("धरती का चक्कर", px + pw * 0.5, py + 76 * s, size=48, color=INK, role="hi_sans", bold=True, alpha=ta, track_id="sp_hi", shadow=None)
    c.text("AROUND THE WORLD", px + pw * 0.5, py + 132 * s, size=24, color=VERMILION, role="en_sans", bold=True, alpha=ta, track_id="sp_en", shadow=None)
    fx.post_pass(c, "paper", t=lt, grain=0.35)


def shot_istanbul_paris(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, CREAM, "#CFC5B2", seed=42)
    px, py, pw, ph = 64 * s, 54 * s, c.w * 0.62, c.h * 0.68
    is_paris = lt > 2.3
    c.rect(px, py, pw, ph, fill=COBALT if not is_paris else SAGE, stroke=INK, width=3.5 * s)
    c.circle(px + pw * 0.52, py + ph * 0.34, 150 * s, fill=OCHRE)
    c.circle(px + pw * 0.52, py + ph * 0.34, 96 * s, fill=VERMILION)
    if not is_paris:
        c.circle(px + pw * 0.50, py + ph * 0.58, 120 * s, fill=CREAM)
        c.circle(px + pw * 0.50 + 5 * s, py + ph * 0.58, 114 * s, fill=INK)
        for mx in (px + pw * 0.22, px + pw * 0.78):
            c.rect(mx - 14 * s, py + ph * 0.28, 28 * s, ph * 0.54, fill=INK)
            c.polygon([(mx - 18 * s, py + ph * 0.28), (mx, py + ph * 0.16), (mx + 18 * s, py + ph * 0.28)], fill=VERMILION)
        _draw_stub(c, "ISTANBUL", "7,060 KM", "DAY 09")
    else:
        c.polygon([(px + pw * 0.32, py + ph * 0.88), (px + pw * 0.46, py + ph * 0.16), (px + pw * 0.54, py + ph * 0.16), (px + pw * 0.68, py + ph * 0.88)], fill=INK)
        c.circle(px + pw * 0.50, py + ph * 0.88, 68 * s, fill=OCHRE)
        _draw_stub(c, "PARIS", "8,220 KM", "DAY 14")
    fx.post_pass(c, "paper", t=4.9 + lt, grain=0.35)


def shot_antipode_turn(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, CREAM, "#CFC5B2", seed=43)
    px, py, pw, ph = 64 * s, 54 * s, c.w * 0.62, c.h * 0.68
    c.rect(px, py, pw, ph, fill="#F3D999", stroke=INK, width=3.5 * s)
    slip = lerp(6 * s, 18 * s, eo(seg(lt, 0.0, 2.5)))
    c.rect(px, py + ph * 0.56, pw, ph * 0.44, fill=SAGE)
    c.polygon([(px + pw * 0.44 - slip, py + ph * 0.80), (px + pw * 0.50 - slip, py + ph * 0.14), (px + pw * 0.56 - slip, py + ph * 0.80)], fill=VERMILION)
    c.polygon([(px + pw * 0.44 + slip, py + ph * 0.80), (px + pw * 0.50 + slip, py + ph * 0.14), (px + pw * 0.56 + slip, py + ph * 0.80)], fill=COBALT)
    _draw_stub(c, "FAR SIDE", "19,270 KM", "DAY 28")
    draw_registration_marks(c, VERMILION, COBALT, 8.0, -5.0)
    fx.post_pass(c, "paper", t=9.7 + lt, grain=0.35)


def shot_snap_home(c, lt, sd):
    s = c.scale
    draw_paper_stock(c, CREAM, "#CFC5B2", seed=44)
    snap = eo(seg(lt, 0.1, 0.9))
    px, py, pw, ph = 64 * s, 54 * s, c.w * 0.62, c.h * 0.68
    c.rect(px, py, pw, ph, fill="#1E2A4A", stroke=INK, width=3.5 * s)
    c.rect(px, py + ph * 0.44, pw, ph * 0.24, fill=VERMILION)
    c.circle(px + pw * 0.50, py + ph * 0.44, 108 * s, fill=OCHRE)
    off = (1.0 - snap) * 14 * s
    c.polygon([(px + pw * 0.26 + off, py + ph * 0.52), (px + pw * 0.50 + off, py + ph * 0.28), (px + pw * 0.74 + off, py + ph * 0.52)], fill=SAGE)
    c.rect(px + pw * 0.34, py + ph * 0.52, pw * 0.32, ph * 0.30, fill=CREAM)
    _draw_stub(c, "HOME · DUSK", "39,630 KM", "DAY 42")
    fx.post_pass(c, "paper", t=14.0 + lt, grain=0.35)


film.scene("beijing_pull", 4.9, shot_beijing_pull)
film.scene("istanbul_paris", 4.8, shot_istanbul_paris)
film.scene("antipode_turn", 4.3, shot_antipode_turn)
film.scene("snap_home", 4.5, shot_snap_home)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
