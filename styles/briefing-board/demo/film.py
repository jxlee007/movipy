"""Engineering Briefing Board — Cable Trench Clearance (filmed enamel wall, pinned transformer photo card, blue projection lines, red verdict magnet)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.instruments_maps import draw_briefing_wall, draw_pinned_photo_card
from movipy.math import lerp

STYLE = "briefing-board"

film = Film(
    title_hi="केबल खाई जाँच",
    title_en="TRENCH SPAN · CLEARANCE",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "मीटिंग बोर्ड पर ट्रांसफ़ॉर्मर यूनिट की असली तस्वीर चुंबक से पिन की जाती है।", "Cut-out substation photograph pins directly onto the enamel briefing wall.")
film.cue(4.8, 9.2, "नीली प्रोजेक्शन रेखाएं प्लान से सीधे एलिवेशन पर गहरी खाई की गहराई नापती हैं।", "Blue drafting projection lines carry dimensions from plan down to section.")
film.cue(9.6, 13.8, "यहीं 4.8 मीटर की नीली नाप पर लाल चुंबक मंज़ूरी की मुहर लगाता है।", "Verdict moment: 4.8 m concrete span clears safety cap with red magnet pin.")
film.cue(14.2, 18.2, "आख़िरी पुल-बैक में पूरा ब्रीफिंग बोर्ड और पुराने मिटे निशान एक साथ दिखते हैं।", "Whole wall revealed at once — approved layout next to ghosted old sketch.")

# Walking mallet/woodblock/bass rhythm + quiet pause before red verdict magnet
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.6:
        continue
    film.note(t0, "marimba", [55, 58, 62, 65][i % 4], dur=0.22, vel=0.40, pan=-0.16 if i % 2 == 0 else 0.16)
    if i % 2 == 0:
        film.note(t0, "sub", 43 if i % 8 < 4 else 41, dur=0.38, vel=0.38)
    if i % 4 == 3:
        film.note(t0, "woodblock", 79, dur=0.14, vel=0.28)

film.hit("magnet_clack", at=0.85, gain=0.68)
film.hit("marker_squeak", at=5.3, pitch=1.0, gain=0.52)
film.hit("magnet_clack", at=9.9, gain=0.72)
film.hit("press_stamp", at=15.0, gain=0.60)


def _draw_substation_cutout(c, x: float, y: float, w: float, h: float) -> None:
    s = c.scale
    c.rect(x, y, w, h, fill="#C4CED6")
    c.rect(x + w * 0.18, y + h * 0.25, w * 0.64, h * 0.62, fill="#58636D", stroke="#23282D", width=1.6 * s)
    for k in range(3):
        bx = x + w * (0.28 + k * 0.20)
        c.rect(bx, y + h * 0.10, w * 0.08, h * 0.18, fill="#8D98A3", stroke="#23282D", width=1.2 * s)


def scene_pin_photo(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_briefing_wall(c)
    drop_u = eo(seg(lt, 0.15, 0.85))
    cy = lerp(c.h * 0.18, c.h * 0.42, drop_u)
    draw_pinned_photo_card(c, c.w * 0.34, cy, 340, 250, "UNIT-B · HV BAY", pin_col="#1E52A8", draw_inner_fn=_draw_substation_cutout)
    c.text("SUBSTATION INTAKE", c.w * 0.68, c.h * 0.34, size=24, color="#23262A", role="en_sans", bold=True, shadow=None, pass_check=True)
    c.line(c.w * 0.56, c.h * 0.38, c.w * 0.80, c.h * 0.38, color="#23262A", width=3.0 * s)


def scene_blue_projection(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_briefing_wall(c)
    draw_pinned_photo_card(c, c.w * 0.28, c.h * 0.34, 280, 210, "PLAN VIEW", pin_col="#1E52A8", draw_inner_fn=_draw_substation_cutout)
    u = eo(seg(lt, 0.2, 1.5))
    # Blue dashed vertical projection drop lines
    for px in (c.w * 0.46, c.w * 0.78):
        c.line(px, c.h * 0.24, px, lerp(c.h * 0.24, c.h * 0.68, u), color="#1E52A8", width=2.4 * s)
    # Measured span elevation box
    c.rect(c.w * 0.46, c.h * 0.48, c.w * 0.32 * u, 92 * s, fill=(30, 82, 168, 30), stroke="#1E52A8", width=3.0 * s)
    if u > 0.4:
        c.text(f"{4.8 * u:.1f} m SPAN", c.w * 0.62, c.h * 0.38, size=34, color="#1E52A8", role="mono", bold=True, shadow=None, pass_check=True)


def scene_verdict_magnet(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_briefing_wall(c)
    draw_pinned_photo_card(c, c.w * 0.28, c.h * 0.40, 300, 220, "UNIT-B SECTION", pin_col="#1E52A8", draw_inner_fn=_draw_substation_cutout)
    c.rect(c.w * 0.46, c.h * 0.32, c.w * 0.34, 118 * s, fill=(30, 82, 168, 24), stroke="#1E52A8", width=3.2 * s)
    c.text("4.8 m > 4.2 m MIN", c.w * 0.63, c.h * 0.32 + 59 * s, size=28, color="#1E52A8", role="mono", bold=True, shadow=None, pass_check=True)
    # Red verdict magnet + stamp
    red_u = eo(seg(lt, 0.35, 0.9))
    if red_u > 0.05:
        c.rect(c.w * 0.49, c.h * 0.56, 360 * s, 72 * s, fill="#FAF8F2", stroke="#D62828", width=4.0 * s, radius=8 * s)
        c.circle(c.w * 0.49 + 34 * s, c.h * 0.56 + 36 * s, 14 * s, fill="#D62828", stroke="#1A1A1A", width=2.0 * s)
        c.text("CLEARED · 4.8 m", c.w * 0.49 + 200 * s, c.h * 0.56 + 36 * s, size=26, color="#D62828", role="mono", bold=True, shadow=None, pass_check=True)


def scene_whole_wall(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_briefing_wall(c, frame_pad=58.0)
    draw_pinned_photo_card(c, c.w * 0.24, c.h * 0.36, 240, 180, "01 · INTAKE", pin_col="#1E52A8", draw_inner_fn=_draw_substation_cutout)
    draw_pinned_photo_card(c, c.w * 0.48, c.h * 0.36, 240, 180, "02 · TRENCH", pin_col="#1E52A8", draw_inner_fn=_draw_substation_cutout)
    c.rect(c.w * 0.64, c.h * 0.26, 360 * s, 210 * s, fill=(30, 82, 168, 22), stroke="#1E52A8", width=2.8 * s)
    c.text("4.8 m CLEARED", c.w * 0.64 + 180 * s, c.h * 0.26 + 74 * s, size=28, color="#D62828", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("ALL DUCTS WITHIN SPEC", c.w * 0.64 + 180 * s, c.h * 0.26 + 134 * s, size=18, color="#1F2226", role="mono", bold=True, shadow=None, pass_check=True)


film.scene("pin", 4.5, scene_pin_photo)
film.scene("proj", 4.5, scene_blue_projection)
film.scene("verdict", 4.5, scene_verdict_magnet)
film.scene("wall", 5.0, scene_whole_wall)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
