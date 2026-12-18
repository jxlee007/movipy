"""Line-Art Cutaway (hardcore-info) — Inside the Acoustic Driver (warm paper, line weight hierarchy, single crimson signal path)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.diagrams_screens import draw_hatched_section, draw_leader_callout

STYLE = "hardcore-info"

film = Film(
    title_hi="ध्वनि स्पीकर का अनुभाग",
    title_en="ACOUSTIC DRIVER · CUTAWAY",
    style=STYLE,
    dur=18.5,
    still_t=9.6,
)

film.cue(0.4, 4.4, "कागज़ पर स्याही की मोटी और पतली रेखाएँ स्पीकर का बाहर का रूप बनाती हैं।", "Clean ink line hierarchy on warm paper outlines the sealed transducer.")
film.cue(4.8, 9.2, "आवरण खुलता है — अंदर तांबे की कॉइल और चुंबक की तहें दिखती हैं।", "Outer casing lifts away to expose the voice coil and ferrite ring.")
film.cue(9.6, 13.8, "लाल रंग सिर्फ एक अर्थ रखता है: विद्युत संकेत से ध्वनि तरंग का मार्ग!", "One crimson ink marks the signal path driving the vibrating cone.")
film.cue(14.2, 18.2, "शीर्षक ब्लॉक पूरा होता है — हर पुर्जा अपने सही आयाम में दिखता है।", "Annotated section view locks cleanly onto the finished drafting plate.")

_plucks = [52, 59, 64, 67, 64, 59, 55, 52]
for i in range(44):
    t0 = i * 0.42
    p = _plucks[i % len(_plucks)]
    film.note(t0, "nylon_guitar", p, dur=0.32, vel=0.40)
    if i % 4 == 0:
        film.note(t0, "sub", p - 12, dur=0.50, vel=0.36)

film.hit("pencil_scratch", at=0.8, gain=0.42)
film.hit("click", at=5.0, gain=0.48)
film.hit("pop", at=9.8, gain=0.52)


def _draw_speaker_cutaway(c, cut_open: float, pulse_t: float, show_labels: bool) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#FAF7F0")
    # Faint editorial grid
    for k in range(1, 16):
        c.line(k * c.w / 16.0, 0, k * c.w / 16.0, c.h, color=(215, 210, 200, 90), width=1.0 * s)
    cx, cy = c.w * 0.50, c.h * 0.48
    # Outer shell silhouette (thickest line weight 4.5px)
    c.polygon([(cx - 190 * s, cy - 110 * s), (cx - 40 * s, cy - 140 * s), (cx + 120 * s, cy - 140 * s), (cx + 120 * s, cy + 140 * s), (cx - 40 * s, cy + 140 * s), (cx - 190 * s, cy + 110 * s)], fill="#EDE9DF", stroke="#18191C", width=4.6 * s)
    # Cutaway hatch section in upper & lower magnet wall
    draw_hatched_section(c, cx + 22 * s, cy - 135 * s, 94 * s, 54 * s, stroke="#4A4E58", spacing=11)
    draw_hatched_section(c, cx + 22 * s, cy + 82 * s, 94 * s, 54 * s, stroke="#4A4E58", spacing=11)
    # Interior copper voice coil & diaphragm cone (medium 2.5px + thin 1.5px detail lines)
    ex = -cut_open * 24 * s + math.sin(pulse_t * 14.0) * (10 * s if show_labels else 0.0)
    c.polygon([(cx - 165 * s + ex, cy - 92 * s), (cx - 32 * s + ex, cy - 32 * s), (cx - 32 * s + ex, cy + 32 * s), (cx - 165 * s + ex, cy + 92 * s)], fill="#FBF9F4", stroke="#18191C", width=3.2 * s)
    for k in range(5):
        cy_coil = cy - 22 * s + k * 11 * s
        c.line(cx - 28 * s + ex, cy_coil, cx + 18 * s + ex, cy_coil, color="#18191C", width=2.2 * s)
    # ONE SATURATED ACCENT: Crimson electrical/acoustic path ONLY
    if cut_open > 0.3:
        c.polyline([(cx + 180 * s, cy + 8 * s), (cx + 22 * s, cy + 8 * s), (cx - 32 * s + ex, cy), (cx - 155 * s + ex, cy - 48 * s)], color="#D92626", width=4.2 * s)
        for w in range(3):
            rr = (34 + ((pulse_t * 55 + w * 28) % 85)) * s
            c.arc(cx - 168 * s, cy, rr, 140, 220, color="#D92626", width=3.0 * s)
    if show_labels:
        draw_leader_callout(c, cx - 100 * s, cy - 55 * s, cx - 175 * s, cy - 170 * s, cx - 285 * s, "DIAPHRAGM CONE", color="#18191C", dot_col="#D92626")
        draw_leader_callout(c, cx - 6 * s, cy, cx + 90 * s, cy - 170 * s, cx + 240 * s, "VOICE COIL · 8 OHM", color="#18191C", dot_col="#D92626")


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_speaker_cutaway(c, cut_open=0.0, pulse_t=lt, show_labels=False)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.07, c.h * 0.08, c.w * 0.44, 110 * s, fill=(250, 247, 240, int(242 * ta)), stroke=(24, 25, 28, int(255 * ta)), width=2.4 * s)
    c.text("ध्वनि स्पीकर", c.w * 0.29, c.h * 0.12, size=36, color="#18191C", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="hc_hi")
    c.text("ACOUSTIC DRIVER · CUTAWAY", c.w * 0.29, c.h * 0.168, size=19, color="#D92626", role="mono", bold=True, alpha=ta, shadow=None, track_id="hc_en")


def scene_cut(c, lt: float, sd: float) -> None:
    _draw_speaker_cutaway(c, cut_open=eo(seg(lt, 0.1, 1.5)), pulse_t=lt, show_labels=False)


def scene_signal(c, lt: float, sd: float) -> None:
    _draw_speaker_cutaway(c, cut_open=1.0, pulse_t=lt + 4.5, show_labels=True)


def scene_plate(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_speaker_cutaway(c, cut_open=1.0, pulse_t=lt + 9.0, show_labels=True)
    c.rect(c.w * 0.72, c.h * 0.10, c.w * 0.22, 62 * s, fill="#FAF7F0", stroke="#18191C", width=2.2 * s)
    c.text("FIG 01 · SECTION A-A", c.w * 0.83, c.h * 0.131, size=18, color="#18191C", role="mono", bold=True, shadow=None, track_id="hc_fig")


film.scene("open", 4.5, scene_open)
film.scene("cut", 4.5, scene_cut)
film.scene("signal", 4.5, scene_signal)
film.scene("plate", 5.0, scene_plate)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
