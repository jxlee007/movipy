"""Marker on Paper (मार्कर कागज़ पर) — How Far Can You See?: horizon geometry, scribble-out & sheet peel."""
from movipy import Film, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "marker-paper"
DUR = 18.0
film = Film(title_hi="आप कितनी दूर देख सकते हैं?", title_en="How Far Can You See?", style=STYLE, dur=DUR, still_t=11.6)

film.cue(0.5, 4.3, "समुद्र तट से क्षितिज कितनी दूर है? नीला ज्ञात है, लाल अज्ञात।", "Standing on the beach: blue is known, red is the distance d.")
film.cue(4.7, 9.0, "दृष्टि रेखा धरती को समकोण पर छूती है — छोटा h² काटकर d ≈ ४.५ किमी।", "Tangent right angle drops tiny h²: from 1.6 m, d ≈ 4.5 km.")
film.cue(9.4, 13.8, "पन्ना पलटता है: १०० गुना ऊँचाई पर सिर्फ़ १० गुना दूर दिखता है।", "Sheet peel! 100x higher climbs only 10x farther — 357 km from a plane.")
film.cue(14.2, 17.8, "दृष्टि ऊँचाई के वर्गमूल से बढ़ती है — अंतिम लाल घेरा सूत्र बंद करता है।", "Red marker circles the law: distance grows with √(2Rh).")

# 100 BPM D Dorian -> F major bass + woodwind + marker squeaks + page peel
for k, p in enumerate(("D3", "F3", "G3", "A3", "Bb3", "A3", "G3", "F3")):
    film.note(0.5 + k * 0.9, "bass", p, dur=0.75, vel=0.68)
for t_m in (0.6, 2.2, 5.4, 7.2, 11.4, 15.2):
    film.hit("marker_squeak", at=t_m, gain=0.65, pitch=0.95)
film.hit("whoosh", at=9.4, gain=0.8)
for t_h, p in ((7.8, "F5"), (15.4, "F5"), (15.8, "A5"), (16.2, "C6")):
    film.note(t_h, "harp", p, dur=1.2, vel=0.78)


def shot_sheet1_beach(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "mp_paper", (250, 249, 245), amp=0.025)
    c.circle(c.w * 0.90, c.h * 0.12, 20 * s, stroke="#1B1C20", width=2.5 * s)
    c.text("1", c.w * 0.90, c.h * 0.12, size=22, color="#1B1C20", role="mono", bold=True, shadow=None)
    # Curved Earth arc + stick figure + blue h=1.6m + red line of sight d=?
    c.arc(c.w * 0.50, c.h * 1.45, c.w * 0.85, 232, 308, color="#1B1C20", width=5.0 * s)
    c.line(c.w * 0.24, c.h * 0.62, c.w * 0.24, c.h * 0.50, color="#2456D6", width=5.0 * s)
    c.text("h = 1.6 m", c.w * 0.16, c.h * 0.56, size=20, color="#2456D6", role="mono", bold=True, shadow=None)
    d_p = eo(seg(lt, 0.8, 2.6))
    c.line(c.w * 0.24, c.h * 0.50, lerp(c.w * 0.24, c.w * 0.72, d_p), lerp(c.h * 0.50, c.h * 0.60, d_p), color="#E23B2E", width=4.5 * s)
    if d_p > 0.4:
        c.text("d = ?", c.w * 0.50, c.h * 0.48, size=28, color="#E23B2E", role="mono", bold=True, shadow=None)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.text("आप कितनी दूर देख सकते हैं?", c.w * 0.50, c.h * 0.17, size=42, color="#1B1C20", role="hi_sans", bold=True, alpha=ta, track_id="mp_t1", shadow=None)
    c.text("HOW FAR CAN YOU SEE?", c.w * 0.50, c.h * 0.26, size=22, color="#E23B2E", role="mono", bold=True, alpha=ta, track_id="mp_t2", shadow=None)


def shot_sheet2_algebra(c, lt, sd):
    s = c.scale
    ps.paper_ground(c, "mp_paper", (250, 249, 245), amp=0.025)
    c.circle(c.w * 0.90, c.h * 0.12, 20 * s, stroke="#1B1C20", width=2.5 * s)
    c.text("2", c.w * 0.90, c.h * 0.12, size=22, color="#1B1C20", role="mono", bold=True, shadow=None)
    # Right triangle + colour-coded algebra + red scribble-out of h^2!
    c.polygon([(c.w * 0.24, c.h * 0.64), (c.w * 0.24, c.h * 0.32), (c.w * 0.54, c.h * 0.64)], stroke="#2456D6", width=4.5 * s)
    c.line(c.w * 0.24, c.h * 0.32, c.w * 0.54, c.h * 0.64, color="#E23B2E", width=5.0 * s)
    c.rect(c.w * 0.24, c.h * 0.60, 18 * s, 18 * s, stroke="#1B1C20", width=3.0 * s)
    c.text("d² = 2Rh + h²", c.w * 0.72, c.h * 0.34, size=30, color="#1B1C20", role="mono", bold=True, shadow=None)
    if lt > 1.6:
        # Red marker scribbles out "+ h²"!
        c.polyline([(c.w * 0.76, c.h * 0.31), (c.w * 0.85, c.h * 0.37), (c.w * 0.77, c.h * 0.37), (c.w * 0.84, c.h * 0.31)], color="#E23B2E", width=4.0 * s)
        c.text("tiny!", c.w * 0.81, c.h * 0.42, size=18, color="#E23B2E", role="mono", bold=True, shadow=None)
    if lt > 2.6:
        c.text("d ≈ 4.5 km", c.w * 0.72, c.h * 0.56, size=36, color="#E23B2E", role="mono", bold=True, shadow=None)
        c.ellipse(c.w * 0.72, c.h * 0.56, 130 * s, 38 * s, stroke="#E23B2E", width=4.0 * s)


def shot_sheet3_peel_bars(c, lt, sd):
    s = c.scale
    peel_p = seg(lt, 0.0, 0.9)
    if peel_p < 0.98:
        ps.marker_sheet_peel(c, peel_p)
        return
    ps.paper_ground(c, "mp_paper", (250, 249, 245), amp=0.025)
    c.circle(c.w * 0.90, c.h * 0.12, 20 * s, stroke="#1B1C20", width=2.5 * s)
    c.text("3", c.w * 0.90, c.h * 0.12, size=22, color="#1B1C20", role="mono", bold=True, shadow=None)
    # 3 proportional scale comparison rows: beach -> tower -> plane!
    rows = (
        ("1.6 m", 0.03, "4.5 km"),
        ("160 m (×100)", 0.12, "45 km (×10)"),
        ("10 km PLANE", 0.56, "357 km"),
    )
    for idx, (h_lbl, bar_w, d_lbl) in enumerate(rows):
        if lt > 0.9 + idx * 0.65:
            ry = c.h * (0.28 + idx * 0.18)
            c.text(h_lbl, c.w * 0.18, ry, size=20, color="#2456D6", role="mono", bold=True, shadow=None)
            c.rect(c.w * 0.30, ry - 8 * s, c.w * bar_w, 16 * s, fill="#E23B2E", radius=4.0 * s)
            c.text(d_lbl, c.w * (0.35 + bar_w), ry, size=22, color="#E23B2E", role="mono", bold=True, shadow=None)


def shot_final_circle(c, lt, sd):
    s = c.scale
    shot_sheet3_peel_bars(c, 4.0, sd)
    circ_p = eo(seg(lt, 0.4, 1.8))
    c.text("d ≈ √(2Rh)", c.w * 0.72, c.h * 0.72, size=34, color="#1B1C20", role="mono", bold=True, pass_check=True, shadow=None)
    if circ_p > 0.05:
        c.arc(c.w * 0.72, c.h * 0.72, 130 * s, 0, 360 * circ_p, color="#E23B2E", width=5.5 * s)


film.scene("sheet1", 4.9, shot_sheet1_beach)
film.scene("sheet2", 4.3, shot_sheet2_algebra)
film.scene("sheet3", 4.8, shot_sheet3_peel_bars)
film.scene("circle", 4.0, shot_final_circle)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
