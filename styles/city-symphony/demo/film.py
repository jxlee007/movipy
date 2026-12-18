"""City Symphony — Night-to-Dawn Harbor Freight (1.85:1 35mm release print, sodium #D9772F streaks & Day Ring, 3x3 grid, hard stop, page coda)."""
from __future__ import annotations


from movipy import Film
from movipy.engines.edit_doc import draw_symphony_matte_and_ring

STYLE = "city-symphony"

film = Film(
    title_hi="बंदरगाह की भोर · सिम्फनी",
    title_en="HARBOR SYMPHONY · 35MM",
    style=STYLE,
    dur=18.5,
    fps=30,
    still_t=6.6,
)

film.cue(0.4, 4.4, "पैंतीस मिलीमीटर प्रिंट पर रात के राजमार्गों में गाड़ियों की रोशनी नदियाँ बन जाती हैं।", "360-degree shutter time-lapse: sodium expressway headlights merge into rivers.")
film.cue(4.8, 9.2, "तीन गुणा तीन खानों में क्रेन, जहाज़ और लहरें सधे संगीत की ताल पर जगती हैं।", "Additive 3x3 symphony grid lights cell by cell on the sixteenth-note pulse.")
film.cue(9.6, 13.8, "अचानक ठहराव — भाप और एक समुद्री पक्षी बहुत धीमी गति में तैरते हैं।", "Arpeggios brake to one held chord — harbor steam drifts in 0.3x slow motion.")
film.cue(14.2, 18.2, "अंतिम बार पर सख़्त अंधेरा — फिर शांत प्रकाश में बंदरगाह की किताब की एक पंक्ति।", "Hard cut to black on bar downbeat, then one illuminated ledger quote coda.")

# PURE SCORE ONLY (NO SFX, NO narrator clutter per STYLE.md §7 — Philip Glass-inspired additive arpeggios + sudden held chord + hard stop at 14.0s!)
_arp = [57, 60, 64, 69, 64, 60]
for i in range(56):
    t0 = i * 0.25
    if 9.5 <= t0 <= 12.2:
        continue  # Sudden held-chord brake!
    if 13.85 <= t0 <= 14.35:
        continue  # Hard cut to black reverb tail!
    if t0 > 14.4:
        if i % 4 == 0:
            film.note(t0, "woodwind", _arp[i % 4] + 12, dur=0.85, vel=0.36)
        continue
    film.note(t0, "strings", _arp[i % len(_arp)], dur=0.22, vel=0.44, pan=-0.18 if i % 2 == 0 else 0.18)
    if i >= 18:
        film.note(t0, "flute", _arp[(i + 2) % len(_arp)] + 12, dur=0.20, vel=0.36, pan=0.20)
    if i % 4 == 0:
        film.note(t0, "bass", 45 if (i // 4) % 2 == 0 else 41, dur=0.9, vel=0.48)

# Sustained brake chord (maj7) & gentle unresolved coda
film.note(9.6, "pad", 57, dur=2.5, vel=0.46)
film.note(9.6, "pad", 64, dur=2.5, vel=0.38)
film.note(14.5, "pad", 60, dur=3.4, vel=0.35)


def scene_light_river(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#090A0D")
    # Expressways curving toward bay with blended sodium #D9772F & warm white #EDE8DF light streaks
    for lane in range(7):
        ly = c.h * (0.28 + lane * 0.07)
        c.line(0, ly + 40 * s, c.w, ly - 55 * s, color=(217, 119, 47, 50), width=10 * s)
        for streak in range(4):
            sx = ((lt * (180 + lane * 35) + streak * 290) % (c.w + 260)) - 130
            col = "#D9772F" if lane % 2 == 0 else "#EDE8DF"
            c.line(sx, ly + 40 * s - (sx / c.w) * 95 * s, sx + 120 * s, ly + 40 * s - ((sx + 120 * s) / c.w) * 95 * s, color=col, width=4.0 * s)
    # Left-aligned census number + sodium rule
    c.text("14,820 TEU", c.w * 0.22, c.h * 0.22, size=48, color="#EDE8DF", role="en_sans", bold=True, shadow=None, track_id="cs_num")
    c.line(c.w * 0.11, c.h * 0.27, c.w * 0.34, c.h * 0.27, color="#D9772F", width=2.4 * s)
    c.text("रात्रि कंटेनर प्रवाह", c.w * 0.22, c.h * 0.31, size=24, color="#B0AAA0", role="hi_sans", bold=True, shadow=None, track_id="cs_sub")
    draw_symphony_matte_and_ring(c, hour_24=2.0 + lt * 1.4)


def scene_grid_3x3(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#000000")
    order = [4, 1, 7, 3, 5, 0, 8, 2, 6]
    cw, ch = (c.w - 18 * s) / 3.0, (c.h - 170 * s) / 3.0
    n_lit = min(9, int(lt * 3.5) + 1)
    lit_set = set(order[:n_lit])
    for idx in range(9):
        col_i, row_i = idx % 3, idx // 3
        rx, ry = 4 * s + col_i * (cw + 5 * s), 22 * s + row_i * (ch + 5 * s)
        if idx in lit_set:
            c.rect(rx, ry, cw, ch, fill="#121418")
            ph = ((lt * 3.2 + idx * 0.4) % 1.0)
            if idx % 3 == 0:
                # Gantry crane truss & gliding sodium trolley
                c.line(rx + 28 * s, ry + ch * 0.80, rx + 28 * s, ry + ch * 0.28, color="#888278", width=3.0 * s)
                c.line(rx + 18 * s, ry + ch * 0.28, rx + cw - 24 * s, ry + ch * 0.28, color="#D9772F", width=3.0 * s)
                c.circle(rx + (0.25 + 0.55 * ph) * cw, ry + ch * 0.34, 6 * s, fill="#EDE8DF")
            elif idx % 3 == 1:
                # Stacked cargo containers & berth lamps
                for b in range(4):
                    c.rect(rx + (26 + b * 48) * s, ry + ch * 0.56, 40 * s, 22 * s, fill="#383430" if b % 2 else "#52463A", stroke="#D9772F" if b == int(ph * 4) else None, width=1.4 * s)
                c.circle(rx + cw * 0.82, ry + ch * 0.25, 5 * s, fill="#D9772F")
            else:
                # Harbor shipping channel wakes
                c.line(rx + 20 * s, ry + ch * 0.65, rx + cw - 20 * s, ry + ch * 0.42, color="#D9772F", width=2.8 * s)
                c.circle(rx + (0.2 + 0.6 * ph) * cw, ry + ch * (0.65 - 0.23 * ph), 6 * s, fill="#EDE8DF")
        else:
            c.rect(rx, ry, cw, ch, fill="#060709")
    draw_symphony_matte_and_ring(c, hour_24=8.5 + lt * 1.2)


def scene_brake_slow(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#16181D")
    # Slow-motion 0.3x steam puff & hovering harbor gull silhouette (Day Ring frozen & dimmed!)
    drift = lt * 12.0 * s
    for puff in range(5):
        c.circle(c.w * (0.24 + puff * 0.11) + drift * 0.4, c.h * (0.58 - puff * 0.04) - drift * 0.3, (46 + puff * 14) * s, fill=(237, 232, 223, 36))
    gx, gy = c.w * 0.52 + drift * 0.3, c.h * 0.36
    c.polyline([(gx - 34 * s, gy - 8 * s), (gx, gy + 4 * s), (gx + 34 * s, gy - 8 * s)], color="#EDE8DF", width=3.6 * s)
    draw_symphony_matte_and_ring(c, hour_24=14.0, freeze_ring=True)


def scene_stop_and_coda(c, lt: float, sd: float) -> None:
    s = c.scale
    # Hard blackout beat for first 0.55s, then sunlit harbor ledger page & final quote
    if lt < 0.55:
        c.rect(0, 0, c.w, c.h, fill="#000000")
        return
    c.rect(0, 0, c.w, c.h, fill="#101114")
    # Warm side-lit book quote card
    c.rect(c.w * 0.10, c.h * 0.22, c.w * 0.44, c.h * 0.46, fill="#EDE8DF")
    c.rect(c.w * 0.10, c.h * 0.40, c.w * 0.44, 34 * s, fill=(217, 119, 47, 75))
    c.text("“ज्वार हर भोर”", c.w * 0.32, c.h * 0.415, size=26, color="#141210", role="hi_sans", bold=True, shadow=None, track_id="cs_quote")
    c.text("EVERY DAWN LOGS THE TIDE · PORT ALMANAC", c.w * 0.32, c.h * 0.54, size=14, color="#5A4B3C", role="en_sans", bold=True, shadow=None, pass_check=True)
    draw_symphony_matte_and_ring(c, hour_24=18.0 + lt * 0.5)


film.scene("river", 4.5, scene_light_river)
film.scene("grid", 4.5, scene_grid_3x3)
film.scene("brake", 4.5, scene_brake_slow)
film.scene("coda", 5.0, scene_stop_and_coda)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
