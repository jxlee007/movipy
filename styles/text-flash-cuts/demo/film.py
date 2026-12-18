"""Text Flash Cuts (टेक्स्ट फ्लैश कट्स) — Don't Look Back: red-black-white corridors, 6-frame flash slams, 9-pane head tilt."""
from __future__ import annotations

from movipy import Film, eo, fx, seg

STYLE = "text-flash-cuts"
DUR = 18.5
RED = "#E11D2E"
BLACK = "#0B0B0D"
WHITE = "#F7F5F0"

film = Film(title_hi="पीछे मत देखो", title_en="Don't Look Back", style=STYLE, dur=DUR, still_t=15.4)

film.cue(0.5, 4.4, "लाल गलियारे से एक ही चेतावनी चमकी — पीछे मत देखो।", "Six-frame flash cards slash out of a one-point red corridor.")
film.cue(5.0, 9.4, "सीधी सीढ़ियों के ऊपर कोई चुपचाप खड़ा इंतजार करता है।", "At the top of endless symmetric stairs, a lone figure waits.")
film.cue(9.8, 13.8, "बारिश की सड़क पर हर धड़कन के साथ दूरी घटती चली गई।", "Rain street: every beat steps closer across the split call.")
film.cue(14.3, 18.0, "सन्नाटे में घड़ी की टिक — और नौ खिड़कियाँ एक साथ मुड़ीं!", "After clock-tick silence, all nine panes tilt their heads at once!")

for k, p in enumerate(("E2", "E2", "F2", "E2", "B2", "E2")):
    film.note(0.3 + k * 0.65, "bass", p, dur=0.35, vel=0.78, pan=0.0)
for k, p in enumerate(("E4", "F4", "B4", "E5")):
    film.note(5.2 + k * 0.9, "strings", p, dur=0.85, vel=0.58, pan=-0.2 + k * 0.12)
for k, p in enumerate(("E3", "B3", "E4")):
    film.note(14.4 + k * 0.75, "brass", p, dur=1.4, vel=0.68, pan=0.0)

film.hit("brass_stab", at=0.2, f0=185.0, gain=0.60)
film.hit("clack", at=1.0, pitch=1.4, gain=0.55)
film.hit("thump", at=5.0, f=58.0, gain=0.58)
film.hit("click", at=13.5, pitch=0.9, gain=0.48)
film.hit("click", at=14.0, pitch=0.9, gain=0.48)
film.hit("brass_stab", at=14.4, f0=246.9, gain=0.68)


def _draw_rails(c, left_txt: str = "", right_txt: str = "") -> None:
    s = c.scale
    if left_txt:
        c.rect(24 * s, 90 * s, 46 * s, c.h * 0.56, fill=BLACK, stroke=WHITE, width=2.0 * s)
        for i, ch in enumerate(left_txt[:8]):
            c.text(ch, 47 * s, 128 * s + i * 38 * s, size=24, color=WHITE, role="mono", bold=True, track_id=f"rl_{i}", shadow=None)
    if right_txt:
        c.rect(c.w - 70 * s, 90 * s, 46 * s, c.h * 0.56, fill=RED, stroke=BLACK, width=2.0 * s)
        for i, ch in enumerate(right_txt[:8]):
            c.text(ch, c.w - 47 * s, 128 * s + i * 38 * s, size=24, color=WHITE, role="mono", bold=True, track_id=f"rr_{i}", shadow=None)


def shot_flash_corridor(c, lt, sd):
    s = c.scale
    if lt < 0.9:
        idx = int(lt * 5) % 3
        bgs = [RED, BLACK, WHITE]
        fgs = [WHITE, RED, BLACK]
        words = ["STOP", "DON'T", "TURN"]
        c.rect(0, 0, c.w, c.h, fill=bgs[idx])
        c.text(words[idx], c.w * 0.50, c.h * 0.44, size=128, color=fgs[idx], role="en_serif", bold=True, track_id=f"fc_{idx}", pass_check=True, shadow=None)
    else:
        c.rect(0, 0, c.w, c.h, fill=BLACK)
        cx, cy = c.w * 0.50, c.h * 0.45
        for k in range(5):
            r = (480 - k * 85) * s
            c.rect(cx - r, cy - r * 0.58, r * 2, r * 1.16, stroke=RED if k % 2 == 0 else WHITE, width=3.5 * s)
        c.rect(cx - 52 * s, cy - 86 * s, 104 * s, 172 * s, fill=WHITE)
        ta = eo(seg(lt, 1.0, 1.15)) * (1.0 - seg(lt, sd - 0.12, sd))
        c.text("पीछे मत देखो", cx, c.h * 0.22, size=56, color=WHITE, role="hi_serif", bold=True, alpha=ta, track_id="tfc_hi", shadow=None)
        c.text("DON'T LOOK BACK", cx, c.h * 0.31, size=26, color=RED, role="en_serif", bold=True, alpha=ta, track_id="tfc_en", shadow=None)
    fx.post_pass(c, "vignette")


def shot_symmetric_stairs(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=BLACK)
    cx = c.w * 0.50
    for st in range(10):
        w = (880 - st * 68) * s
        yy = c.h * 0.72 - st * 34 * s
        c.rect(cx - w * 0.5, yy, w, 24 * s, fill=WHITE if st % 2 == 0 else RED)
    c.rect(cx - 54 * s, c.h * 0.16, 108 * s, 170 * s, fill=WHITE)
    c.circle(cx, c.h * 0.26, 22 * s, fill=BLACK)
    c.polygon([(cx - 32 * s, c.h * 0.38), (cx + 32 * s, c.h * 0.38), (cx + 22 * s, c.h * 0.28), (cx - 22 * s, c.h * 0.28)], fill=BLACK)
    _draw_rails(c, "WAIT", "BEHIND")


def shot_rain_step(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=RED)
    c.rect(0, 0, c.w * 0.50, c.h, fill=BLACK)
    beats = int(lt / 0.4)
    sc_fig = 0.55 + min(5, beats) * 0.22
    fx_p, fy_p = c.w * 0.74, c.h * 0.48
    c.circle(fx_p, fy_p - 76 * s * sc_fig, 28 * s * sc_fig, fill=BLACK)
    c.polygon([(fx_p - 44 * s * sc_fig, fy_p + 80 * s * sc_fig), (fx_p + 44 * s * sc_fig, fy_p + 80 * s * sc_fig), (fx_p + 26 * s * sc_fig, fy_p - 42 * s * sc_fig), (fx_p - 26 * s * sc_fig, fy_p - 42 * s * sc_fig)], fill=BLACK)
    c.text("STEPPING CLOSER", c.w * 0.25, c.h * 0.44, size=34, color=WHITE, role="en_serif", bold=True, track_id="rain_step", shadow=None)
    _draw_rails(c, "PHONE", "STEPS")


def shot_nine_panes(c, lt, sd):
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill=BLACK)
    tilt = eo(seg(lt, 0.35, 0.75)) * 18.0 * s
    for r in range(3):
        for col in range(3):
            px = c.w * 0.50 + (col - 1) * c.w * 0.18 - c.w * 0.08
            py = c.h * 0.12 + r * c.h * 0.205
            pw, ph = c.w * 0.16, c.h * 0.175
            is_red = (r + col) % 2 == 1
            c.rect(px, py, pw, ph, fill=RED if is_red else WHITE, stroke=BLACK, width=4.0 * s)
            hx = px + pw * 0.5 + tilt
            hy = py + ph * 0.5
            c.circle(hx, hy, 34 * s, fill=BLACK)
            c.ellipse(hx - 12 * s, hy - 2 * s, 6 * s, 3.0 * s, fill=WHITE)
            c.ellipse(hx + 12 * s, hy - 2 * s, 6 * s, 3.0 * s, fill=WHITE)
    _draw_rails(c, "YOUR", "TURN")


film.scene("flash_corridor", 4.9, shot_flash_corridor)
film.scene("symmetric_stairs", 4.8, shot_symmetric_stairs)
film.scene("rain_step", 4.5, shot_rain_step)
film.scene("nine_panes", 4.3, shot_nine_panes)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
