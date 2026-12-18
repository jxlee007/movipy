"""Whiteboard Explainer (श्वेतपट्ट व्याख्या) — Einstein in Your Pocket: GPS clocks, magnet & eraser rewind."""
import math
from movipy import Film, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "whiteboard"
DUR = 18.0
film = Film(title_hi="आपकी जेब में आइंस्टीन", title_en="Einstein in Your Pocket", style=STYLE, dur=DUR, still_t=15.6)

film.cue(0.5, 4.3, "आपके फ़ोन की नारंगी पिन ऊपर कक्षा के उपग्रहों से समय मापती है।", "Your orange map pin listens to satellites high in Earth orbit.")
film.cue(4.7, 9.0, "नीली स्याही: कक्षा की घड़ी धरती से रोज़ ३८ माइक्रोसेकंड तेज़ चलती है।", "Blue clock runs faster in orbit: +38 microseconds every single day.")
film.cue(9.4, 13.8, "बिना सुधार के आपकी पिन सड़क से फिसलकर समुद्र में जा गिरती है — रबड़ फिर मिटाता है।", "Without correction, the pin drifts into the sea — until the eraser rewinds.")
film.cue(14.2, 17.8, "कैमरा पीछे हटकर दीवार पर टंगे पूरे श्वेतपट्ट का पाठ दिखाता है।", "Pull back past the aluminium frame to the whole lesson board on the wall.")

# Clockwork 120 BPM woodblock + marimba + magnet click + marker squeak + felt wipe
for k in range(28):
    t_b = 0.5 + k * 0.50
    if 8.5 <= t_b <= 9.2:
        continue  # wall-clock only silence before twist!
    film.note(t_b, "bell" if k % 4 == 0 else "harp", ("D4", "A4", "F#4", "E4")[k % 4], dur=0.45, vel=0.55)
for t_w in (0.5, 1.5, 2.5, 5.2, 6.2, 7.2, 8.6, 8.9, 14.8, 15.6):
    film.hit("woodblock", at=t_w, gain=0.65, pitch=1.2 if t_w < 9.0 else 0.9)
for t_m in (1.2, 4.8, 6.6, 12.6):
    film.hit("marker_squeak", at=t_m, gain=0.65, pitch=1.05)
film.hit("click", at=0.8, gain=0.85)
film.hit("brush", at=11.4, gain=0.85, d=0.45)


def shot_pin_orbit(c, lt, sd):
    s = c.scale
    ps.wb_board_surface(c, sheen_px=lt * 35.0 * s)
    # Drawn phone map + Earth arc & GPS satellite
    c.rect(c.w * 0.16, c.h * 0.44, 150 * s, 230 * s, stroke="#23262C", width=4.0 * s, radius=14.0 * s)
    ps.wb_magnet_pin(c, c.w * 0.235, c.h * 0.54, drop_p=seg(lt, 0.3, 1.0))
    # Orbital arc drawn by floating blue marker
    arc_p = eo(seg(lt, 0.6, 2.8))
    c.arc(c.w * 0.68, c.h * 0.66, 260 * s, 195, lerp(195, 325, arc_p), color="#2A5CB3", width=4.5 * s)
    sx = c.w * 0.68 + math.cos(math.radians(lerp(195, 325, arc_p))) * 260 * s
    sy = c.h * 0.66 + math.sin(math.radians(lerp(195, 325, arc_p))) * 260 * s
    c.rect(sx - 18 * s, sy - 10 * s, 36 * s, 20 * s, fill="#FBFBF9", stroke="#23262C", width=3.0 * s)
    ps.wb_floating_marker(c, sx, sy, ink_col="#2A5CB3", lift=0.25)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("आपकी जेब में आइंस्टीन", c.w * 0.54, c.h * 0.18, size=44, color="#23262C", role="hi_sans", bold=True, alpha=ta, track_id="wb_t1", shadow=None)
    c.text("EINSTEIN IN YOUR POCKET", c.w * 0.54, c.h * 0.27, size=22, color="#D97757", role="mono", bold=True, alpha=ta, track_id="wb_t2", shadow=None)


def shot_dual_clocks(c, lt, sd):
    s = c.scale
    ps.wb_board_surface(c, sheen_px=120 * s + lt * 28.0 * s)
    # Two simultaneous clocks phasing apart: Ground (black) vs Orbit (blue +38 us)
    for idx, (cx, lbl, col, rate) in enumerate(((c.w * 0.30, "GROUND CLOCK", "#23262C", 1.0), (c.w * 0.70, "ORBIT CLOCK (+38 us)", "#2A5CB3", 1.45))):
        cy = c.h * 0.44
        c.circle(cx, cy, 118 * s, stroke=col, width=5.5 * s)
        ang = -math.pi * 0.5 + lt * rate * 1.8
        c.line(cx, cy, cx + math.cos(ang) * 90 * s, cy + math.sin(ang) * 90 * s, color=col, width=4.5 * s)
        c.text(lbl, cx, cy + 150 * s, size=18, color=col, role="mono", bold=True, shadow=None)
    ps.wb_floating_marker(c, c.w * 0.76, c.h * 0.38, ink_col="#2A5CB3", lift=0.15)


def shot_drift_eraser(c, lt, sd):
    s = c.scale
    ps.wb_board_surface(c, sheen_px=240 * s)
    # Street grid on left -> blue ocean on right!
    c.grid(56 * s, color=(35, 38, 44, 42), width=1.4)
    c.rect(c.w * 0.58, 0, c.w * 0.42, c.h * 0.80, fill=(42, 92, 179, 44))
    c.text("SEA · 11 km DRIFT", c.w * 0.78, c.h * 0.24, size=22, color="#2A5CB3", role="mono", bold=True, shadow=None)
    drift = seg(lt, 0.2, 2.0)
    erase = seg(lt, 2.2, 3.6)
    pin_x = lerp(c.w * 0.24, c.w * 0.76, drift * (1.0 - erase))
    # Trail -> wiped to 10% ghost by charcoal felt eraser!
    c.line(c.w * 0.24, c.h * 0.50, c.w * 0.76, c.h * 0.50, color=(217, 119, 87, 36 if erase > 0.3 else 220), width=5.0 * s)
    ps.wb_magnet_pin(c, pin_x, c.h * 0.50, drop_p=1.0)
    if 2.1 <= lt <= 3.9:
        ex = lerp(c.w * 0.78, c.w * 0.22, erase)
        c.rect(ex - 44 * s, c.h * 0.44, 88 * s, 44 * s, fill="#2E323A", stroke="#17191D", width=2.5 * s, radius=6.0 * s)
        c.rect(ex - 26 * s, c.h * 0.45, 52 * s, 14 * s, fill="#D97757")
    if lt > 3.5:
        c.text("+38 us SYNCED ✓", c.w * 0.44, c.h * 0.36, size=26, color="#2A5CB3", role="mono", bold=True, shadow=None)


def shot_wall_board(c, lt, sd):
    s = c.scale
    c.clear("#D8D3CA")
    # Aluminium framed whiteboard + tray on wall showing all 3 summary panels
    bx, by, bw, bh = c.w * 0.08, c.h * 0.09, c.w * 0.84, c.h * 0.66
    c.rect(bx, by, bw, bh, fill="#F7F7F4", stroke="#9CA2AC", width=9.0 * s, radius=4.0 * s)
    c.rect(bx + 20 * s, by + bh, bw - 40 * s, 16 * s, fill="#A8AEB8", stroke="#707580", width=2.0 * s)
    c.circle(c.w * 0.26, c.h * 0.42, 72 * s, stroke="#23262C", width=3.5 * s)
    c.circle(c.w * 0.50, c.h * 0.42, 72 * s, stroke="#2A5CB3", width=3.5 * s)
    c.line(c.w * 0.58, c.h * 0.42, c.w * 0.82, c.h * 0.42, color="#D97757", width=4.0 * s)
    ps.wb_magnet_pin(c, c.w * 0.82, c.h * 0.42, drop_p=1.0)
    c.text("EINSTEIN IN YOUR POCKET · Δt = +38 us/day", c.w * 0.50, c.h * 0.22, size=26, color="#23262C", role="mono", bold=True, pass_check=True, shadow=None)


film.scene("open", 4.7, shot_pin_orbit)
film.scene("clocks", 4.4, shot_dual_clocks)
film.scene("drift", 4.6, shot_drift_eraser)
film.scene("wall", 4.3, shot_wall_board)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
