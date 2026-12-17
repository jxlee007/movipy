"""Procedural sound effects, speech-band ducking, and stereo mixing tools (48 kHz float32)."""
from __future__ import annotations

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

SR = 48000
_rng = np.random.default_rng(7)


def t_(d: float) -> np.ndarray:
    return np.arange(int(round(d * SR))) / SR


def env_exp(d: float, tau: float) -> np.ndarray:
    return np.exp(-t_(d) / max(1e-5, tau))


def bp(x: np.ndarray, lo: float, hi: float, o: int = 2) -> np.ndarray:
    lo_c = max(20.0, min(lo, SR * 0.48))
    hi_c = max(lo_c + 10.0, min(hi, SR * 0.49))
    return sosfilt(butter(o, [lo_c, hi_c], "band", fs=SR, output="sos"), x)


def lp(x: np.ndarray, f: float, o: int = 2) -> np.ndarray:
    return sosfilt(butter(o, min(f, SR * 0.49), "low", fs=SR, output="sos"), x)


def hp(x: np.ndarray, f: float, o: int = 2) -> np.ndarray:
    return sosfilt(butter(o, max(20.0, min(f, SR * 0.48)), "high", fs=SR, output="sos"), x)


def noise(d: float) -> np.ndarray:
    return _rng.standard_normal(int(round(d * SR)))


def norm(x: np.ndarray, p: float = 1.0) -> np.ndarray:
    m = float(np.abs(x).max()) if len(x) else 0.0
    return x * (p / m) if m > 0 else x


def brown(d: float) -> np.ndarray:
    w = np.cumsum(noise(d))
    if len(w) > 1:
        w -= np.linspace(w[0], w[-1], len(w))
    return norm(hp(w, 20))


def click(pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    d = 0.06
    tt = t_(d)
    tr = hp(noise(d), 2500) * env_exp(d, 0.0015)
    res = sum(
        a * np.sin(2 * np.pi * f * pitch * tt + _rng.random() * 6) * env_exp(d, tau)
        for f, a, tau in [(2900, 0.6, 0.012), (4600, 0.4, 0.008), (1500, 0.35, 0.018)]
    )
    body = np.sin(2 * np.pi * 190 * pitch * tt) * env_exp(d, 0.01) * 0.5
    return norm(tr * 0.8 + res + body) * v


def clack(pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    d = 0.09
    tt = t_(d)
    p = pitch * (0.85 + _rng.random() * 0.3)
    x = hp(noise(d), 1200) * env_exp(d, 0.004) + sum(
        a * np.sin(2 * np.pi * f * p * tt) * env_exp(d, tau)
        for f, a, tau in [(1200, 0.6, 0.02), (2300, 0.5, 0.012), (380, 0.5, 0.03)]
    )
    return norm(x) * v


def whoosh(d: float = 0.35, v: float = 1.0) -> np.ndarray:
    n = noise(d)
    tt = t_(d)
    out = np.zeros_like(n)
    for i in range(0, len(n), 480):
        hi = min(len(n), i + 480)
        f = 600 + 2600 * np.sin(np.pi * i / max(1, len(n)))
        seg = bp(n[max(0, i - 2000) : hi], f * 0.7, f * 1.3)[-(hi - i) :]
        out[i:hi] = seg
    return norm(out * np.sin(np.pi * tt / max(1e-4, d)) ** 2) * v


def thump(v: float = 1.0, f: float = 70.0) -> np.ndarray:
    d = 0.35
    tt = t_(d)
    return norm(np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt)) * env_exp(d, 0.07) + lp(noise(d), 300) * env_exp(d, 0.02) * 0.5) * v


def ding(v: float = 1.0) -> np.ndarray:
    d = 1.4
    tt = t_(d)
    x = sum(
        a * np.sin(2 * np.pi * f * tt) * env_exp(d, tau)
        for f, a, tau in [(1318, 1, 0.55), (2637, 0.5, 0.32), (3951, 0.3, 0.18), (1976, 0.25, 0.45)]
    )
    return norm(x) * v


def pop(v: float = 1.0) -> np.ndarray:
    d = 0.16
    tt = t_(d)
    f = 500 + 1400 * tt / d
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.05)) * v


def step(v: float = 1.0) -> np.ndarray:
    d = 0.05
    tt = t_(d)
    return norm(hp(noise(d), 1800) * env_exp(d, 0.004) + np.sin(2 * np.pi * 2200 * tt) * env_exp(d, 0.006) * 0.5) * v


def brush(d: float = 0.22, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    return norm(bp(noise(d), 900, 4200) * np.sin(np.pi * tt / max(1e-4, d)) ** 1.5) * v


def ignite(v: float = 1.0) -> np.ndarray:
    d = 1.4
    tt = t_(d)
    sub = np.sin(2 * np.pi * 45 * tt * (1 - 0.22 * tt)) * env_exp(d, 0.45)
    burst = lp(noise(d), 1200) * env_exp(d, 0.3)
    return norm(sub * 0.9 + burst) * v


def compress(x: np.ndarray, thr: float = 0.25, ratio: float = 3.5, att: float = 0.004, rel: float = 0.08) -> np.ndarray:
    env = np.zeros_like(x)
    a, r = np.exp(-1.0 / (att * SR)), np.exp(-1.0 / (rel * SR))
    e = 0.0
    ax = np.abs(x)
    for i in range(len(x)):
        c = float(ax[i])
        e = a * e + (1.0 - a) * c if c > e else r * e + (1.0 - r) * c
        env[i] = e
    g = np.where(env > thr, (thr + (env - thr) / ratio) / np.maximum(env, 1e-9), 1.0)
    return x * g


def limit(x: np.ndarray, ceil: float = 0.9, look: float = 0.005) -> np.ndarray:
    n = max(1, int(look * SR))
    pk = np.abs(x)
    m = maximum_filter1d(pk, size=2 * n + 1)
    g = np.minimum(1.0, ceil / np.maximum(m, 1e-9))
    g = uniform_filter1d(g, size=n)
    return x * g


def duck_speech_band(bed: np.ndarray, voice_mono: np.ndarray, db: float = -10.0) -> np.ndarray:
    """Duck 300 Hz - 4 kHz band by `db` when voice is active."""
    if len(voice_mono) == 0 or float(np.abs(voice_mono).max()) < 1e-5:
        return bed
    n = min(len(bed), len(voice_mono))
    env = uniform_filter1d(np.abs(voice_mono[:n]), size=int(0.08 * SR))
    active = np.clip(env / (float(env.max()) * 0.15 + 1e-9), 0.0, 1.0)
    gain = 10.0 ** (db / 20.0)
    out = bed.copy()
    for ch in range(out.shape[1]):
        mid = bp(out[:n, ch], 300.0, 4000.0, o=2)
        rest = out[:n, ch] - mid
        out[:n, ch] = rest + mid * (1.0 - active * (1.0 - gain))
    return out


def add(buf: np.ndarray, x: np.ndarray, at: float, gain: float = 1.0, pan: float = 0.0) -> None:
    s = int(at * SR)
    if s >= len(buf) or s + len(x) <= 0:
        return
    if s < 0:
        x = x[-s:]
        s = 0
    e = min(len(buf), s + len(x))
    l = np.cos((pan + 1.0) * np.pi / 4.0) * 1.414
    r = np.sin((pan + 1.0) * np.pi / 4.0) * 1.414
    seg = x[: e - s] * gain
    buf[s:e, 0] += seg * l
    buf[s:e, 1] += seg * r


def write_wav(path: str, buf: np.ndarray) -> None:
    if buf.ndim == 2:
        out = np.stack([limit(buf[:, 0], 0.92), limit(buf[:, 1], 0.92)], axis=1).astype(np.float32)
    else:
        out = limit(buf, 0.92).astype(np.float32)
    sf.write(path, out, SR)
