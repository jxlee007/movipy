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


def gong(d: float = 2.6, f0: float = 138.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    partials = [(1.0, 1.0, 1.2), (1.41, 0.65, 0.95), (1.89, 0.45, 0.7), (2.56, 0.32, 0.5), (3.42, 0.2, 0.35)]
    tone = sum(a * np.sin(2 * np.pi * f0 * mult * tt) * env_exp(d, tau) for mult, a, tau in partials)
    shimmer = bp(noise(d), 450, 2600) * env_exp(d, 0.45) * 0.35
    bloom = np.sin(2 * np.pi * (f0 * 0.5) * tt) * np.minimum(1.0, tt / 0.08) * env_exp(d, 1.35) * 0.6
    return norm(tone + shimmer + bloom) * v


def glass_shatter(v: float = 1.0) -> np.ndarray:
    d = 1.5
    tt = t_(d)
    crack = hp(noise(d), 2200) * env_exp(d, 0.06)
    shards = np.zeros_like(tt)
    for k in range(14):
        off = 0.015 + (k * 0.042)
        freq = 2400.0 + ((k * 791) % 3400)
        mask = np.where(tt >= off, np.exp(-(tt - off) / (0.08 + (k % 4) * 0.03)), 0.0)
        shards += np.sin(2 * np.pi * freq * np.maximum(0.0, tt - off)) * mask * 0.22
    return norm(crack * 0.8 + shards) * v


def bell_chime(f0: float = 587.3, d: float = 1.8, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    x = (
        np.sin(2 * np.pi * f0 * tt) * env_exp(d, 0.85)
        + 0.48 * np.sin(2 * np.pi * f0 * 2.0 * tt) * env_exp(d, 0.50)
        + 0.28 * np.sin(2 * np.pi * f0 * 3.0 * tt) * env_exp(d, 0.32)
        + 0.16 * np.sin(2 * np.pi * f0 * 4.76 * tt) * env_exp(d, 0.18)
    )
    return norm(x) * v


def snip(v: float = 1.0) -> np.ndarray:
    d = 0.08
    tt = t_(d)
    scrape = bp(noise(d), 3200, 7800) * env_exp(d, 0.012)
    bite = np.sin(2 * np.pi * 4100 * tt) * env_exp(d, 0.008) * 0.45
    return norm(scrape + bite) * v


def woodblock(pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    d = 0.11
    tt = t_(d)
    f = 780.0 * pitch
    x = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.3 * tt)) * env_exp(d, 0.022)
    x += bp(noise(d), 1400, 3400) * env_exp(d, 0.004) * 0.35
    return norm(x) * v


def pencil_scratch(d: float = 0.24, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    n = bp(noise(d), 1600 * pitch, 6400 * min(1.4, pitch))
    grain = 0.55 + 0.45 * np.sin(2 * np.pi * 24.0 * tt) * np.cos(2 * np.pi * 11.0 * tt)
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 1.2
    return norm(n * grain * env) * v


def chalk_write(d: float = 0.28, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    grit = bp(noise(d), 900 * pitch, 3600 * pitch)
    squeak = np.sin(2 * np.pi * (1850 * pitch) * tt + 4.0 * np.sin(2 * np.pi * 18.0 * tt)) * 0.22
    env = np.sin(np.pi * tt / max(1e-4, d))
    return norm((grit + squeak) * env) * v


def marker_squeak(d: float = 0.26, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    felt = bp(noise(d), 2100, 6800) * 0.55
    chirp = np.sin(2 * np.pi * (2150 * pitch + 240 * np.sin(2 * np.pi * 9.0 * tt)) * tt) * 0.45
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 1.1
    return norm((felt + chirp) * env) * v


def rain_drop(f0: float = 1480.0, v: float = 1.0) -> np.ndarray:
    d = 0.08
    tt = t_(d)
    f = f0 * (1.0 + 1.45 * (tt / d))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.018)) * v


def typewriter(pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    d = 0.075
    tt = t_(d)
    strike = hp(noise(d), 2200) * env_exp(d, 0.002)
    bar = (np.sin(2 * np.pi * 1650 * pitch * tt) + 0.55 * np.sin(2 * np.pi * 3180 * pitch * tt)) * env_exp(d, 0.011)
    return norm(strike * 0.75 + bar * 0.65) * v


def camera_shutter(v: float = 1.0) -> np.ndarray:
    d = 0.14
    tt = t_(d)
    c1 = hp(noise(d), 2400) * env_exp(d, 0.003)
    c2 = np.where(tt > 0.045, hp(noise(d), 1900) * np.exp(-np.maximum(0.0, tt - 0.045) / 0.004), 0.0)
    spring = np.sin(2 * np.pi * 2400 * tt) * env_exp(d, 0.015) * 0.35
    return norm(c1 + c2 * 0.85 + spring) * v


def press_stamp(v: float = 1.0) -> np.ndarray:
    d = 0.22
    tt = t_(d)
    thud = np.sin(2 * np.pi * 92 * tt * (1.0 - 0.35 * tt)) * env_exp(d, 0.038)
    slap = bp(noise(d), 550, 2600) * env_exp(d, 0.012) * 0.75
    roll = bp(noise(d), 900, 3200) * np.sin(np.pi * tt / d) ** 2 * 0.35
    return norm(thud * 0.9 + slap + roll) * v


def chisel_cut(d: float = 0.15, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    grain = bp(noise(d), 1800, 5600) * (0.6 + 0.4 * np.sin(2 * np.pi * 32.0 * tt))
    bite = np.sin(2 * np.pi * 1240 * tt) * env_exp(d, 0.018) * 0.35
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 0.9
    return norm(grain * env + bite) * v


def brass_stab(f0: float = 220.0, d: float = 0.42, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    chord = np.zeros_like(tt)
    for mult, amp in [(1.0, 1.0), (1.189, 0.75), (1.498, 0.85), (1.782, 0.55)]:
        f = f0 * mult
        s = sum((1.0 / h) * np.sin(2 * np.pi * f * h * tt) for h in range(1, 6))
        chord += amp * s
    env = np.minimum(1.0, tt / 0.018) * env_exp(d, 0.16)
    return norm(bp(chord, 160, 3400) * env) * v


def spring_boing(f0: float = 165.0, d: float = 0.42, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    wob = np.sin(2 * np.pi * 16.0 * tt) * np.exp(-tt * 3.8)
    freq = f0 * (1.0 + 0.55 * (tt / max(1e-4, d)) + 0.28 * wob)
    wave = np.sin(2 * np.pi * np.cumsum(freq) / SR)
    return norm((wave + 0.35 * np.sin(4 * np.pi * np.cumsum(freq) / SR)) * env_exp(d, 0.16)) * v


def laser_zap(f_hi: float = 1850.0, f_lo: float = 210.0, d: float = 0.24, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    freq = f_hi * np.exp(-tt / (d * 0.38)) + f_lo
    ph = 2 * np.pi * np.cumsum(freq) / SR
    sig = np.sin(ph) + 0.4 * np.tanh(2.2 * np.sin(2 * ph))
    return norm(sig * np.minimum(1.0, tt / 0.005) * env_exp(d, 0.08)) * v


def coin_pickup(f0: float = 987.77, v: float = 1.0) -> np.ndarray:
    d = 0.28
    tt = t_(d)
    f = np.where(tt < 0.075, f0, f0 * 1.3348)
    ph = 2 * np.pi * np.cumsum(f) / SR
    wave = np.sign(np.sin(ph)) * 0.55 + np.sin(ph) * 0.45
    return norm(lp(wave, 5200) * env_exp(d, 0.095)) * v


def buzzer(d: float = 0.38, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    f1, f2 = 112.0, 121.0
    raw = sum((1.0 / h) * (np.sin(2 * np.pi * f1 * h * tt) + np.sin(2 * np.pi * f2 * h * tt)) for h in range(1, 8))
    env = np.minimum(1.0, tt / 0.01) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.03))
    return norm(bp(raw, 120, 2600) * env) * v


def sword_slash(d: float = 0.24, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    sw = bp(noise(d), 1400, 6200) * np.sin(np.pi * tt / max(1e-4, d)) ** 1.4
    ring = (np.sin(2 * np.pi * 2420 * tt) + 0.5 * np.sin(2 * np.pi * 3840 * tt)) * env_exp(d, 0.07) * 0.55
    return norm(sw + ring) * v


def crowd_cheer(d: float = 0.85, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    bed = bp(noise(d), 420, 3400)
    claps = np.zeros_like(tt)
    for k in range(14):
        off = 0.03 + k * 0.052
        m = np.where(tt >= off, np.exp(-(tt - off) / 0.016), 0.0)
        claps += bp(noise(d), 1100, 4800) * m * 0.45
    env = np.minimum(1.0, tt / 0.08) * env_exp(d, 0.35)
    return norm((bed * 0.75 + claps) * env) * v


def plotter_servo(d: float = 0.42, f0: float = 290.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    fm = f0 + 130.0 * np.sin(2 * np.pi * 6.5 * tt)
    ph = 2 * np.pi * np.cumsum(fm) / SR
    hum = 0.6 * np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
    grit = bp(noise(d), 900, 3200) * 0.25
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 0.7
    return norm((hum + grit) * env) * v


def key_clack(v: float = 1.0) -> np.ndarray:
    d = 0.065
    tt = t_(d)
    snap = hp(noise(d), 2600) * env_exp(d, 0.002)
    thock = np.sin(2 * np.pi * 340 * tt) * env_exp(d, 0.012) * 0.75
    return norm(snap * 0.65 + thock) * v


def hud_lock(f0: float = 880.0, v: float = 1.0) -> np.ndarray:
    d = 0.16
    tt = t_(d)
    f = np.where(tt < 0.06, f0, f0 * 1.5)
    wave = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return norm(wave * env_exp(d, 0.045)) * v


def bell_tick(v: float = 1.0) -> np.ndarray:
    d = 0.055
    tt = t_(d)
    t1 = np.sin(2 * np.pi * 2450 * tt) * env_exp(d, 0.006)
    t2 = np.where(tt > 0.018, np.sin(2 * np.pi * 3100 * np.maximum(0.0, tt - 0.018)) * np.exp(-np.maximum(0.0, tt - 0.018) / 0.005), 0.0)
    return norm(t1 + 0.75 * t2 + hp(noise(d), 3200) * env_exp(d, 0.002) * 0.5) * v


def crt_degauss(v: float = 1.0) -> np.ndarray:
    d = 0.42
    tt = t_(d)
    thump = np.sin(2 * np.pi * 60 * tt) * 0.7 + np.sin(2 * np.pi * 120 * tt) * 0.4 + np.sin(2 * np.pi * 180 * tt) * 0.25
    coil = bp(noise(d), 140, 1400) * 0.25
    return norm((thump + coil) * env_exp(d, 0.11)) * v


def modem_chirp(f0: float = 2100.0, d: float = 0.24, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    f = np.where(((tt * 14).astype(int) % 2) == 0, f0, 1200.0)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1.0, tt / 0.008) * env_exp(d, 0.09)) * v


def projector_purr(d: float = 2.5, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    claw = (0.5 + 0.5 * np.sin(2 * np.pi * 16.0 * tt)) ** 3
    mech = bp(noise(d), 220, 1800) * (0.35 + 0.65 * claw)
    motor = np.sin(2 * np.pi * 96 * tt) * 0.18
    fade = np.minimum(1.0, tt / 0.12) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.15))
    return norm((mech + motor) * fade) * v


def tape_tear(d: float = 0.26, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    buzz = bp(noise(d), 650, 4800) * (0.5 + 0.5 * np.sin(2 * np.pi * 59.94 * tt))
    drop = np.sin(2 * np.pi * 180 * (1.0 - 0.5 * tt / max(1e-4, d)) * tt) * 0.45
    return norm((buzz + drop) * np.sin(np.pi * tt / max(1e-4, d)) ** 0.7) * v


def needle_scrape(d: float = 0.18, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    sc = bp(noise(d), 2800 * pitch, 7800 * min(1.5, pitch))
    sq = np.sin(2 * np.pi * (3600 * pitch + 280 * np.sin(2 * np.pi * 14 * tt)) * tt) * 0.22
    return norm((sc + sq) * np.sin(np.pi * tt / max(1e-4, d)) ** 0.9) * v


def relay_click(v: float = 1.0) -> np.ndarray:
    d = 0.055
    tt = t_(d)
    c1 = hp(noise(d), 2200) * env_exp(d, 0.0025)
    c2 = np.where(tt > 0.014, hp(noise(d), 1900) * np.exp(-np.maximum(0.0, tt - 0.014) / 0.0022), 0.0) * 0.75
    return norm(c1 + c2 + np.sin(2 * np.pi * 480 * tt) * env_exp(d, 0.007) * 0.45) * v


def tube_strike(f0: float = 120.0, d: float = 0.28, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    hum = (np.sin(2 * np.pi * f0 * tt) + 0.55 * np.sin(2 * np.pi * f0 * 2 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 3 * tt)) * 0.38
    arc = bp(noise(d), 2200, 6500) * env_exp(d, 0.035) * (0.4 + 0.6 * (np.sin(2 * np.pi * 42 * tt) > 0))
    return norm(hum * np.minimum(1.0, tt / 0.02) * env_exp(d, 0.14) + arc) * v


def scope_zap(d: float = 0.32, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    f = 2200.0 * np.exp(-tt / (d * 0.35)) + 95.0
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return norm(sig * env_exp(d, 0.11)) * v


def paper_crease(d: float = 0.16, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    cr = bp(noise(d), 1400 * pitch, 6200) * (0.4 + 0.6 * np.sin(2 * np.pi * 22 * tt) ** 2)
    snap = np.sin(2 * np.pi * (420 * pitch) * tt) * env_exp(d, 0.015) * 0.4
    return norm((cr * np.sin(np.pi * tt / max(1e-4, d)) + snap)) * v


def page_swish(d: float = 0.42, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    sw = bp(noise(d), 750, 3800) * (np.sin(np.pi * tt / max(1e-4, d)) ** 1.6)
    settle = bp(noise(d), 1800, 4800) * np.exp(-np.maximum(0.0, tt - d * 0.72) / 0.025) * 0.4
    return norm(sw + settle) * v


def glass_shimmer(d: float = 0.55, f0: float = 1650.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    partials = sum(np.sin(2 * np.pi * f0 * mult * tt) * (0.6 ** i) for i, mult in enumerate((1.0, 2.76, 4.12)))
    air = bp(noise(d), 2400, 7600) * 0.35
    return norm((partials + air) * np.sin(np.pi * tt / max(1e-4, d)) ** 1.2) * v


def magnetic_click(v: float = 1.0) -> np.ndarray:
    d = 0.075
    tt = t_(d)
    tr = hp(noise(d), 2800) * env_exp(d, 0.0018)
    ring = (np.sin(2 * np.pi * 3400 * tt) + 0.6 * np.sin(2 * np.pi * 4900 * tt)) * env_exp(d, 0.010)
    thump_low = np.sin(2 * np.pi * 160 * tt) * env_exp(d, 0.008) * 0.65
    return norm(tr * 0.7 + ring * 0.55 + thump_low) * v


def glass_chord(f0: float = 523.25, d: float = 1.6, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    sig = np.zeros_like(tt)
    for mult, amp, tau in ((1.0, 1.0, 0.9), (1.5, 0.7, 0.8), (2.76, 0.45, 0.45), (5.4, 0.25, 0.25)):
        sig += amp * np.sin(2 * np.pi * f0 * mult * tt) * env_exp(d, tau)
    return norm(sig * np.minimum(1.0, tt / 0.012)) * v


def telegraph_dit(f0: float = 1320.0, d: float = 0.055, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    tone = np.sin(2 * np.pi * f0 * tt) * np.minimum(1.0, tt / 0.003) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.006))
    click = hp(noise(d), 2400) * env_exp(d, 0.002) * 0.45
    return norm(tone + click) * v


def countdown_pip(f0: float = 1650.0, v: float = 1.0) -> np.ndarray:
    d = 0.075
    tt = t_(d)
    p = np.sin(2 * np.pi * f0 * tt) * env_exp(d, 0.014)
    clk = hp(noise(d), 2800) * env_exp(d, 0.0018) * 0.5
    return norm(p + clk) * v


def tape_rewind(d: float = 0.55, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    f = 420.0 + 780.0 * np.sin(np.pi * tt / max(1e-4, d))
    whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.55
    flutter = bp(noise(d), 900, 4200) * (0.4 + 0.6 * np.sin(2 * np.pi * 28.0 * tt) ** 2)
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 0.7
    return norm((whine + flutter * 0.7) * env) * v


def telestrator_squeak(d: float = 0.28, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    felt = bp(noise(d), 1900 * pitch, 5400 * min(1.4, pitch)) * 0.75
    squeak = np.sin(2 * np.pi * (2450 * pitch + 180 * np.sin(2 * np.pi * 14 * tt)) * tt) * 0.25
    return norm((felt + squeak) * np.sin(np.pi * tt / max(1e-4, d)) ** 1.1) * v


def radar_ping(f0: float = 1120.0, d: float = 0.75, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    main = np.sin(2 * np.pi * f0 * tt) * env_exp(d, 0.16)
    e1 = np.where(tt > 0.18, np.sin(2 * np.pi * f0 * np.maximum(0.0, tt - 0.18)) * np.exp(-np.maximum(0.0, tt - 0.18) / 0.15) * 0.42, 0.0)
    e2 = np.where(tt > 0.36, np.sin(2 * np.pi * f0 * np.maximum(0.0, tt - 0.36)) * np.exp(-np.maximum(0.0, tt - 0.36) / 0.12) * 0.20, 0.0)
    return norm(main + e1 + e2) * v


def geiger_tick(pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    d = 0.025
    tt = t_(d)
    pulse = hp(noise(d), 2600) * env_exp(d, 0.0012)
    ping = np.sin(2 * np.pi * 3200 * pitch * tt) * env_exp(d, 0.0025) * 0.4
    return norm(pulse + ping) * v


def xray_hum(d: float = 1.8, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    hum = 0.6 * np.sin(2 * np.pi * 120.0 * tt) + 0.3 * np.sin(2 * np.pi * 240.0 * tt)
    hiss = bp(noise(d), 1400, 4200) * 0.22
    fade = np.minimum(1.0, tt / 0.08) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.10))
    return norm((hum + hiss) * fade) * v


def turret_click(v: float = 1.0) -> np.ndarray:
    d = 0.095
    tt = t_(d)
    c1 = hp(noise(d), 1800) * env_exp(d, 0.003)
    detent = np.sin(2 * np.pi * 540 * tt) * env_exp(d, 0.018) * 0.75
    return norm(c1 * 0.7 + detent) * v


def magnet_clack(v: float = 1.0) -> np.ndarray:
    d = 0.08
    tt = t_(d)
    hit = np.sin(2 * np.pi * 220 * tt) * env_exp(d, 0.015)
    ring = (np.sin(2 * np.pi * 2850 * tt) + 0.5 * np.sin(2 * np.pi * 4320 * tt)) * env_exp(d, 0.010) * 0.55
    return norm(hit + ring) * v


def sonar_sweep(d: float = 0.55, f0: float = 680.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    air = bp(noise(d), 600, 2800) * (np.sin(np.pi * tt / max(1e-4, d)) ** 1.4) * 0.55
    ping = np.sin(2 * np.pi * f0 * tt) * env_exp(d, 0.18) * 0.65
    return norm(air + ping) * v


def loupe_glass(v: float = 1.0) -> np.ndarray:
    d = 0.12
    tt = t_(d)
    clack_l = hp(noise(d), 2200) * env_exp(d, 0.002) * 0.7
    ring = (np.sin(2 * np.pi * 3650 * tt) + 0.45 * np.sin(2 * np.pi * 5800 * tt)) * env_exp(d, 0.025)
    return norm(clack_l + ring) * v


def data_plonk(f0: float = 392.0, idx: float = 0.4, d: float = 0.24, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    mod = idx * np.sin(2 * np.pi * f0 * 2.0 * tt) * env_exp(d, 0.04)
    car = np.sin(2 * np.pi * f0 * tt + mod) * env_exp(d, 0.075)
    return norm(car) * v


def knife_scrape(d: float = 0.36, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    grain = bp(noise(d), 1400 * pitch, 4800 * min(1.5, pitch))
    blade = bp(noise(d), 620, 1380) * 0.55
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 0.85
    return norm((grain * 0.72 + blade) * env) * v


def rain_bed(d: float = 4.0, bright: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    bed = bp(noise(d), 320, 6200 * bright) * 0.55 + lp(noise(d), 950) * 0.35
    drops = np.zeros_like(tt)
    step_s = max(1, int(0.065 * SR))
    for k in range(0, len(tt) - 600, step_s):
        if (k * 17) % 5 < 2:
            f = 900.0 + ((k * 31) % 1400)
            seg_t = np.arange(520) / SR
            drops[k : k + 520] += np.sin(2 * np.pi * f * seg_t) * np.exp(-seg_t / 0.008) * 0.38
    fade = np.minimum(1.0, tt / 0.25) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.25))
    return norm((bed + drops) * fade) * v


def wet_footstep(pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    d = 0.14
    tt = t_(d)
    heel = np.sin(2 * np.pi * 115.0 * pitch * tt) * env_exp(d, 0.022) * 0.7
    slap = bp(noise(d), 750, 3200) * env_exp(d, 0.028) * 0.85
    return norm(heel + slap) * v


def puddle_splash(d: float = 0.42, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    plunge = np.sin(2 * np.pi * 135 * tt * (1.0 - 0.4 * tt)) * env_exp(d, 0.045) * 0.65
    spray = bp(noise(d), 900, 6800) * env_exp(d, 0.11)
    return norm(plunge + spray) * v


def umbrella_fwump(v: float = 1.0) -> np.ndarray:
    d = 0.28
    tt = t_(d)
    click_rib = hp(noise(d), 2400) * env_exp(d, 0.005) * 0.6
    canopy = np.where(tt > 0.04, np.sin(2 * np.pi * 92 * np.maximum(0.0, tt - 0.04)) * np.exp(-np.maximum(0.0, tt - 0.04) / 0.065) * 0.9, 0.0)
    nylon = bp(noise(d), 650, 3400) * np.sin(np.pi * tt / d) ** 1.1 * 0.75
    return norm(click_rib + canopy + nylon) * v


def timpani_roll(f0: float = 73.42, d: float = 1.2, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    trem = 0.45 + 0.55 * (np.sin(2 * np.pi * 14.0 * tt) ** 2)
    head = (np.sin(2 * np.pi * f0 * tt) + 0.45 * np.sin(2 * np.pi * f0 * 1.5 * tt)) * trem
    sw = (tt / max(1e-4, d)) ** 1.4
    strike = np.where(tt > d - 0.28, np.sin(2 * np.pi * f0 * np.maximum(0.0, tt - (d - 0.28))) * np.exp(-np.maximum(0.0, tt - (d - 0.28)) / 0.18), 0.0)
    return norm(head * sw + strike * 1.3) * v


def cymbal_swell(d: float = 1.9, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    sh = bp(noise(d), 2400, 10500) + bp(noise(d), 950, 2400) * 0.4
    env = np.minimum(1.0, (tt / max(1e-4, d * 0.28)) ** 1.8) * env_exp(d, 0.55)
    return norm(sh * env) * v


def birdsong(f0: float = 2450.0, d: float = 0.95, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    out = np.zeros_like(tt)
    for idx, (t0, dur_c, pitch_m) in enumerate(((0.04, 0.14, 1.0), (0.24, 0.18, 1.18), (0.52, 0.22, 0.94))):
        m = (tt >= t0) & (tt <= t0 + dur_c)
        loc = np.maximum(0.0, tt - t0)
        fm = f0 * pitch_m * (1.0 + 0.22 * np.sin(2 * np.pi * (16.0 + idx * 3) * loc))
        chirp = np.sin(2 * np.pi * np.cumsum(fm * m) / SR) * np.sin(np.pi * np.minimum(1.0, loc / dur_c))
        out += chirp * m
    return norm(out) * v


def brush_rustle(d: float = 0.65, pitch: float = 1.0, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    trem = 0.55 + 0.45 * np.sin(2 * np.pi * 9.0 * tt)
    sw = bp(noise(d), 950 * pitch, 4400 * min(1.4, pitch)) * trem
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 1.15
    return norm(sw * env) * v


def desert_wind(d: float = 4.5, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    gust = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.32 * tt))
    bed = bp(noise(d), 190, 920) * gust + lp(noise(d), 320) * 0.35
    fade = np.minimum(1.0, tt / 0.45) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.55))
    return norm(bed * fade) * v


def budgie_chirp(f0: float = 2580.0, v: float = 1.0) -> np.ndarray:
    d = 0.22
    tt = t_(d)
    out = np.zeros_like(tt)
    for t0, dur_c, pm in ((0.01, 0.08, 1.0), (0.11, 0.09, 1.24)):
        m = (tt >= t0) & (tt <= t0 + dur_c)
        loc = np.maximum(0.0, tt - t0)
        fm = f0 * pm * (1.0 + 0.16 * np.sin(2 * np.pi * 24.0 * loc))
        out += np.sin(2 * np.pi * np.cumsum(fm * m) / SR) * np.sin(np.pi * np.minimum(1.0, loc / dur_c)) * m
    return norm(out) * v


def fire_crackle(d: float = 4.5, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    roar = bp(noise(d), 85, 360) * 0.72 + bp(noise(d), 420, 1400) * 0.32
    pops = np.zeros_like(tt)
    step_s = max(1, int(0.042 * SR))
    for k in range(0, len(tt) - 480, step_s):
        if (k * 13) % 7 < 3:
            seg_t = np.arange(420) / SR
            f = 1600.0 + ((k * 97) % 3400)
            pops[k : k + 420] += (bp(noise(420 / SR), 1400, 6200) * 0.7 + np.sin(2 * np.pi * f * seg_t) * 0.3) * np.exp(-seg_t / 0.005)
    fade = np.minimum(1.0, tt / 0.35) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.45))
    return norm((roar + pops * 0.85) * fade) * v


def whipbird_call(v: float = 1.0) -> np.ndarray:
    d = 1.15
    tt = t_(d)
    # Long rising whistle 920->2250 Hz (0..0.82s), then explosive whip crack!
    w_mask = tt < 0.84
    f_sweep = 920.0 + 1350.0 * ((np.minimum(tt, 0.84) / 0.84) ** 1.7)
    whistle = np.sin(2 * np.pi * np.cumsum(f_sweep) / SR) * np.minimum(1.0, tt / 0.12) * w_mask
    crack = np.where((tt >= 0.82) & (tt <= 0.96), (bp(noise(d), 1200, 7400) + 0.5 * np.sin(2 * np.pi * 1950 * np.maximum(0.0, tt - 0.82))) * np.exp(-np.maximum(0.0, tt - 0.82) / 0.022) * 1.4, 0.0)
    tail = np.where(tt >= 0.94, np.sin(2 * np.pi * 1420 * np.maximum(0.0, tt - 0.94)) * np.exp(-np.maximum(0.0, tt - 0.94) / 0.07) * 0.45, 0.0)
    return norm(whistle * 0.75 + crack + tail) * v


def mist_swell(d: float = 3.3, v: float = 1.0) -> np.ndarray:
    tt = t_(d)
    wash = bp(noise(d), 240, 2200) * 0.75 + lp(noise(d), 420) * 0.35
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 1.35
    return norm(wash * env) * v


def crash(d: float = 1.6, v: float = 1.0) -> np.ndarray:
    """Metallic cymbal / impact crash burst with inharmonic shimmer."""
    tt = t_(d)
    burst = hp(noise(d), 2200) * np.exp(-tt / max(0.05, d * 0.34))
    body = bp(noise(d), 480, 1900) * np.exp(-tt / max(0.04, d * 0.16))
    rings = sum(
        np.sin(2 * np.pi * f * tt) * np.exp(-tt / (0.18 + 0.08 * i))
        for i, f in enumerate((318.0, 491.0, 742.0, 1185.0))
    ) * 0.18
    att = np.minimum(1.0, tt / 0.004)
    return norm((burst * 0.85 + body * 0.65 + rings) * att) * v


def creak(d: float = 0.65, v: float = 1.0) -> np.ndarray:
    """Stick-slip wooden or metal creak using resonant modulated impulses."""
    tt = t_(d)
    rate = 26.0 + 18.0 * np.sin(np.pi * tt / max(1e-4, d))
    phase = 2 * np.pi * np.cumsum(rate) / SR
    pulses = np.maximum(0.0, np.sin(phase)) ** 6
    src = bp(noise(d), 420, 1850) * (0.35 + 1.4 * pulses)
    tone = np.sin(2 * np.pi * (280.0 + 90.0 * np.sin(2 * np.pi * 2.1 * tt)) * tt) * pulses * 0.35
    env = np.sin(np.pi * tt / max(1e-4, d)) ** 0.8
    return norm((src + tone) * env) * v


def quindar(d: float = 0.25, f: float = 2525.0, v: float = 1.0) -> np.ndarray:
    """Mission-control Quindar intro/outro tone (2525 Hz sine beep)."""
    tt = t_(d)
    win = np.minimum(1.0, tt / 0.008) * np.minimum(1.0, np.maximum(0.0, (d - tt) / 0.008))
    return norm(np.sin(2 * np.pi * f * tt) * win) * v


def rumble(d: float = 2.0, v: float = 1.0) -> np.ndarray:
    """Deep sub-bass rumble bed with slow breathing modulation."""
    tt = t_(d)
    low = lp(noise(d), 140) * 0.9 + np.sin(2 * np.pi * 46.0 * tt) * 0.28
    swell = 0.65 + 0.35 * np.sin(2 * np.pi * 0.65 * tt)
    fade = np.minimum(1.0, tt / min(0.12, d * 0.25)) * np.minimum(1.0, np.maximum(0.0, (d - tt) / min(0.15, d * 0.3)))
    return norm(low * swell * fade) * v


def roar(d: float = 2.0, v: float = 1.0) -> np.ndarray:
    """Wide engine / rocket / crowd roar built from layered filtered noise."""
    tt = t_(d)
    lo_n = lp(noise(d), 260) * 0.85
    mid_n = bp(noise(d), 260, 1450) * 0.72
    hi_n = bp(noise(d), 1450, 4200) * 0.25
    env = np.minimum(1.0, tt / min(0.15, d * 0.3)) * np.minimum(1.0, np.maximum(0.0, (d - tt) / min(0.2, d * 0.35)))
    return norm((lo_n + mid_n + hi_n) * env) * v


def heartbeat(bpm: float = 72.0, v: float = 1.0) -> np.ndarray:
    """Double-thump lub-dub heartbeat pulse."""
    period = 60.0 / max(30.0, float(bpm))
    d = max(0.55, min(1.2, period * 0.85))
    tt = t_(d)
    out = np.zeros_like(tt)
    for t0, f0, f1, amp, tau in ((0.02, 78.0, 42.0, 1.0, 0.055), (0.24, 96.0, 52.0, 0.72, 0.045)):
        m = tt >= t0
        loc = np.maximum(0.0, tt - t0)
        freq = f1 + (f0 - f1) * np.exp(-loc / 0.03)
        thump = np.sin(2 * np.pi * np.cumsum(freq * m) / SR) * np.exp(-loc / tau) * m
        out += thump * amp
    return norm(lp(out, 240)) * v


def radio(x: np.ndarray, lo: float = 320.0, hi: float = 3200.0, drive: float = 2.2) -> np.ndarray:
    """Band-limited VHF radio filter with gentle saturation and light static floor."""
    arr = np.asarray(x, dtype=np.float32)
    if arr.size == 0:
        return arr
    filt = bp(arr, lo, hi, o=3)
    sat = np.tanh(filt * float(drive))
    hiss = bp(noise(len(arr) / SR), lo * 1.4, min(hi, SR * 0.45))[: len(arr)] * 0.018
    return np.nan_to_num(norm(sat + hiss), nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)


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
