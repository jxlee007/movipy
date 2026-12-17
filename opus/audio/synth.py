"""Zero-download NumPy synthesizer for authentic film scores across style sound palettes."""
from __future__ import annotations

import numpy as np
from .pluck import midi, pluck
from .sfx import SR, add, bp, lp, noise


def _hz(p) -> float:
    return 440.0 * (2.0 ** ((midi(p) - 69.0) / 12.0))


def synth_note(
    inst: str,
    pitch,
    dur: float,
    vel: float = 0.75,
) -> np.ndarray:
    """Fast procedural note in 48 kHz mono float32 without downloading external sample packs."""
    if inst in ("sitar", "sarod", "santoor", "tanpura", "guqin", "pipa", "koto", "banjo", "harp", "kalimba", "music_box", "nylon_guitar"):
        return pluck(inst, pitch, dur=dur, vel=vel)

    f = _hz(pitch)
    n = max(1, int((dur + 0.35) * SR))
    t = np.arange(n) / SR
    dn = max(1, int(dur * SR))

    if inst in ("chip", "pulse", "retro"):
        raw = np.sign(np.sin(2 * np.pi * f * t)) * 0.45 + np.sign(np.sin(4 * np.pi * f * t)) * 0.15
        env = np.exp(-t / max(0.15, dur * 0.8))
    elif inst in ("brass", "horn", "trumpet"):
        raw = sum((1.0 / (k + 0.5)) * np.sin(2 * np.pi * f * k * t) for k in range(1, 6))
        env = np.minimum(1.0, t / 0.04) * np.exp(-np.maximum(0.0, t - dur) / 0.12)
    elif inst in ("bell", "celesta", "chime", "glockenspiel"):
        raw = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.3) + 0.25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / 0.18)
        env = np.minimum(1.0, t / 0.004) * np.exp(-t / max(0.3, dur * 0.9))
    elif inst in ("bass", "upright_bass", "sub"):
        raw = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.18 * np.sin(6 * np.pi * f * t)
        env = np.minimum(1.0, t / 0.015) * np.exp(-t / max(0.25, dur * 0.7))
    elif inst in ("pad", "strings", "drone"):
        raw = (
            np.sin(2 * np.pi * f * t) * 0.5
            + np.sin(2 * np.pi * (f * 1.003) * t) * 0.3
            + np.sin(2 * np.pi * (f * 0.997) * t) * 0.3
            + np.sin(4 * np.pi * f * t) * 0.12
        )
        env = np.minimum(1.0, t / 0.18) * np.exp(-np.maximum(0.0, t - dur) / 0.25)
    elif inst in ("woodwind", "bansuri", "flute", "clarinet"):
        vib = 1.0 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
        raw = np.sin(2 * np.pi * f * vib * t) + 0.22 * np.sin(4 * np.pi * f * vib * t) + lp(noise(n / SR), 2200) * 0.06
        env = np.minimum(1.0, t / 0.06) * np.exp(-np.maximum(0.0, t - dur) / 0.15)
    else:
        # Warm electric/acoustic key voice
        raw = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.4) + 0.15 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.2)
        env = np.minimum(1.0, t / 0.006) * np.exp(-t / max(0.25, dur * 0.85))

    y = raw * env * vel * 0.25
    if dn < n:
        y[dn:] *= np.exp(-np.arange(n - dn) / (0.08 * SR))
    k = min(len(y), 480)
    y[-k:] *= np.linspace(1.0, 0.0, k)
    return y.astype(np.float32)


def tabla_hit(kind: str = "na", v: float = 0.8) -> np.ndarray:
    d = 0.32
    t = np.arange(int(d * SR)) / SR
    if kind == "ge":
        f = 95.0 * (1.0 - 0.32 * np.minimum(1.0, t / 0.14))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
    else:
        y = (np.sin(2 * np.pi * 310 * t) + 0.55 * np.sin(2 * np.pi * 620 * t)) * np.exp(-t / 0.045)
        y += bp(noise(d), 1500, 5000) * np.exp(-t / 0.006) * 0.4
    return (y * v * 0.38).astype(np.float32)


def render_score(events: list[tuple], dur: float, room_mix: float = 0.15) -> np.ndarray:
    """Render [(t, inst, pitch_or_hit, dur, vel, pan), ...] into stereo float32 @ 48 kHz."""
    buf = np.zeros((max(1, int(dur * SR)), 2), dtype=np.float32)
    for ev in events:
        t0, inst, pitch, ndur, vel, pan = (list(ev) + [0.5, 0.7, 0.0])[:6]
        if inst == "tabla":
            y = tabla_hit(str(pitch or "na"), v=float(vel))
        else:
            y = synth_note(inst, pitch, float(ndur or 0.5), vel=float(vel))
        add(buf, y, float(t0), gain=1.0, pan=float(pan))
    if room_mix > 0.01:
        delay = int(0.023 * SR)
        if delay < len(buf):
            buf[delay:, 0] += buf[:-delay, 1] * room_mix
            buf[delay:, 1] += buf[:-delay, 0] * room_mix
    return buf
