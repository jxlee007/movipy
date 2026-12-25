"""Zero-download NumPy synthesizer for authentic film scores across style sound palettes."""
from __future__ import annotations

import warnings
import numpy as np
from .pluck import midi, pluck
from .sfx import SR, add, bp, lp, noise

PLUCK_INSTRUMENTS: tuple[str, ...] = (
    "sitar",
    "sarod",
    "santoor",
    "tanpura",
    "guqin",
    "pipa",
    "koto",
    "banjo",
    "harp",
    "kalimba",
    "music_box",
    "nylon_guitar",
    "acoustic_guitar",
    "upright_bass_pizz",
)

OSCILLATOR_INSTRUMENTS: tuple[str, ...] = (
    "chip",
    "pulse",
    "retro",
    "brass",
    "horn",
    "trumpet",
    "bell",
    "celesta",
    "chime",
    "glockenspiel",
    "bass",
    "upright_bass",
    "sub",
    "pad",
    "strings",
    "drone",
    "cello",
    "bowed_strings",
    "violin",
    "accordion",
    "musette",
    "concertina",
    "woodwind",
    "bansuri",
    "flute",
    "clarinet",
    "felt_piano",
    "piano",
    "marimba",
    "electric",
)

KNOWN_INSTRUMENTS: frozenset[str] = frozenset(PLUCK_INSTRUMENTS) | frozenset(OSCILLATOR_INSTRUMENTS) | {"tabla"}
_WARNED_INSTRUMENTS: set[str] = set()


def is_known_instrument(inst: str) -> bool:
    return inst in KNOWN_INSTRUMENTS


def _hz(p) -> float:
    return 440.0 * (2.0 ** ((midi(p) - 69.0) / 12.0))


def synth_note(
    inst: str,
    pitch,
    dur: float,
    vel: float = 0.75,
    strict: bool = False,
) -> np.ndarray:
    """Fast procedural note in 48 kHz mono float32 without downloading external sample packs."""
    if inst in PLUCK_INSTRUMENTS:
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
    elif inst in ("cello", "bowed_strings", "violin"):
        vib = 1.0 + 0.0055 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1.0, t / 0.25)
        ph = 2.0 * np.pi * np.cumsum(f * vib) / SR
        raw = sum((1.0 / (k**0.95)) * np.sin(k * ph) for k in range(1, 8)) * 0.42
        # Wood body resonances (110 Hz, 215 Hz, 460 Hz) + initial bow rosin bite
        rosin = bp(noise(n / SR), 1400, 4600) * np.exp(-t / 0.045) * 0.14
        raw = lp(raw, 2600.0) + rosin
        env = np.minimum(1.0, t / 0.09) * np.exp(-np.maximum(0.0, t - dur) / 0.18)
    elif inst in ("accordion", "musette", "concertina"):
        # Twin detuned musette reeds + woody bassoon fifth shimmer
        raw = (
            sum((1.0 / (k * 0.9)) * np.sin(2 * np.pi * f * k * t) for k in range(1, 6)) * 0.42
            + sum((1.0 / (k * 0.9)) * np.sin(2 * np.pi * (f * 1.0042) * k * t) for k in range(1, 5)) * 0.34
            + sum((1.0 / (k * 0.9)) * np.sin(2 * np.pi * (f * 0.9962) * k * t) for k in range(1, 5)) * 0.30
        )
        raw = lp(raw, 3400.0)
        env = np.minimum(1.0, t / 0.025) * np.exp(-np.maximum(0.0, t - dur) / 0.09)
    elif inst in ("woodwind", "bansuri", "flute", "clarinet"):
        vib = 1.0 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
        raw = np.sin(2 * np.pi * f * vib * t) + 0.22 * np.sin(4 * np.pi * f * vib * t) + lp(noise(n / SR), 2200) * 0.06
        env = np.minimum(1.0, t / 0.06) * np.exp(-np.maximum(0.0, t - dur) / 0.15)
    elif inst in ("felt_piano", "piano"):
        # Soft hammer felt piano: warm muted attack + gentle fundamental decay
        raw = np.sin(2 * np.pi * f * t) * 0.78 + np.sin(2 * np.pi * f * 2.0 * t) * 0.24 * np.exp(-t / 0.35) + np.sin(2 * np.pi * f * 3.0 * t) * 0.08 * np.exp(-t / 0.16)
        hammer = lp(noise(n / SR), 750) * np.exp(-t / 0.018) * 0.16
        raw = lp(raw, 1850.0) + hammer
        env = np.minimum(1.0, t / 0.016) * np.exp(-t / max(0.45, dur * 1.1))
    elif inst == "marimba":
        # Tuned rosewood bar (1 : 3.99 : 9.9 partials) + soft yarn mallet transient
        mallet = bp(noise(n / SR), 700, 2600) * np.exp(-t / 0.008) * 0.22
        raw = (
            np.sin(2 * np.pi * f * t) * 0.85
            + 0.28 * np.sin(2 * np.pi * (f * 3.99) * t) * np.exp(-t / 0.075)
            + 0.08 * np.sin(2 * np.pi * (f * 9.9) * t) * np.exp(-t / 0.025)
            + mallet
        )
        raw = lp(raw, 3600.0)
        env = np.minimum(1.0, t / 0.003) * np.exp(-t / max(0.16, dur * 0.55))
    elif inst == "electric":
        # FM tine electric keyboard (Rhodes-inspired carrier + decaying tine modulator + subtle tremolo)
        mod_index = 1.6 * np.exp(-t / 0.22) + 0.18
        mod = np.sin(2 * np.pi * (f * 1.0) * t) * mod_index
        bell_tine = 0.18 * np.sin(2 * np.pi * (f * 7.0) * t) * np.exp(-t / 0.055)
        trem = 0.90 + 0.10 * np.sin(2 * np.pi * 4.5 * t)
        raw = (np.sin(2 * np.pi * f * t + mod) * 0.72 + bell_tine) * trem
        raw = lp(raw, 4200.0)
        env = np.minimum(1.0, t / 0.005) * np.exp(-t / max(0.32, dur * 0.95))
    else:
        msg = f"Unknown instrument {inst!r}; no dedicated voice defined."
        if strict:
            raise ValueError(msg)
        if inst not in _WARNED_INSTRUMENTS:
            _WARNED_INSTRUMENTS.add(inst)
            warnings.warn(f"{msg} Falling back to generic key voice.", RuntimeWarning, stacklevel=2)
        # Generic key fallback (draft mode only)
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


def render_score(events: list[tuple], dur: float, room_mix: float = 0.15, strict: bool = False) -> np.ndarray:
    """Render [(t, inst, pitch_or_hit, dur, vel, pan), ...] into stereo float32 @ 48 kHz."""
    buf = np.zeros((max(1, int(dur * SR)), 2), dtype=np.float32)
    for ev in events:
        t0, inst, pitch, ndur, vel, pan = (list(ev) + [0.5, 0.7, 0.0])[:6]
        if inst == "tabla":
            y = tabla_hit(str(pitch or "na"), v=float(vel))
        else:
            y = synth_note(inst, pitch, float(ndur or 0.5), vel=float(vel), strict=strict)
        add(buf, y, float(t0), gain=1.0, pan=float(pan))
    if room_mix > 0.01:
        delay = int(0.023 * SR)
        if delay < len(buf):
            buf[delay:, 0] += buf[:-delay, 1] * room_mix
            buf[delay:, 1] += buf[:-delay, 0] * room_mix
    return buf
