"""Chalkboard (श्यामपट्ट खड़िया) — Swapped Characters?: sliding slate, orange bow-to-glyph trace & wipe."""
from movipy import Film, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "chalkboard"
DUR = 18.0
film = Film(title_hi="क्या अक्षर बदल गए?", title_en="Swapped Characters?", style=STYLE, dur=DUR, still_t=12.6)

film.cue(0.5, 4.3, "गीले कपड़े की लकीर सूखती है — कोने में एक बच्चे का प्रश्न छूटा है।", "A wet wipe dries off the slate, leaving a child's question in yellow.")
film.cue(4.7, 9.0, "आगे का पट्ट सरकता है: पीछे प्राचीन धनुष-बाण की रेखा दिखाई देती है।", "The front slate slides aside to reveal the ancient bow-and-arrow timeline.")
film.cue(9.4, 13.8, "नारंगी बाण पैमाने की तरह तीन हिस्से नापता है — फिर गलत अर्थ पोंछ देता है।", "An orange chalk arrow measures lengths; one wipe corrects the misconception.")
film.cue(14.2, 17.8, "दाईं ओर पट्ट वापस बंद होता है: उत्तर पक्का — कभी नहीं बदले!", "The front slate slides back shut — verified true under the classroom clock.")

# Chalk writing grit + woodblock slide + D guqin/pipa pulse + bell on check mark
for t_c in (0.6, 1.4, 2.6, 5.4, 6.4, 7.6, 10.2, 11.4):
    film.hit("chalk_write", at=t_c, gain=0.6, pitch=1.1 if t_c < 9.0 else 0.9)
film.hit("whoosh", at=4.5, gain=0.8)
for k, p in enumerate(("D4", "A4", "F#4", "D5", "A4", "D4")):
    film.note(4.8 + k * 1.4, "pipa", p, dur=0.95, vel=0.72)
film.hit("brush", at=12.2, gain=0.85)
film.hit("bell_chime", at=13.0, gain=0.8, f0=1174.6, d=1.5)


def shot_wet_question(c, lt, sd):
    ps.chalk_slate_board(c, dry_p=seg(lt, 0.0, 2.4))
    ps.chalk_glyph_box(c, c.w * 0.34, c.h * 0.48, 185.0, "शर", color="#F4F5EF")
    ps.chalk_glyph_box(c, c.w * 0.66, c.h * 0.48, 185.0, "धनुष", color="#F3D66B")
    c.text("?", c.w * 0.50, c.h * 0.48, size=62, color="#E8883A", role="mono", bold=True, pass_check=True, shadow=None)
    ta = eo(seg(lt, 0.05, 0.35)) * (1.0 - seg(lt, sd - 0.25, sd))
    c.text("क्या अक्षर बदल गए?", c.w * 0.50, c.h * 0.17, size=44, color="#F4F5EF", role="hi_sans", bold=True, alpha=ta, track_id="cb2_t1", shadow=None)
    c.text("SWAPPED CHARACTERS?", c.w * 0.50, c.h * 0.26, size=22, color="#F3D66B", role="mono", bold=True, alpha=ta, track_id="cb2_t2", shadow=None)


def shot_sliding_timeline(c, lt, sd):
    s = c.scale
    slide = eo(seg(lt, 0.0, 0.9))
    ps.chalk_slate_board(c, dry_p=1.0, slide_p=slide)
    # Timeline of oracle-bone bow -> bronze hand -> regular glyph in orange chalk!
    c.line(c.w * 0.14, c.h * 0.64, c.w * 0.86, c.h * 0.64, color="#E8883A", width=3.5 * s)
    steps = ((0.24, "ORACLE", True), (0.50, "BRONZE", True), (0.76, "MODERN", False))
    for idx, (ux, lbl, is_bow) in enumerate(steps):
        if lt > 0.6 + idx * 0.7:
            cx, cy = c.w * ux, c.h * 0.44
            if is_bow:
                c.arc(cx, cy, 48 * s, 210, 390, color="#E8883A", width=5.0 * s)
                c.line(cx - 46 * s, cy, cx + 54 * s, cy, color="#F4F5EF", width=4.0 * s)
            else:
                ps.chalk_glyph_box(c, cx, cy, 120.0, "बाण", color="#E8883A")
            c.text(lbl, cx, c.h * 0.70, size=18, color="#D8DFD5", role="mono", bold=True, shadow=None)


def shot_ruler_wipe(c, lt, sd):
    s = c.scale
    ps.chalk_slate_board(c, dry_p=1.0)
    # Chalk used as a physical measuring ruler -> then wipe & rewrite verdict ✓!
    c.line(c.w * 0.16, c.h * 0.56, c.w * 0.84, c.h * 0.56, color="#E8883A", width=5.0 * s)
    for k in range(4):
        tx = c.w * (0.20 + k * 0.20)
        c.line(tx, c.h * 0.52, tx, c.h * 0.60, color="#F3D66B", width=4.0 * s)
        c.text(f"{k}", tx, c.h * 0.65, size=20, color="#F3D66B", role="mono", shadow=None)
    if lt < 2.2:
        c.text("SWAPPED?", c.w * 0.50, c.h * 0.34, size=50, color="#F4F5EF", role="mono", bold=True, shadow=None)
    elif lt < 3.0:
        # Sweeping dusty chalk eraser cloud
        ex = lerp(c.w * 0.30, c.w * 0.70, (lt - 2.2) / 0.8)
        c.circle(ex, c.h * 0.34, 78 * s, fill=(220, 226, 218, 85))
    else:
        c.text("VERIFIED TRUE ✓", c.w * 0.50, c.h * 0.34, size=48, color="#F3D66B", role="mono", bold=True, shadow=None)


def shot_classroom_close(c, lt, sd):
    s = c.scale
    c.clear("#D8CFC0")
    c.rect(0, c.h * 0.62, c.w, c.h * 0.38, fill="#7E9E84")
    # Wall clock at 7:58 + shut slate panel with chalk tray
    c.circle(c.w * 0.82, c.h * 0.20, 42 * s, fill="#F4EFE2", stroke="#2A1B10", width=3.5 * s)
    c.line(c.w * 0.82, c.h * 0.20, c.w * 0.82 - 18 * s, c.h * 0.20 - 14 * s, color="#1D1A17", width=3.0 * s)
    c.rect(c.w * 0.12, c.h * 0.18, c.w * 0.62, c.h * 0.56, fill="#0F1C15", stroke="#5E3E28", width=8.0 * s)
    c.text("क्या अक्षर बदल गए?", c.w * 0.43, c.h * 0.40, size=40, color="#F4F5EF", role="hi_sans", bold=True, pass_check=True, shadow=None)
    c.text("NOT SWAPPED ✓", c.w * 0.43, c.h * 0.52, size=26, color="#F3D66B", role="mono", bold=True, pass_check=True, shadow=None)


film.scene("open", 4.5, shot_wet_question)
film.scene("slide", 4.5, shot_sliding_timeline)
film.scene("ruler", 4.8, shot_ruler_wipe)
film.scene("wall", 4.2, shot_classroom_close)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
