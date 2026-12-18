"""Assembly-Line Diagram — Green Leaf Solar Factory (Fritz Kahn flat front elevation, color-coded pipes & 1.5px print shift)."""
from __future__ import annotations


from movipy import Film, eo, seg

STYLE = "assembly-line-diagram"

film = Film(
    title_hi="पत्ती की सौर फैक्ट्री",
    title_en="LEAF SOLAR FACTORY · 1926",
    style=STYLE,
    dur=18.5,
    still_t=9.6,
)

film.cue(0.4, 4.4, "फ्रिट्ज़ कान की शैली में पत्ती एक कट-ओपन कारखाना बन जाती है।", "Front-elevation factory cutaway: rooms sliced cleanly inside one leaf.")
film.cue(4.8, 9.2, "पीली धूप और नीला पानी अपनी-अपनी रंगीन पाइपलाइन में प्रवेश करते हैं।", "Color-is-legend pipes: golden photon intake meets teal water pump.")
film.cue(9.6, 13.8, "क्लोरोप्लास्ट कक्ष में दोनों मिलकर लाल ग्लूकोज़ पैकेट तैयार करते हैं!", "Inside the middle turbine room, raw fuel merges into crimson sugar crates.")
film.cue(14.2, 18.2, "बाहर निकला ऑक्सीजन और ऊर्जा बेल्ट पर पूरे वृक्ष में बँटती है।", "Finished crates roll down the dispatch conveyor while oxygen vents free.")

_marimba = [55, 59, 62, 64, 62, 59, 57, 55]
for i in range(44):
    t0 = i * 0.42
    p = _marimba[i % len(_marimba)]
    film.note(t0, "woodwind", p + 12, dur=0.22, vel=0.38, pan=-0.2)
    film.note(t0, "upright_bass", p - 12, dur=0.30, vel=0.45)

for t_hit in (5.0, 7.2, 9.8, 12.2, 15.0):
    film.hit("clack", at=t_hit, gain=0.48)


def _draw_kahn_factory(c, belt_t: float, stage: int) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#F3ECE0")
    # Flat leaf-factory silhouette sliced open in front elevation with subtle 1.5px print shift
    fx, fy, fw, fh = c.w * 0.14, c.h * 0.14, c.w * 0.72, c.h * 0.60
    c.rect(fx + 2.5 * s, fy + 2.0 * s, fw, fh, fill="#D4DEC7", radius=16 * s)
    c.rect(fx, fy, fw, fh, stroke="#1F1D1A", width=3.5 * s, radius=16 * s)
    # 3 distinct factory rooms side-by-side
    rooms = [
        (fx + 26 * s, fy + 38 * s, fw * 0.28, fh - 76 * s, "#FFF4CE", "1 INTAKE"),
        (fx + fw * 0.34, fy + 38 * s, fw * 0.32, fh - 76 * s, "#E5F3F0", "2 SYNTHESIS"),
        (fx + fw * 0.69, fy + 38 * s, fw * 0.27, fh - 76 * s, "#FCE8E6", "3 DISPATCH"),
    ]
    for rx, ry, rw, rh, col, tag in rooms:
        c.rect(rx + 2 * s, ry + 2 * s, rw, rh, fill=col)
        c.rect(rx, ry, rw, rh, stroke="#1F1D1A", width=2.8 * s)
        c.text(tag, rx + rw * 0.5, ry + 24 * s, size=17, color="#1F1D1A", role="mono", bold=True, shadow=None, pass_check=True)
    # Color-coded pipes (Yellow photons, Teal H2O, Crimson glucose)
    c.polyline([(fx + 70 * s, fy + 95 * s), (fx + fw * 0.44, fy + 95 * s), (fx + fw * 0.44, fy + fh * 0.48)], color="#E5A922", width=11 * s)
    c.polyline([(fx + 70 * s, fy + fh - 110 * s), (fx + fw * 0.44, fy + fh - 110 * s), (fx + fw * 0.44, fy + fh * 0.52)], color="#228B8D", width=11 * s)
    if stage >= 2:
        c.rect(fx + fw * 0.40, fy + fh * 0.36, 120 * s, 96 * s, fill="#D64933", stroke="#1F1D1A", width=2.8 * s, radius=8 * s)
        c.text("REACTOR", fx + fw * 0.40 + 60 * s, fy + fh * 0.36 + 48 * s, size=17, color="#FFFFFF", role="mono", bold=True, shadow=None, pass_check=True)
    # Conveyor belt carrying crimson sugar crates out through Room 3
    by = fy + fh * 0.62
    c.line(fx + fw * 0.50, by, fx + fw - 36 * s, by, color="#1F1D1A", width=5 * s)
    for k in range(3):
        cx = fx + fw * 0.54 + ((belt_t * 90 + k * 95) % 280) * s
        c.rect(cx, by - 32 * s, 32 * s, 28 * s, fill="#D64933" if stage >= 2 else "#E5A922", stroke="#1F1D1A", width=2.2 * s)


def scene_open(c, lt: float, sd: float) -> None:
    s = c.scale
    _draw_kahn_factory(c, lt, stage=1)
    ta = eo(seg(lt, 0.0, 0.15)) * (1.0 - seg(lt, sd - 0.12, sd))
    c.rect(c.w * 0.10, c.h * 0.04, c.w * 0.44, 92 * s, fill=(243, 236, 224, int(245 * ta)), stroke=(31, 29, 26, int(255 * ta)), width=2.6 * s)
    c.text("पत्ती फैक्ट्री", c.w * 0.32, c.h * 0.072, size=34, color="#1F1D1A", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="ald_hi")
    c.text("LEAF SOLAR FACTORY · 1926", c.w * 0.32, c.h * 0.108, size=17, color="#D64933", role="mono", bold=True, alpha=ta, shadow=None, track_id="ald_en")


def scene_pipes(c, lt: float, sd: float) -> None:
    _draw_kahn_factory(c, lt + 4.5, stage=1)


def scene_synthesis(c, lt: float, sd: float) -> None:
    _draw_kahn_factory(c, lt + 9.0, stage=2)


def scene_dispatch(c, lt: float, sd: float) -> None:
    _draw_kahn_factory(c, lt + 13.5, stage=3)


film.scene("open", 4.5, scene_open)
film.scene("pipes", 4.5, scene_pipes)
film.scene("synthesis", 4.5, scene_synthesis)
film.scene("dispatch", 5.0, scene_dispatch)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
