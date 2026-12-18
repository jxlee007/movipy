"""Constructivist Montage — Lock No. 9 Machine (#141210 ink, #EDE4D0 paper, #D52B1E red ONLY, -18 deg beams, paper-white bordered cut-outs, red wipe)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.edit_doc import draw_constructivist_cutout_worker, draw_constructivist_girder

STYLE = "kino-montage"

film = Film(
    title_hi="नहर का लोहे का द्वार",
    title_en="LOCK NO. 9 · MONTAGE",
    style=STYLE,
    dur=18.5,
    still_t=10.8,
)

film.cue(0.4, 4.4, "लाल गर्डर के नीचे पीले काग़ज़ पर कोयले और लोहे के लॉक गेट की संख्या छपती है।", "Red beam slams across the ink sheet — tonnage stamped beat by beat.")
film.cue(4.8, 9.2, "सफेद किनारों वाले मज़दूर कट-आउट एक के ऊपर एक लोहे की मीनार बनाते हैं।", "Scissored crew silhouettes stack girder on girder, floor after floor.")
film.cue(9.6, 13.8, "लाल झाड़ू पर पन्ना पलटता है — नहर का स्तंभ और गेज एक साथ खुलते हैं।", "72-degree red wipe swings open: twelve-gate spillway tower locks in.")
film.cue(14.2, 18.2, "आधी बार का मौन, एक लाल कील — और फिर अंतिम भारी स्तंभ परिणाम।", "Half-bar silence on a single red rivet, then final hammer verdict.")

# Machine ostinato (minor D bassoon/cello eighths + snare sixteenths + xylophone tower lock + half-bar silence 13.8..14.4s!)
_ost = [50, 50, 53, 50, 57, 50, 52, 53]
for i in range(64):
    t0 = i * 0.25
    if 13.75 <= t0 <= 14.45:
        continue
    film.note(t0, "sub", _ost[i % len(_ost)] - 12, dur=0.19, vel=0.50)
    if i % 2 == 0:
        film.note(t0, "brass", _ost[i % len(_ost)], dur=0.18, vel=0.40, pan=-0.16 if i % 4 == 0 else 0.16)
    if 4.8 <= t0 <= 9.2 and i % 2 == 1:
        film.note(t0, "glockenspiel", 74 + (i % 6), dur=0.16, vel=0.42, pan=0.2)

film.hit("press_stamp", at=0.25, gain=0.68)
film.hit("magnetic_click", at=5.0, gain=0.55)
film.hit("magnetic_click", at=5.75, gain=0.55)
film.hit("magnetic_click", at=6.5, gain=0.55)
film.hit("brass_stab", at=14.5, f0=146.8, gain=0.75)


def scene_diagonal_beam(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#EDE4D0")
    # Slanted -18 deg ink & red girders
    slam = eo(seg(lt, 0.0, 0.28))
    cx = c.w * (1.2 - 0.70 * slam)
    draw_constructivist_girder(c, cx, c.h * 0.40, 1180, 156, angle_deg=-18.0, col="#D52B1E")
    draw_constructivist_girder(c, c.w * 0.45, c.h * 0.24, 520, 62, angle_deg=-18.0, col="#141210")
    # Monochrome lock window cut cleanly at center-left
    c.rect(c.w * 0.10, c.h * 0.16, c.w * 0.36, c.h * 0.44, fill="#2A2622", stroke="#141210", width=4.0 * s)
    c.rect(c.w * 0.14, c.h * 0.24, c.w * 0.28, c.h * 0.28, fill="#8F887A")
    # Stamped numeral on girder
    c.text("9,400 TONS", c.w * 0.68, c.h * 0.42, size=56, color="#EDE4D0", role="en_sans", bold=True, shadow=None, track_id="km_num")
    c.text("PHOTO · CANAL ARCHIVE 1934", c.w * 0.28, c.h * 0.63, size=14, color="#141210", role="mono", bold=True, shadow=None, pass_check=True)


def scene_cutout_tower(c, lt: float, sd: float) -> None:
    s = c.scale
    # Opposite value ground: ink #141210!
    c.rect(0, 0, c.w, c.h, fill="#141210")
    n_floors = min(4, int(lt * 1.1) + 1)
    for fl in range(n_floors):
        fy = c.h * (0.72 - fl * 0.13)
        side_x = c.w * (0.50 + (-0.08 if fl % 2 == 0 else 0.08))
        c.rect(c.w * 0.22, fy - 12 * s, c.w * 0.56, 12 * s, fill="#D52B1E" if fl == 3 else "#EDE4D0")
        c.rect(c.w * 0.26, fy - 76 * s, c.w * 0.48, 62 * s, fill="#2C2824", stroke="#EDE4D0", width=2.0 * s)
        draw_constructivist_cutout_worker(c, side_x - 60 * s, fy - 12 * s, scale_f=0.72)
        draw_constructivist_cutout_worker(c, side_x + 60 * s, fy - 12 * s, scale_f=0.72)
    c.text(f"FLOOR 0{n_floors} / 04", c.w * 0.80, c.h * 0.22, size=28, color="#D52B1E", role="mono", bold=True, shadow=None, pass_check=True)


def scene_red_wipe(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#EDE4D0")
    draw_constructivist_girder(c, c.w * 0.50, c.h * 0.42, 1280, 140, angle_deg=-18.0, col="#141210")
    # Three rising vertical lock-gate bars in red & ink
    for k in range(3):
        bx = c.w * (0.28 + k * 0.19)
        bh = (120 + k * 65) * s * eo(seg(lt, 0.3 + k * 0.25, 1.4 + k * 0.25))
        c.rect(bx - 42 * s, c.h * 0.68 - bh, 84 * s, bh, fill="#D52B1E" if k == 2 else "#141210", stroke="#141210", width=2.5 * s)
    c.text("12 GATES · 24.0 M", c.w * 0.52, c.h * 0.20, size=48, color="#141210", role="en_sans", bold=True, shadow=None, track_id="km_gates")
    # 72-deg red wipe band opening at start of scene
    if lt < 0.32:
        wu = lt / 0.32
        draw_constructivist_girder(c, c.w * wu, c.h * 0.5, 1400, 180, angle_deg=72.0, col="#D52B1E")


def scene_rivet_verdict(c, lt: float, sd: float) -> None:
    s = c.scale
    # Silence beat: ink ground + one single red rivet for first 0.75s, then heavy paper verdict block
    c.rect(0, 0, c.w, c.h, fill="#141210")
    if lt < 0.75:
        c.circle(c.w * 0.5, c.h * 0.44, 18 * s, fill="#D52B1E")
        return
    c.rect(c.w * 0.12, c.h * 0.18, c.w * 0.46, c.h * 0.50, fill="#D52B1E")
    c.text("100%", c.w * 0.35, c.h * 0.40, size=110, color="#EDE4D0", role="en_sans", bold=True, shadow=None, track_id="km_100")
    c.text("GRAVITY FLOW · 1934", c.w * 0.72, c.h * 0.40, size=24, color="#EDE4D0", role="mono", bold=True, shadow=None, track_id="km_grav")


film.scene("beam", 4.5, scene_diagonal_beam)
film.scene("tower", 4.5, scene_cutout_tower)
film.scene("wipe", 4.5, scene_red_wipe)
film.scene("verdict", 5.0, scene_rivet_verdict)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
