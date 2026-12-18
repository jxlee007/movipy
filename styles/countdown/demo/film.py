"""Live Countdown Split-Screen — Spillway Gate 4 Release (real-time T-/T+ #FF5B1F clock, 1->2->4->6->ONE at zero, sync chips)."""
from __future__ import annotations

import math

from movipy import Film, eo, seg
from movipy.engines.edit_doc import draw_countdown_clock, draw_sync_chip

STYLE = "countdown"

film = Film(
    title_hi="जलद्वार परीक्षण · T−00",
    title_en="SPILLWAY GATE 4 · LIVE SYNC",
    style=STYLE,
    dur=18.5,
    fps=30,
    still_t=7.4,
)

film.cue(0.4, 4.4, "नियंत्रण कक्ष से लाइव घड़ी उलटी गिनती शुरू करती है — सभी कैमरे एक समय पर हैं।", "Control loop live: T-minus ten seconds — cameras lock to master clock.")
film.cue(4.8, 9.2, "शून्य के करीब छह कैमरे एक साथ खुलते हैं — हर खाने में ठीक एक ही सेकंड है।", "Final five seconds: six synchronized views track the sluice lock pressure.")
film.cue(9.6, 13.8, "शून्य पर सारे खाने एक तस्वीर में विलीन — जलद्वार से तेज़ धारा निकलती है।", "T-zero: split cells merge full-screen as Gate 4 releases monsoon surge.")
film.cue(14.2, 18.2, "घड़ी अब नारंगी से काली होकर बीता समय गिनती है — अगला चरण दो मिनट में।", "Post-zero clock inverts solid orange — second countdown to crest check.")

# 60 BPM exact 1-second pips + low synth drone opening + quarter-second silence before T=0 (t=10.0)!
for sec_i in range(18):
    if sec_i == 9:
        continue  # Quarter-second tension silence just before zero!
    t_pip = sec_i + 0.0
    pitch_pip = 1850.0 if 6 <= sec_i < 10 else (1520.0 if sec_i < 6 else 1180.0)
    film.hit("countdown_pip", at=t_pip, f0=pitch_pip, gain=0.52, pan=-0.12 if sec_i % 2 == 0 else 0.12)
    film.note(t_pip, "sub", 36 if sec_i < 10 else 41, dur=0.75, vel=0.38)

film.hit("brass_stab", at=10.0, f0=196.0, gain=0.72)
film.hit("bell_chime", at=10.02, f0=587.3, gain=0.58)
film.hit("press_stamp", at=4.8, gain=0.45)


def _draw_dam_cam(c, x: float, y: float, w: float, h: float, label: str, t_rel: float, synced: bool, cam_kind: str) -> None:
    s = c.scale
    c.rect(x, y, w, h, fill="#0D1217", stroke="#2E3238", width=1.4 * s)
    if cam_kind == "gate":
        # Massive concrete spillway pillars + rushing cyan/white water after zero
        c.rect(x + w * 0.15, y + h * 0.18, w * 0.14, h * 0.68, fill="#38424D")
        c.rect(x + w * 0.71, y + h * 0.18, w * 0.14, h * 0.68, fill="#38424D")
        gate_lift = eo(seg(t_rel, 0.0, 2.2)) * h * 0.28
        c.rect(x + w * 0.29, y + h * 0.42 - gate_lift, w * 0.42, h * 0.34, fill="#1F2933", stroke="#FF5B1F" if t_rel >= 0 else "#7C878D", width=2.0 * s)
        if t_rel >= 0:
            surge_h = h * (0.20 + 0.14 * math.sin(t_rel * 8.0))
            c.rect(x + w * 0.29, y + h * 0.68, w * 0.42, surge_h, fill="#8CE2FF")
    elif cam_kind == "gauge":
        # Hydraulic psi bar & telemetry line
        psi = 0.72 + (0.18 if t_rel < 0 else -0.42 * min(1.0, t_rel * 0.4))
        c.rect(x + w * 0.14, y + h * 0.56, w * 0.72, 18 * s, fill="#1A2229")
        c.rect(x + w * 0.14, y + h * 0.56, w * 0.72 * psi, 18 * s, fill="#FF5B1F" if t_rel < 0 else "#34D399")
        c.text(f"{int(psi * 420)} kPa", x + w * 0.5, y + h * 0.42, size=18, color="#F2F5F7", role="mono", bold=True, shadow=None, pass_check=True)
    else:
        # Reservoir surface waves & dam wall crest
        c.rect(x, y + h * 0.54, w, h * 0.46, fill="#17384D")
        for wv in range(3):
            wy = y + h * (0.64 + wv * 0.11)
            c.line(x + 12 * s, wy, x + w - 12 * s, wy, color="#4CA3C9", width=1.6 * s)
    draw_sync_chip(c, x + 8 * s, y + 8 * s, label, synced=synced)


def scene_early(c, lt: float, sd: float) -> None:
    s = c.scale
    t_rel = lt - 10.0  # Starts at T-10.0
    c.rect(0, 0, c.w, c.h, fill="#06080A")
    # 2-cell split transitions cleanly on cue at 2.2s
    if lt < 2.2:
        _draw_dam_cam(c, 24 * s, 24 * s, c.w - 48 * s, c.h - 170 * s, "CAM 01", t_rel, True, "gate")
    else:
        cw = (c.w - 58 * s) * 0.5
        _draw_dam_cam(c, 24 * s, 24 * s, cw, c.h - 170 * s, "CAM 01", t_rel, True, "gate")
        _draw_dam_cam(c, 34 * s + cw, 24 * s, cw, c.h - 170 * s, "TELEM", t_rel, True, "gauge")
    draw_countdown_clock(c, c.w * 0.5, c.h * 0.68, 300 * s, 118 * s, t_rel, "HYDRAULIC CHECK")


def scene_multi_grid(c, lt: float, sd: float) -> None:
    s = c.scale
    t_rel = (lt + 4.5) - 10.0  # T-5.5 -> T-1.0
    c.rect(0, 0, c.w, c.h, fill="#06080A")
    # 3x2 grid with center clock cell — cells light up approaching zero!
    cw = (c.w - 64 * s) / 3.0
    ch = (c.h - 200 * s) / 2.0
    specs = [
        (0, 0, "CAM 01", True, "gate"),
        (1, 0, "CAM 02", True, "water"),
        (2, 0, "VALVE B", False, "gauge"),
        (0, 1, "CAM 04", True, "water"),
        (2, 1, "CREST", True, "gate"),
    ]
    for col, row, lbl, sy, kind in specs:
        _draw_dam_cam(c, 24 * s + col * (cw + 8 * s), 20 * s + row * (ch + 8 * s), cw, ch, lbl, t_rel, sy, kind)
    draw_countdown_clock(c, 24 * s + cw + 8 * s + cw * 0.5, 20 * s + ch + 8 * s + ch * 0.5, cw, ch, t_rel, "LOCK ARMED")


def scene_zero_merge(c, lt: float, sd: float) -> None:
    s = c.scale
    t_rel = (lt + 9.0) - 10.0  # T-1.0 -> T+3.5 (crosses zero at lt=1.0!)
    c.rect(0, 0, c.w, c.h, fill="#06080A")
    _draw_dam_cam(c, 16 * s, 16 * s, c.w - 32 * s, c.h - 150 * s, "CAM 01 · FULL", t_rel, True, "gate")
    if -0.05 <= t_rel <= 0.25:
        c.rect(0, 0, c.w, c.h, fill=(255, 248, 236, int(170 * (1.0 - max(0.0, t_rel) / 0.25))))
    draw_countdown_clock(c, c.w - 190 * s, 95 * s, 290 * s, 118 * s, t_rel, "SPILL RELEASE" if t_rel >= 0 else "FINAL COUNT")


def scene_post_checklist(c, lt: float, sd: float) -> None:
    s = c.scale
    t_rel = (lt + 13.5) - 10.0  # T+3.5 -> T+8.5
    c.rect(0, 0, c.w, c.h, fill="#06080A")
    cw = (c.w - 58 * s) * 0.5
    _draw_dam_cam(c, 24 * s, 24 * s, cw, c.h - 170 * s, "CAM 01", t_rel, True, "gate")
    # Right cell: Planned vs Heard verification checklist
    rx, ry = 34 * s + cw, 24 * s
    c.rect(rx, ry, cw, c.h - 170 * s, fill="#0B0E11", stroke="#2E3238", width=1.4 * s)
    c.text("PLANNED VS HEARD LOG", rx + cw * 0.5, ry + 32 * s, size=18, color="#F2F5F7", role="mono", bold=True, shadow=None, pass_check=True)
    rows = [("SEAL LIFT", "HEARD +0.1s"), ("GATE 4 OPEN", "HEARD +0.0s"), ("FLOW STABLE", "HEARD +4.2s")]
    for idx, (m_name, badge) in enumerate(rows):
        my = ry + (88 + idx * 58) * s
        c.rect(rx + 24 * s, my, cw - 48 * s, 42 * s, fill="#14181D", stroke="#2E3238", width=1.0 * s)
        c.text(m_name, rx + 110 * s, my + 21 * s, size=15, color="#F2F5F7", role="mono", bold=True, shadow=None, pass_check=True)
        c.rect(rx + cw - 165 * s, my + 9 * s, 128 * s, 24 * s, fill="#FF3B30")
        c.text(badge, rx + cw - 101 * s, my + 21 * s, size=12, color="#F2F5F7", role="mono", bold=True, shadow=None, pass_check=True)
    draw_countdown_clock(c, c.w - 180 * s, c.h - 170 * s, 270 * s, 112 * s, t_rel, "POST ZERO +T")


film.scene("early", 4.5, scene_early)
film.scene("grid", 4.5, scene_multi_grid)
film.scene("zero", 4.5, scene_zero_merge)
film.scene("post", 5.0, scene_post_checklist)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
