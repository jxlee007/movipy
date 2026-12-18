"""Circuit Board — Solar Microgrid Pulse (30 fps FR-4 solder mask, mitred copper traces, AC/DC/water light flows, gold pads)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.film_light import draw_pcb_board_bg, draw_pcb_trace

STYLE = "circuit-board"

film = Film(
    title_hi="सौर ग्रिड · पल्स पथ",
    title_en="SOLAR MICROGRID · PCB",
    style=STYLE,
    dur=18.5,
    fps=30,
    still_t=10.6,
)

film.cue(0.4, 4.4, "ताँबे और हरी सोल्डर मास्क की सतह पर सौर ऊर्जा सुनहरी धारा बन जाती है।", "Top-down FR-4 board: sunlight enters solar pads as steady amber DC.")
film.cue(4.8, 9.2, "डायमंड इन्वर्टर ब्रिज डीसी को दोलनशील एसी पल्स में बदल देता है।", "Diamond inverter bridge switches steady DC into oscillating AC dashes.")
film.cue(9.6, 13.8, "चौड़ी बस रेखाएँ पल्स को शहर के प्रत्येक सुनहरे पैड तक पहुँचाती हैं।", "45-degree mitred traces route active pulses into city load pads.")
film.cue(14.2, 18.2, "हर पैड चमक उठता है — स्वच्छ ऊर्जा पूरे बोर्ड पर स्थिर होती है।", "Every neighborhood gold pad locks green as the full microgrid glows.")

# 50 Hz mains hum base (G1 = MIDI 31 -> 43) + harmonic plucks + relay clicks
_pcb_seq = [55, 62, 67, 62, 59, 62, 66, 62]
for i in range(44):
    t0 = i * 0.42
    p = _pcb_seq[i % len(_pcb_seq)]
    film.note(t0, "bell", p + 12, dur=0.22, vel=0.36, pan=-0.2 if i % 2 == 0 else 0.2)
    if i % 4 == 0:
        film.note(t0, "sub", 43, dur=0.80, vel=0.45)

for tr in (4.8, 9.6, 14.3):
    film.hit("relay_click", at=tr, gain=0.60)
film.hit("hud_lock", at=15.0, gain=0.45)


def _draw_pad(c, x: float, y: float, lit: bool, label: str = "") -> None:
    s = c.scale
    if lit:
        for rr, a in ((34, 22), (22, 42)):
            c.circle(x, y, rr * s, fill=(255, 190, 84, a))
    c.rect(x - 24 * s, y - 24 * s, 48 * s, 48 * s, fill="#D9B25B", stroke="#F2EEE1", width=1.8 * s, radius=6 * s)
    c.circle(x, y, 8 * s, fill="#05190F")
    if label:
        c.text(label, x, y + 40 * s, size=16, color="#F2EEE1", role="mono", bold=True, shadow=None, pass_check=True)


def _draw_microgrid(c, t: float, ac_on: bool, pads_lit: int) -> None:
    s = c.scale
    draw_pcb_board_bg(c)
    p_sol = (c.w * 0.16, c.h * 0.44)
    p_inv = (c.w * 0.44, c.h * 0.44)
    p_n1 = (c.w * 0.78, c.h * 0.24)
    p_n2 = (c.w * 0.82, c.h * 0.44)
    p_n3 = (c.w * 0.78, c.h * 0.64)
    # 0/45/90-degree mitred traces
    draw_pcb_trace(c, [p_sol, p_inv], mode="dc", u=t, light_col="#FFBE54", width=8.0)
    draw_pcb_trace(c, [p_inv, (c.w * 0.58, c.h * 0.44), (c.w * 0.66, c.h * 0.24), p_n1], mode="ac" if ac_on else "water", u=t, light_col="#FFBE54", width=6.0)
    draw_pcb_trace(c, [p_inv, p_n2], mode="ac" if ac_on else "water", u=t, light_col="#FFBE54", width=6.0)
    draw_pcb_trace(c, [p_inv, (c.w * 0.58, c.h * 0.44), (c.w * 0.66, c.h * 0.64), p_n3], mode="ac" if ac_on else "water", u=t, light_col="#FFBE54", width=6.0)
    # Diamond bridge package at p_inv
    cx, cy = p_inv
    c.polygon([(cx, cy - 52 * s), (cx + 52 * s, cy), (cx, cy + 52 * s), (cx - 52 * s, cy)], fill="#092919", stroke="#F2EEE1", width=2.4 * s)
    c.text("INV-1", cx, cy, size=18, color="#FFBE54", role="mono", bold=True, shadow=None, pass_check=True)
    _draw_pad(c, *p_sol, True, "SOLAR DC")
    _draw_pad(c, *p_n1, pads_lit >= 1, "GRID A")
    _draw_pad(c, *p_n2, pads_lit >= 2, "GRID B")
    _draw_pad(c, *p_n3, pads_lit >= 3, "GRID C")


def scene_dc(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_microgrid(c, lt, ac_on=False, pads_lit=0)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.rect(c.w * 0.54, c.h * 0.08, c.w * 0.38, 108 * s, fill=(5, 25, 15, int(235 * ta)), stroke=(74, 169, 119, int(240 * ta)), width=2.4 * s)
        c.text("सौर ग्रिड · पल्स पथ", c.w * 0.73, c.h * 0.122, size=34, color="#F2EEE1", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="cb_hi")
        c.text("SOLAR MICROGRID · PCB", c.w * 0.73, c.h * 0.17, size=18, color="#D9B25B", role="mono", bold=True, alpha=ta, shadow=None, track_id="cb_en")


def scene_invert(c, lt: float, sd: float) -> None:
    _draw_microgrid(c, lt + 4.5, ac_on=True, pads_lit=1)


def scene_bus(c, lt: float, sd: float) -> None:
    _draw_microgrid(c, lt + 9.0, ac_on=True, pads_lit=2 + (1 if lt > 2.0 else 0))


def scene_lock(c, lt: float, sd: float) -> None:
    _draw_microgrid(c, lt + 13.5, ac_on=True, pads_lit=3)


film.scene("dc", 4.5, scene_dc)
film.scene("invert", 4.5, scene_invert)
film.scene("bus", 4.5, scene_bus)
film.scene("lock", 5.0, scene_lock)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
