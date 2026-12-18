"""1920s Silent Film — The Clockmaker's Spring (4:3 silver gate, velvet drapes, 16fps Keaton wide slapstick, upright piano)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.film_light import apply_silver_print_pass, draw_silent_theatre_gate

STYLE = "silent-film"

film = Film(
    title_hi="घड़ीसाज़ की कमानी · 1924",
    title_en="THE CLOCKMAKER'S SPRING",
    style=STYLE,
    dur=18.5,
    still_t=10.2,
)

film.cue(0.4, 4.4, "मखमली पर्दे खुलते हैं — बूढ़े घड़ीसाज़ की सबसे बड़ी पीतल की कमानी उछल पड़ती है!", "Curtains part on 4:3 silver stock — a giant coiled clock spring snaps loose!")
film.cue(4.8, 9.2, "स्थिर चौड़े शॉट में कमानी सड़क पर उछलती है और सिपाही की टोपी उड़ा देती है।", "Locked wide slapstick shot: the runaway spring steals the constable's cap.")
film.cue(9.6, 13.8, "कमानी आकर एक सड़क के वायलिन वादक के छोटे बक्से में बैठ जाती है!", "It winds neatly into a street violinist's silent music box on the curb.")
film.cue(14.2, 18.2, "आइरिस छोटे बक्से पर बंद होता है — घड़ीसाज़ सिर हिलाकर मुस्कुराता है।", "The silver iris closes on the chiming box; curtains draw shut in peace.")

# Pure 1920s upright-piano cue sheet score (stride bass + chromatic chase + tender end) + projector purr
_stride_b = [41, 48, 46, 48]
_mel_a = [65, 69, 72, 74, 72, 69, 67, 65]
_chase = [69, 70, 71, 72, 74, 75, 76, 77]
for i in range(44):
    t0 = i * 0.42
    if 13.8 <= t0 <= 14.5:
        continue  # Quiet projector-only moment before tender turn
    film.note(t0, "piano", _stride_b[i % 4], dur=0.22, vel=0.45, pan=-0.15)
    m = _chase[i % 8] if 4.8 <= t0 <= 9.6 else _mel_a[i % 8]
    film.note(t0 + 0.14, "piano", m, dur=0.24, vel=0.48, pan=0.18)

film.hit("projector_purr", at=0.0, d=18.2, gain=0.18)
film.hit("spring_boing", at=4.9, gain=0.52)
film.hit("spring_boing", at=7.2, gain=0.48)
film.hit("bell_chime", at=14.6, gain=0.42)


def _draw_figure(c, x: float, fy: float, pose: str = "stand", hat: str = "cap", sep_col: str = "#1C1915") -> None:
    s = c.scale
    c.rect(x - 16 * s, fy - 78 * s, 32 * s, 48 * s, fill="#2A2621", stroke=sep_col, width=2 * s, radius=6 * s)
    c.line(x - 8 * s, fy - 30 * s, x - 12 * s, fy, color="#1C1915", width=5 * s)
    c.line(x + 8 * s, fy - 30 * s, x + 12 * s, fy, color="#1C1915", width=5 * s)
    c.circle(x, fy - 96 * s, 14 * s, fill="#EAE3D3", stroke=sep_col, width=2 * s)
    if hat == "constable":
        c.polygon([(x - 18 * s, fy - 108 * s), (x + 18 * s, fy - 108 * s), (x + 12 * s, fy - 130 * s), (x - 12 * s, fy - 130 * s)], fill="#1A1714")
    else:
        c.ellipse(x, fy - 109 * s, 18 * s, 6 * s, fill="#24201B")
    if pose == "grab":
        c.line(x + 12 * s, fy - 68 * s, x + 46 * s, fy - 78 * s, color="#1C1915", width=4.5 * s)


def _draw_coil_spring(c, cx: float, cy: float, ang: float) -> None:
    s = c.scale
    pts = []
    for k in range(32):
        u = k / 31.0
        r = (6 + 22 * u) * s
        a = ang + u * math.tau * 3.0
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    c.polyline(pts, color="#1C1915", width=3.8 * s)


def scene_open(c, lt: float, sd: float) -> None:
    t16 = math.floor(lt * 16.0) / 16.0
    gx, gy, gw, gh = draw_silent_theatre_gate(c, t16, curtain_open=eo(seg(lt, 0.0, 0.9)), sepia=0.22)
    s = c.scale
    fy = gy + gh * 0.72
    c.rect(gx + 30 * s, fy, gw - 60 * s, 10 * s, fill="#3D372E")
    _draw_figure(c, gx + gw * 0.36, fy, pose="grab")
    c.rect(gx + gw * 0.48, fy - 42 * s, 84 * s, 42 * s, fill="#8F8776", stroke="#1C1915", width=2.4 * s)
    _draw_coil_spring(c, gx + gw * 0.52, fy - 56 * s - abs(math.sin(t16 * 5)) * 28 * s, t16 * 6.0)
    ta = eo(seg(lt, 0.15, 0.55)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.rect(gx + gw * 0.18, gy + gh * 0.12, gw * 0.64, 118 * s, fill=(14, 12, 10, int(235 * ta)), stroke=(236, 229, 212, int(245 * ta)), width=3 * s)
        c.text("घड़ी की कमानी", gx + gw * 0.5, gy + gh * 0.175, size=34, color="#F3EFE4", role="hi_serif", bold=True, alpha=ta, shadow=None, track_id="sf_hi")
        c.text("A PHOTOPLAY IN ONE REEL · 1924", gx + gw * 0.5, gy + gh * 0.23, size=18, color="#D8CEB8", role="en_serif", alpha=ta, shadow=None, track_id="sf_en")
    apply_silver_print_pass(c, lt, int(lt * 24), sepia=0.22, damage=0.28)


def scene_chase(c, lt: float, sd: float) -> None:
    t18 = math.floor(lt * 18.0) / 18.0
    gx, gy, gw, gh = draw_silent_theatre_gate(c, t18 + 4.5, curtain_open=1.0, sepia=0.34)
    s = c.scale
    fy = gy + gh * 0.72
    c.rect(gx, fy, gw, gh - fy, fill="#B8B1A0")
    u = t18 / sd
    sx = gx + gw * (0.18 + 0.68 * u)
    sy = fy - 24 * s - abs(math.sin(u * math.pi * 4.0)) * 96 * s
    _draw_figure(c, gx + gw * (0.10 + 0.45 * u), fy, pose="grab")
    _draw_figure(c, gx + gw * 0.74, fy, pose="stand", hat="constable")
    _draw_coil_spring(c, sx, sy, u * 18.0)
    apply_silver_print_pass(c, lt + 4.5, int((lt + 4.5) * 24), sepia=0.34, damage=0.52)


def scene_musicbox(c, lt: float, sd: float) -> None:
    t16 = math.floor(lt * 16.0) / 16.0
    gx, gy, gw, gh = draw_silent_theatre_gate(c, t16 + 9.0, curtain_open=1.0, sepia=0.18)
    s = c.scale
    fy = gy + gh * 0.72
    # Courtyard archway & street lamp behind curb
    c.rect(gx + gw * 0.14, fy - 240 * s, 165 * s, 240 * s, fill="#C5BEAE", stroke="#524C40", width=2 * s, radius=16 * s)
    c.line(gx + gw * 0.78, fy, gx + gw * 0.78, fy - 260 * s, color="#2D2822", width=6 * s)
    c.polygon([(gx + gw * 0.78 - 22 * s, fy - 260 * s), (gx + gw * 0.78 + 22 * s, fy - 260 * s), (gx + gw * 0.78 + 14 * s, fy - 295 * s), (gx + gw * 0.78 - 14 * s, fy - 295 * s)], fill="#F2EBD8", stroke="#2D2822", width=2 * s)
    c.rect(gx, fy, gw, gh - fy, fill="#BEB6A4")
    _draw_figure(c, gx + gw * 0.28, fy, pose="stand")
    # Street violinist's open brass music box + violin resting on bench
    bx = gx + gw * 0.56
    c.rect(bx - 48 * s, fy - 46 * s, 96 * s, 46 * s, fill="#7D7464", stroke="#1C1915", width=2.4 * s)
    _draw_coil_spring(c, bx, fy - 52 * s * (1.0 - eo(seg(lt, 0.2, 1.4))), t16 * 8.0)
    # Violin silhouette + bridge on stand
    c.line(bx - 130 * s, fy, bx - 130 * s, fy - 54 * s, color="#24201B", width=4 * s)
    c.ellipse(bx - 130 * s, fy - 76 * s, 22 * s, 32 * s, fill="#756954", stroke="#1C1915", width=2 * s)
    c.line(bx - 130 * s, fy - 106 * s, bx - 130 * s, fy - 136 * s, color="#1C1915", width=4 * s)
    apply_silver_print_pass(c, lt + 9.0, int((lt + 9.0) * 24), sepia=0.18, damage=0.22)


def scene_iris_end(c, lt: float, sd: float) -> None:
    t16 = math.floor(lt * 16.0) / 16.0
    ir = max(48.0 * c.scale, c.h * 0.55 * (1.0 - eo(seg(lt, 0.4, 3.0))))
    gx, gy, gw, gh = draw_silent_theatre_gate(c, t16 + 13.5, curtain_open=1.0 - eo(seg(lt, 3.4, 4.7)), iris_r=ir, iris_xy=(c.w * 0.52, c.h * 0.60), sepia=0.16)
    s = c.scale
    fy = gy + gh * 0.70
    c.rect(gx + gw * 0.44, fy - 46 * s, 94 * s, 46 * s, fill="#8F8776", stroke="#1C1915", width=2.6 * s)
    c.text("THE END", gx + gw * 0.50, gy + gh * 0.36, size=42, color="#1C1915", role="en_serif", bold=True, shadow=None, pass_check=True)
    apply_silver_print_pass(c, lt + 13.5, int((lt + 13.5) * 24), sepia=0.16, damage=0.15)


film.scene("open", 4.5, scene_open)
film.scene("chase", 4.5, scene_chase)
film.scene("musicbox", 4.5, scene_musicbox)
film.scene("iris_end", 5.0, scene_iris_end)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
