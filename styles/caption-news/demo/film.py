"""Caption News — The Cool-Roof Paint Boom (frame-4 rolling number hook, proportion darkness sweep, highlighted PDF doc, split ledger)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.edit_doc import draw_ledger_sheet, draw_news_bug_and_source

STYLE = "caption-news"

film = Film(
    title_hi="सफ़ेद छत का असर",
    title_en="COOL ROOFS · CITY HEAT",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "चौथे फ़्रेम पर बड़ा आँकड़ा — सफ़ेद रंग से छतें 4.2 डिग्री ठंडी होती हैं।", "Frame-4 hook: reflective lime roofs drop indoor heat by 4.2 degrees C.")
film.cue(4.8, 9.2, "शहर की पीली रेखा दिखाती है — 78 प्रतिशत बस्ती की छतें अभी गहरी और गर्म हैं।", "Proportion sweep: 78% of dense city tenements still absorb midday glare.")
film.cue(9.6, 13.8, "नगर नियम की असली फ़ाइल के पैराग्राफ़ पर पीला हाइलाइटर सीधे सबूत दिखाता है।", "The municipal code PDF highlights section 14B — cool-coat rules apply now.")
film.cue(14.2, 18.2, "दो खातों का बंटवारा — पुरानी छत का खर्च बनाम सफ़ेद कोटिंग की बिजली बचत।", "Split ledger settles the math: cooler rooms shave peak AC bills by 28%.")

# 120 BPM marimba/glockenspiel/electric bass + frame-4 brass stab + quiet breath before doc turn
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.65:
        continue
    film.note(t0, "marimba", [60, 63, 67, 70][i % 4], dur=0.22, vel=0.44, pan=-0.12 if i % 2 == 0 else 0.12)
    if i % 2 == 0:
        film.note(t0, "sub", 48 if i % 8 < 4 else 43, dur=0.38, vel=0.38)
    if i % 4 == 2:
        film.note(t0, "glockenspiel", 79 if i % 8 == 2 else 75, dur=0.28, vel=0.35, pan=0.22)

film.hit("brass_stab", at=0.14, f0=233.0, gain=0.65)
film.hit("key_clack", at=0.5, gain=0.45)
film.hit("camera_shutter", at=4.85, gain=0.52)
film.hit("marker_squeak", at=10.1, gain=0.58)
film.hit("press_stamp", at=15.8, gain=0.62)


def scene_frame4_hook(c, lt: float, sd: float) -> None:
    s = c.scale
    # Stylized city rooftop aerial mosaic (warm terracotta roofs vs gleaming white cool roofs)
    c.rect(0, 0, c.w, c.h, fill="#2A2420")
    for gy in range(4):
        for gx in range(7):
            rx = (gx + 0.08) * (c.w / 7.0)
            ry = c.h * (0.18 + gy * 0.17)
            cool = (gx + gy) % 3 == 0 and lt > 1.2
            col = "#EAE6DC" if cool else ("#7A4634" if (gx + gy) % 2 == 0 else "#5C382B")
            c.rect(rx, ry, (c.w / 7.0) - 16 * s, c.h * 0.13, fill=col, stroke="#1A1614", width=2.0 * s)
    # Frame-4 yellow block rolling counter (-4.2 °C)
    roll = eo(seg(lt, 0.08, 0.55))
    val = -4.2 * roll
    c.rect(c.w * 0.10, c.h * 0.30, 390 * s, 128 * s, fill="#FFC21A")
    c.text(f"{val:+.1f} C", c.w * 0.10 + 195 * s, c.h * 0.30 + 64 * s, size=74, color="#0E0E0C", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("छत की गर्मी में गिरावट", c.w * 0.29, c.h * 0.56, size=34, color="#F7F5EF", role="hi_sans", bold=True, shadow=(0, 0, 0, 220), track_id="cn_hook")
    draw_news_bug_and_source(c, "दैनिक तथ्य · DESK", "CIVIC LAB · 2026.07", credit="IMG · OPEN DATA CC BY")


def scene_proportion_sweep(c, lt: float, sd: float) -> None:
    s = c.scale
    # Proportion by darkness: warm sunlit rooftops swept grey behind yellow percentage line (78%)
    c.rect(0, 0, c.w, c.h, fill="#C66B3D")
    for gy in range(4):
        for gx in range(6):
            c.rect(gx * (c.w / 6.0) + 12 * s, c.h * (0.18 + gy * 0.16), (c.w / 6.0) - 24 * s, c.h * 0.12, fill="#D87D4A" if (gx + gy) % 2 else "#B35229")
    sweep_u = eo(seg(lt, 0.25, 1.35))
    line_x = c.w * 0.78 * sweep_u
    c.rect(0, 0, line_x, c.h, fill=(24, 24, 22, 195))
    c.line(line_x, 0, line_x, c.h, color="#FFC21A", width=5.0 * s)
    if sweep_u > 0.35:
        c.text(f"{int(78 * sweep_u)}%", line_x * 0.45, c.h * 0.42, size=92, color="#FF4A3D", role="mono", bold=True, shadow=None, pass_check=True)
        c.text("गर्म गहरी छतें", line_x * 0.45, c.h * 0.56, size=34, color="#F7F5EF", role="hi_sans", bold=True, shadow=None, pass_check=True)
    draw_news_bug_and_source(c, "दैनिक तथ्य · DESK", "SURVEY · WARD 14", src_u=eo(seg(lt, 0.0, 0.25)))


def scene_document_pdf(c, lt: float, sd: float) -> None:
    s = c.scale
    ox = draw_ledger_sheet(c, eo(seg(lt, 0.0, 0.20)))
    # Crisp scanned building-code sheet on left-center + swept #FFC21A highlighter bar + yellow fact block on right
    px, py, pw, ph = ox + c.w * 0.12, c.h * 0.16, c.w * 0.42, c.h * 0.62
    c.rect(px, py, pw, ph, fill="#F7F4EA", stroke="#1D1D1B", width=2.0 * s)
    c.text("MUNICIPAL CODE · SEC 14B", px + pw * 0.5, py + 44 * s, size=18, color="#1D1D1B", role="mono", bold=True, shadow=None, pass_check=True)
    for row in range(6):
        ry = py + (92 + row * 48) * s
        c.rect(px + 28 * s, ry, pw - 64 * s, 12 * s, fill="#B8B3A6")
    # Sweeping yellow highlighter across line 3
    hl_u = eo(seg(lt, 0.4, 1.1))
    c.rect(px + 24 * s, py + 178 * s, (pw - 52 * s) * hl_u, 28 * s, fill=(255, 194, 26, 175))
    c.text("MANDATORY COOL ROOF COAT", px + pw * 0.5, py + 192 * s, size=15, color="#0E0E0C", role="mono", bold=True, shadow=None, pass_check=True)
    # Right side re-set big yellow block
    c.rect(ox + c.w * 0.60, c.h * 0.30, c.w * 0.28, 120 * s, fill="#FFC21A")
    c.text("100% NEW ROOFS", ox + c.w * 0.74, c.h * 0.30 + 60 * s, size=27, color="#0E0E0C", role="en_sans", bold=True, shadow=None, track_id="cn_doc")
    draw_news_bug_and_source(c, "दैनिक तथ्य · DESK", "GAZETTE DOC · P.14", src_u=1.0)


def scene_split_ledger(c, lt: float, sd: float) -> None:
    s = c.scale
    draw_ledger_sheet(c, 1.0)
    # Split screen with 4px yellow divider: bad dark roof vs good cool roof
    c.rect(0, 0, c.w * 0.5, c.h, fill=(45, 16, 14, 130))
    c.line(c.w * 0.5, 0, c.w * 0.5, c.h, color="#FFC21A", width=4.0 * s)
    c.text("DARK TAR", c.w * 0.25, c.h * 0.28, size=24, color="#FF4A3D", role="en_sans", bold=True, shadow=None, pass_check=True)
    c.text("39.4 C", c.w * 0.25, c.h * 0.42, size=66, color="#FF4A3D", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("COOL LIME", c.w * 0.75, c.h * 0.28, size=24, color="#FFC21A", role="en_sans", bold=True, shadow=None, pass_check=True)
    c.text("35.2 C", c.w * 0.75, c.h * 0.42, size=66, color="#FFC21A", role="mono", bold=True, shadow=None, pass_check=True)
    # Shared center verdict stamp
    st_u = eo(seg(lt, 1.5, 1.9))
    if st_u > 0.1:
        c.rect(c.w * 0.5 - 140 * s, c.h * 0.60, 280 * s, 58 * s, fill="#FFC21A", stroke="#0E0E0C", width=3.0 * s)
        c.text("-28% AC LOAD", c.w * 0.5, c.h * 0.60 + 29 * s, size=26, color="#0E0E0C", role="mono", bold=True, shadow=None, pass_check=True)
    draw_news_bug_and_source(c, "दैनिक तथ्य · DESK", "POWER GRID · Q3", src_u=1.0)


film.scene("hook", 4.5, scene_frame4_hook)
film.scene("sweep", 4.5, scene_proportion_sweep)
film.scene("doc", 4.5, scene_document_pdf)
film.scene("split", 5.0, scene_split_ledger)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
