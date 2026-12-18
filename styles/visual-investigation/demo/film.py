"""Visual Investigation — Km 42 Signal Relay Audit (#0B0C0E desk, monochrome footage/radiograms, clockwise #FF4A2E circle + 2x loupe, 3-col sync, evidence map)."""
from __future__ import annotations


from movipy import Film, eo, seg
from movipy.engines.edit_doc import draw_forensic_circle_loupe

STYLE = "visual-investigation"

film = Film(
    title_hi="संकेत विफलता · जांच",
    title_en="KM 42 RELAY · AUDIT",
    style=STYLE,
    dur=18.5,
    still_t=11.0,
)

film.cue(0.4, 4.4, "चौकी की सीसीटीवी छवि जमती है — लाल घेरा टूटे रिले बॉक्स को बड़ा दिखाता है।", "CCTV frame freezes: red forensic ring isolates tripped breaker at Km 42.")
film.cue(4.8, 9.2, "तीन स्तंभ — रेडियो लॉग, फोटो और ट्रैक चार्ट एक ही T+14 सेकंड घड़ी पर मिलते हैं।", "Three-column sync grid: radio log, yard photo and chart meet at T+14.0.")
film.cue(9.6, 13.8, "टेलीटाइप तार और वोल्टेज ग्राफ़ की लाल सूई एक ही सेकंड पर खराबी साबित करती हैं।", "Teletype dispatch card links directly to voltage drop on the playhead.")
film.cue(14.2, 18.2, "अंतिम साक्ष्य मानचित्र — ज्ञात तथ्य और अनसुलझे प्रश्न दो अलग स्तंभों में बंटे हैं।", "Final evidence map separates confirmed failures from unresolved questions.")

# Contrabass D drone + 0.5s pendulum tick + Dm pizzicato ostinato + Morse/teletype clicks + impact thump
_dm = [50, 53, 57, 58, 55, 57]
for i in range(37):
    t0 = i * 0.50
    film.hit("key_clack", at=t0, gain=0.35 if (i % 2 == 0) else 0.22, pan=-0.15)
    film.note(t0, "sub", 38, dur=0.85, vel=0.36)
    if t0 < 14.0:
        film.note(t0, "piano", _dm[i % len(_dm)] + 12, dur=0.22, vel=0.36, pan=0.14)

film.hit("camera_shutter", at=0.8, gain=0.62)
film.hit("telegraph_dit", at=9.8, gain=0.52)
film.hit("telegraph_dit", at=10.1, gain=0.52)
film.hit("press_stamp", at=14.6, gain=0.58)
film.note(14.5, "pad", 50, dur=3.5, vel=0.40)


def scene_freeze_loupe(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#0B0C0E")
    # Monochrome CCTV relay yard panel + white freeze flash
    px, py, pw, ph = 60 * s, 54 * s, c.w * 0.56, c.h * 0.68
    c.rect(px, py, pw, ph, fill="#1E2024", stroke="#2E3238", width=1.6 * s)
    c.rect(px + pw * 0.35, py + ph * 0.25, pw * 0.30, ph * 0.55, fill="#383C44", stroke="#525862", width=2.0 * s)
    # Tripped switch spark spot
    tx, ty = px + pw * 0.50, py + ph * 0.44
    c.rect(tx - 16 * s, ty - 16 * s, 32 * s, 32 * s, fill="#D8D6D0")
    c.line(tx - 12 * s, ty + 10 * s, tx + 14 * s, ty - 12 * s, color="#141619", width=3.0 * s)
    if 0.6 <= lt <= 0.74:
        c.rect(px, py, pw, ph, fill=(236, 234, 228, 165))
    # Top-left source tag & stopwatch
    c.text("CCTV · YARD B 02:14:08", px + 150 * s, py + 24 * s, size=14, color="#ECEAE4", role="mono", bold=True, shadow=None, pass_check=True)
    # Clockwise red ring + leader + 2x cropped loupe box on right
    ring_u = eo(seg(lt, 0.7, 1.5))
    draw_forensic_circle_loupe(c, tx, ty, 38, ring_u, "TRIPPED BREAKER", c.w * 0.65, c.h * 0.22)
    if ring_u > 0.75:
        lx, ly, lw, lh = c.w * 0.65, c.h * 0.28, c.w * 0.28, c.h * 0.38
        c.rect(lx, ly, lw, lh, fill="#1E2024", stroke="#FF4A2E", width=2.0 * s)
        c.rect(lx + lw * 0.36, ly + lh * 0.36, lw * 0.28, lh * 0.28, fill="#D8D6D0")
        c.line(lx + lw * 0.38, ly + lh * 0.60, lx + lw * 0.62, ly + lh * 0.40, color="#141619", width=5.0 * s)
        c.text("2.0x CROP · VERIFIED", lx + lw * 0.5, ly + lh - 22 * s, size=13, color="#FF4A2E", role="mono", bold=True, shadow=None, pass_check=True)


def scene_sync_grid(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#0B0C0E")
    sw_t = 12.0 + lt
    c.text(f"SYNC CLOCK · T+{sw_t:04.1f}s", c.w * 0.5, 42 * s, size=24, color="#FF4A2E", role="mono", bold=True, shadow=None, pass_check=True)
    cols = [("LOG · STATION 4", 0.2), ("PHOTO · RELAY", 0.8), ("WAVE · VOLTS", 1.4)]
    cw = (c.w - 152 * s) / 3.0
    for idx, (lbl, t_on) in enumerate(cols):
        cx0 = 60 * s + idx * (cw + 16 * s)
        c.rect(cx0, 74 * s, cw, c.h * 0.64, fill="#141619", stroke="#FF4A2E" if lt >= t_on else "#2E3238", width=1.6 * s)
        if lt >= t_on:
            c.text(lbl, cx0 + cw * 0.5, 102 * s, size=15, color="#ECEAE4", role="mono", bold=True, shadow=None, pass_check=True)
            if idx == 0:
                c.rect(cx0 + 18 * s, 140 * s, cw - 36 * s, 140 * s, fill="#E4E0D4")
                c.text("02:14:14 FAULT B", cx0 + cw * 0.5, 200 * s, size=16, color="#1D1D1B", role="mono", bold=True, shadow=None, pass_check=True)
            elif idx == 1:
                c.circle(cx0 + cw * 0.5, 230 * s, 54 * s, fill="#2E3238", stroke="#FF4A2E", width=2.4 * s)
            else:
                pts = [(cx0 + 16 * s + k * (cw - 32 * s) / 10, 230 * s + (40 * s if k > 6 else -25 * s)) for k in range(11)]
                c.polyline(pts, color="#ECEAE4", width=2.4 * s)
    # Sync line across all three columns at T+14.0
    if sw_t >= 14.0:
        c.line(60 * s, 230 * s, c.w - 60 * s, 230 * s, color="#FF4A2E", width=2.2 * s)


def scene_telegram_chart(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#0B0C0E")
    # Typeset paper telegram card top-left + telemetry chart bottom with #FF4A2E red playhead
    tx, ty, tw, th = 64 * s, 54 * s, c.w * 0.48, 178 * s
    c.rect(tx, ty, tw, th, fill="#E4E0D4", stroke="#2E3238", width=1.6 * s)
    c.text("TRANSCRIPTION · LOG 41B", tx + tw * 0.5, ty + 28 * s, size=15, color="#1D1D1B", role="mono", bold=True, shadow=None, pass_check=True)
    hl = eo(seg(lt, 0.3, 1.0))
    c.rect(tx + 24 * s, ty + 78 * s, (tw - 48 * s) * hl, 30 * s, fill=(255, 74, 46, 135))
    c.text("NO BACKUP SWITCH RESPONSE AT 02:14:14", tx + tw * 0.5, ty + 93 * s, size=16, color="#1D1D1B", role="mono", bold=True, shadow=None, pass_check=True)
    # Lower voltage telemetry chart with playhead & dashed red leader
    cx0, cy0, cw, ch = 64 * s, c.h * 0.48, c.w - 128 * s, c.h * 0.28
    c.rect(cx0, cy0, cw, ch, fill="#141619", stroke="#2E3238", width=1.4 * s)
    pts = [(cx0 + (k / 16.0) * cw, cy0 + (ch * 0.25 if k < 10 else ch * 0.78)) for k in range(17)]
    c.polyline(pts, color="#ECEAE4", width=2.8 * s)
    px_line = cx0 + cw * (0.35 + 0.35 * (lt / sd))
    c.line(px_line, cy0, px_line, cy0 + ch, color="#FF4A2E", width=2.6 * s)
    c.line(tx + tw * 0.7, ty + th, px_line, cy0, color="#FF4A2E", width=1.8 * s)


def scene_evidence_map(c, lt: float, sd: float) -> None:
    s = c.scale
    c.rect(0, 0, c.w, c.h, fill="#0B0C0E")
    # Two columns: KNOWN (red check) vs UNRESOLVED (dashed grey box) + schematic diagram
    cw = (c.w - 152 * s) * 0.5
    c.rect(60 * s, 56 * s, cw, c.h * 0.68, fill="#141619", stroke="#2E3238", width=1.4 * s)
    c.text("KNOWN · प्रमाणित", 60 * s + cw * 0.5, 92 * s, size=22, color="#ECEAE4", role="hi_sans", bold=True, shadow=None, track_id="vi_known")
    for idx, line in enumerate(("BREAKER TRIP AT 02:14:14", "BACKUP COIL DISCONNECTED")):
        yy = 148 * s + idx * 72 * s
        c.rect(86 * s, yy, 24 * s, 24 * s, stroke="#FF4A2E", width=2.2 * s)
        c.polyline([(90 * s, yy + 12 * s), (97 * s, yy + 19 * s), (108 * s, yy + 5 * s)], color="#FF4A2E", width=2.6 * s)
        c.text(line, 128 * s + cw * 0.38, yy + 12 * s, size=15, color="#ECEAE4", role="mono", bold=True, shadow=None, pass_check=True)
    rx = 92 * s + cw
    c.rect(rx, 56 * s, cw, c.h * 0.68, fill="#141619", stroke="#4A4F57", width=1.4 * s)
    c.text("UNRESOLVED · शेष जांच", rx + cw * 0.5, 92 * s, size=22, color="#8B9097", role="hi_sans", bold=True, shadow=None, track_id="vi_unres")
    c.rect(rx + 28 * s, 148 * s, cw - 56 * s, 96 * s, stroke="#FF4A2E", width=1.8 * s)
    c.text("MANUAL BYPASS LOG MISSING (~02:10)", rx + cw * 0.5, 196 * s, size=15, color="#ECEAE4", role="mono", bold=True, shadow=None, pass_check=True)


film.scene("loupe", 4.5, scene_freeze_loupe)
film.scene("sync", 4.5, scene_sync_grid)
film.scene("chart", 4.5, scene_telegram_chart)
film.scene("map", 5.0, scene_evidence_map)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
