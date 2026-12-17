"""Deterministic math, easing curves, keyframe tracks, and seeded noise helpers."""
from __future__ import annotations

import math
from typing import Callable, Iterable, Sequence

PI = math.pi
TAU = math.pi * 2.0


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else (b if x > b else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def seg(t: float, a: float, b: float) -> float:
    if b == a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def ss(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def eio(t: float) -> float:
    t = clamp(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) * 0.5


def eo(t: float) -> float:
    return 1.0 - (1.0 - clamp(t)) ** 3


def ei(t: float) -> float:
    return clamp(t) ** 3


def back(t: float, s: float = 1.8) -> float:
    u = clamp(t) - 1.0
    return 1.0 + u * u * ((s + 1.0) * u + s)


def spring(t: float, k: float = 7.0, z: float = 0.35) -> float:
    if t <= 0.0:
        return 0.0
    w = k * math.sqrt(max(1e-6, 1.0 - z * z)) * 1.6
    return 1.0 - math.exp(-z * k * t) * math.cos(w * t)


def mulberry(seed: int) -> Callable[[], float]:
    """Deterministic Mulberry32 PRNG returning floats in [0, 1)."""
    state = seed & 0xFFFFFFFF

    def _next() -> float:
        nonlocal state
        state = (state + 0x6D2B79F5) & 0xFFFFFFFF
        z = (state ^ (state >> 15)) & 0xFFFFFFFF
        z = (z * (1 | state)) & 0xFFFFFFFF
        z = (z ^ ((z + ((z ^ (z >> 7)) * 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((z ^ (z >> 14)) & 0xFFFFFFFF) / 4294967296.0

    return _next


def hash1(n: float) -> float:
    v = math.sin(n * 127.1 + 311.7) * 43758.5453
    return v - math.floor(v)


def vnoise(x: float) -> float:
    i = math.floor(x)
    f = x - i
    u = f * f * (3.0 - 2.0 * f)
    return lerp(hash1(i), hash1(i + 1), u)


def monotone(keys: Sequence[tuple[float, float]]) -> Callable[[float], float]:
    """Fritsch-Carlson monotone cubic interpolation."""
    n = len(keys)
    xs = [float(k[0]) for k in keys]
    ys = [float(k[1]) for k in keys]
    if n == 1:
        return lambda _t: ys[0]
    d = [(ys[i + 1] - ys[i]) / max(1e-9, xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) * 0.5
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a = m[i] / d[i]
        b = m[i + 1] / d[i]
        s = a * a + b * b
        if s > 9.0:
            k = 3.0 / math.sqrt(s)
            m[i] = k * a * d[i]
            m[i + 1] = k * b * d[i]

    def _eval(t: float) -> float:
        if t <= xs[0]:
            return ys[0]
        if t >= xs[-1]:
            return ys[-1]
        lo, hi = 0, n - 2
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if xs[mid] <= t:
                lo = mid
            else:
                hi = mid - 1
        h = max(1e-9, xs[lo + 1] - xs[lo])
        u = (t - xs[lo]) / h
        u2 = u * u
        u3 = u2 * u
        return (
            (2.0 * u3 - 3.0 * u2 + 1.0) * ys[lo]
            + (u3 - 2.0 * u2 + u) * h * m[lo]
            + (-2.0 * u3 + 3.0 * u2) * ys[lo + 1]
            + (u3 - u2) * h * m[lo + 1]
        )

    return _eval


def track(keys: Sequence[tuple[float, Iterable[float]]]) -> Callable[[float], list[float]]:
    rows = [(float(t), list(vals)) for t, vals in keys]
    dim = len(rows[0][1])
    fs = [monotone([(t, vals[j]) for t, vals in rows]) for j in range(dim)]
    return lambda t: [f(t) for f in fs]


def env(t: float, a: float, b: float, fi: float = 0.3, fo: float = 0.3) -> float:
    return min(seg(t, a, a + fi), 1.0 - seg(t, b - fo, b))
