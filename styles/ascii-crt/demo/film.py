"""CRT ASCII Terminal — CORE-09 Deep Probe (P3 amber monochrome character grid, 80->20->200 cols, one ice-blue aquifer)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.film_light import apply_crt_scanlines, draw_crt_terminal_shell

STYLE = "ascii-crt"

film = Film(
    title_hi="डीप कोर · लॉग 09",
    title_en="CORE-09.LOG · GEOTHERMAL",
    style=STYLE,
    dur=18.5,
    still_t=10.6,
)

film.cue(0.4, 4.4, "मोनोक्रोम एम्बर सीआरटी पर भू-तापीय ड्रिल की पुरानी लॉग फ़ाइल जागती है।", "P3 amber CRT powers on — monochrome glyphs log deep-crust telemetry.")
film.cue(4.8, 9.2, "स्केल ज़ूम इन होता है — 80 कॉलम से विशाल टाइप किए अक्षरों में।", "Character grid pushes from 80 columns into large command prompts.")
film.cue(9.6, 13.8, "अक्षरों के घनत्व से मैग्मा चैंबर बनता है — और एक बर्फीली नीली जलधारा चमकती है।", "Dense glyphs form magma strata — one ice-blue aquifer triggers on the beat.")
film.cue(14.2, 18.2, "फ़्रैक्टल ज़ूम से एक 'C' के भीतर सैकड़ों लॉग दर्ज हैं — फिर बिंदु शांत होता है।", "Zoom into one glyph reveals nested logs before CRT power drops to a dot.")

# Cold analog synth score (no chiptune) + digital-zero silence beat 9.2..9.6
_seq = [50, 53, 57, 62, 57, 53, 50, 55]
for i in range(44):
    t0 = i * 0.42
    if 9.1 <= t0 <= 9.65:
        continue
    p = _seq[i % len(_seq)]
    film.note(t0, "pulse", p, dur=0.18, vel=0.35, pan=-0.15 if i % 2 == 0 else 0.15)
    if i % 4 == 0:
        film.note(t0, "sub", p - 12, dur=0.72, vel=0.48)
    if i == 24:
        film.note(t0, "pad", 66, dur=2.2, vel=0.45)  # Warm chord at blue aquifer reveal

film.hit("crt_degauss", at=0.05, gain=0.62)
for k in range(5):
    film.hit("key_clack", at=1.2 + k * 0.24, gain=0.45)
film.hit("modem_chirp", at=5.2, gain=0.46)
film.hit("bell_chime", at=9.8, gain=0.44)
film.hit("scope_zap", at=17.4, gain=0.55)


def _draw_ascii_rock_picture(c, gx: float, gy: float, gw: float, gh: float, blue_on: bool, t: float) -> None:
    cols, rows = 76, 18
    ch = gh / rows
    cw = gw / cols
    ramp = " .:-=+*#%@"
    for r in range(rows):
        ny = (r / rows) * 2.0 - 1.0
        amber_mid = [" "] * cols
        amber_hot = [" "] * cols
        blue_row = [" "] * cols
        has_mid = False
        has_hot = False
        has_blue = False
        for col in range(cols):
            nx = (col / cols) * 2.0 - 1.0
            ridge = -0.35 + 0.22 * math.sin(nx * 3.1)
            chamber = math.hypot(nx * 0.9, (ny - 0.35) * 1.4)
            vein = abs(ny - (0.05 + 0.18 * math.sin(nx * 4.0 + t * 0.4)))
            if blue_on and vein < 0.12:
                blue_row[col] = "~" if (col + int(t * 8)) % 2 == 0 else "="
                has_blue = True
                continue
            if chamber < 0.42:
                dens = 0.92 - chamber * 1.1
            elif ny > ridge:
                dens = 0.24 + 0.42 * max(0.0, ny - ridge)
            else:
                dens = 0.0
            if dens > 0.08:
                gi = min(len(ramp) - 1, max(1, int(dens * (len(ramp) - 1))))
                if dens > 0.65:
                    amber_hot[col] = ramp[gi]
                    has_hot = True
                else:
                    amber_mid[col] = ramp[gi]
                    has_mid = True
        y_pos = gy + (r + 0.5) * ch
        x_start = gx + cw * 1.2
        if has_mid:
            c.text("".join(amber_mid), x_start, y_pos, size=19, color="#FFB000", role="mono", align="left", shadow=None, pass_check=True)
        if has_hot:
            c.text("".join(amber_hot), x_start, y_pos, size=19, color="#FFEBB8", role="mono", align="left", bold=True, shadow=None, pass_check=True)
        if has_blue:
            c.text("".join(blue_row), x_start, y_pos, size=19, color="#B8E0FF", role="mono", align="left", bold=True, shadow=None, pass_check=True)


def scene_boot(c, lt: float, sd: float) -> None:
    pwr = eo(seg(lt, 0.0, 0.75))
    gx, gy, gw, gh = draw_crt_terminal_shell(c, lt, power=pwr)
    if pwr > 0.75:
        lines = [
            "CORE-09 GEOTHERMAL MONITOR  REV 4.2",
            "DEPTH: 3,420 M   PRESSURE: 88.4 MPA",
            "READING LOG: /VAR/CORES/DRILL_09.DAT",
            "THERMAL ANOMALY DETECTED AT SECTOR 4...",
            "_",
        ]
        show_n = min(len(lines), 1 + int((lt - 0.7) * 1.4))
        for i in range(show_n):
            txt = lines[i] if i < show_n - 1 or int(lt * 3) % 2 == 0 else lines[i]
            c.text(txt, gx + 24 * c.scale, gy + (40 + i * 38) * c.scale, size=20, color="#FFB000", role="mono", align="left", bold=True, shadow=None)
        ta = eo(seg(lt, 0.8, 1.3)) * (1.0 - seg(lt, sd - 0.12, sd))
        if ta > 0.05:
            c.text("डीप कोर · लॉग 09", gx + gw * 0.5, gy + gh * 0.58, size=40, color="#FFEBB8", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="ac_hi")
            c.text("CORE-09.LOG · P3 AMBER", gx + gw * 0.5, gy + gh * 0.67, size=20, color="#FFB000", role="mono", bold=True, alpha=ta, shadow=None, track_id="ac_en")
    apply_crt_scanlines(c, lt)


def scene_zoom(c, lt: float, sd: float) -> None:
    gx, gy, gw, gh = draw_crt_terminal_shell(c, lt + 4.5, power=1.0)
    u = eo(seg(lt, 0.1, 1.6))
    sz = int(22 + 34 * u)
    c.text("PROBE: SCAN_STRATA()", gx + gw * 0.5, gy + gh * 0.30, size=sz, color="#FFEBB8", role="mono", bold=True, shadow=None, pass_check=True)
    c.text("TEMP = 412.6 C   AQUIFER = ?", gx + gw * 0.5, gy + gh * 0.44, size=int(sz * 0.72), color="#FFB000", role="mono", shadow=None, pass_check=True)
    blink = "#" if int(lt * 3.0) % 2 == 0 else " "
    c.text(f"RUN>{blink}", gx + gw * 0.5, gy + gh * 0.56, size=int(sz * 0.78), color="#FFB000", role="mono", bold=True, shadow=None)
    apply_crt_scanlines(c, lt + 4.5)


def scene_aquifer(c, lt: float, sd: float) -> None:
    gx, gy, gw, gh = draw_crt_terminal_shell(c, lt + 9.0, power=1.0)
    _draw_ascii_rock_picture(c, gx, gy + 12 * c.scale, gw, gh * 0.70, blue_on=(lt > 0.5), t=lt)
    c.text("[ICE-BLUE AQUIFER DETECTED]", gx + gw * 0.5, gy + gh * 0.74, size=18, color="#B8E0FF", role="mono", bold=True, shadow=None, pass_check=True)
    apply_crt_scanlines(c, lt + 9.0)


def scene_poweroff(c, lt: float, sd: float) -> None:
    pwr = 1.0 - eo(seg(lt, 3.6, 4.7))
    gx, gy, gw, gh = draw_crt_terminal_shell(c, lt + 13.5, power=pwr)
    if pwr > 0.92:
        # Fractal large 'C' built out of sub-log lines
        c.text("C", gx + gw * 0.5, gy + gh * 0.36, size=170, color=(255, 176, 0, 120), role="mono", bold=True, shadow=None)
        for k in range(4):
            c.text(f"09:{40+k} CORE WATER CONFIRMED", gx + gw * 0.5, gy + gh * (0.26 + k * 0.08), size=16, color="#B8E0FF", role="mono", bold=True, shadow=None)
    apply_crt_scanlines(c, lt + 13.5)


film.scene("boot", 4.5, scene_boot)
film.scene("zoom", 4.5, scene_zoom)
film.scene("aquifer", 4.5, scene_aquifer)
film.scene("poweroff", 5.0, scene_poweroff)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
