"""Numba SIMD CPU shaders & post-processing filters operating in-place on the single RGBA buffer."""
from __future__ import annotations

import math
import numpy as np
from numba import njit, prange


@njit(parallel=True, fastmath=True, cache=True)
def _grain_kernel(buf: np.ndarray, strength: float, seed: int) -> None:
    h, w, _ = buf.shape
    amp = strength * 6.5
    for y in prange(h):
        row_seed = (y * 73856093) ^ (seed * 19349663)
        for x in range(w):
            n = ((row_seed ^ (x * 83492791)) & 0x7FFFFFFF)
            n = ((n * 1103515245 + 12345) >> 16) & 0xFF
            delta = (n - 127.5) * (amp / 127.5)
            for c in range(3):
                v = buf[y, x, c] + delta
                if v < 0.0:
                    v = 0.0
                elif v > 255.0:
                    v = 255.0
                buf[y, x, c] = int(v)


def grain(buf: np.ndarray, strength: float = 2.0, frame_idx: int = 0) -> None:
    if strength > 0.01:
        _grain_kernel(buf, float(strength), int(frame_idx + 17))


@njit(parallel=True, fastmath=True, cache=True)
def _vignette_kernel(buf: np.ndarray, strength: float) -> None:
    h, w, _ = buf.shape
    cx = w * 0.5
    cy = h * 0.5
    inv_r2 = 1.0 / (cx * cx + cy * cy + 1e-6)
    for y in prange(h):
        dy = y - cy
        dy2 = dy * dy
        for x in range(w):
            dx = x - cx
            r2 = (dx * dx + dy2) * inv_r2
            f = 1.0 - strength * r2
            if f < 0.15:
                f = 0.15
            buf[y, x, 0] = int(buf[y, x, 0] * f)
            buf[y, x, 1] = int(buf[y, x, 1] * f)
            buf[y, x, 2] = int(buf[y, x, 2] * f)


def vignette(buf: np.ndarray, strength: float = 0.35) -> None:
    if strength > 0.01:
        _vignette_kernel(buf, float(strength))


@njit(parallel=True, fastmath=True, cache=True)
def _crt_kernel(buf: np.ndarray, phase: float, scan_depth: float) -> None:
    h, w, _ = buf.shape
    for y in prange(h):
        scan = 1.0 - scan_depth * (0.5 + 0.5 * math.sin(y * math.pi + phase))
        for x in range(w):
            xm = max(0, x - 2)
            xp = min(w - 1, x + 2)
            r = buf[y, xp, 0] * scan * 1.06
            g = buf[y, x, 1] * scan * 1.02
            b = buf[y, xm, 2] * scan * 1.05
            buf[y, x, 0] = 255 if r > 255 else int(r)
            buf[y, x, 1] = 255 if g > 255 else int(g)
            buf[y, x, 2] = 255 if b > 255 else int(b)


def crt_scanlines(buf: np.ndarray, t: float = 0.0, depth: float = 0.28) -> None:
    _crt_kernel(buf, float(t * 6.0), float(depth))


@njit(parallel=True, fastmath=True, cache=True)
def _halftone_kernel(buf: np.ndarray, step: int, blend: float) -> None:
    h, w, _ = buf.shape
    half = step * 0.5
    inv_half2 = 1.0 / (half * half + 1e-6)
    for y in prange(h):
        cy = (y // step) * step + half
        dy2 = (y - cy) * (y - cy)
        for x in range(w):
            cx = (x // step) * step + half
            d2 = ((x - cx) * (x - cx) + dy2) * inv_half2
            r = buf[y, x, 0]
            g = buf[y, x, 1]
            b = buf[y, x, 2]
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            dot = 1.0 if d2 < lum * 1.35 else 0.72
            f = (1.0 - blend) + blend * dot
            buf[y, x, 0] = int(r * f)
            buf[y, x, 1] = int(g * f)
            buf[y, x, 2] = int(b * f)


def halftone(buf: np.ndarray, step: int = 8, blend: float = 0.65) -> None:
    _halftone_kernel(buf, max(3, int(step)), float(blend))


@njit(parallel=True, fastmath=True, cache=True)
def _dither_1bit_kernel(buf: np.ndarray, scale: int, fg_r: int, fg_g: int, fg_b: int, bg_r: int, bg_g: int, bg_b: int) -> None:
    h, w, _ = buf.shape
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0
    for y in prange(h):
        by = (y // scale) & 3
        for x in range(w):
            bx = (x // scale) & 3
            lum = (0.299 * buf[y, x, 0] + 0.587 * buf[y, x, 1] + 0.114 * buf[y, x, 2]) / 255.0
            if lum > bayer[by, bx]:
                buf[y, x, 0] = fg_r
                buf[y, x, 1] = fg_g
                buf[y, x, 2] = fg_b
            else:
                buf[y, x, 0] = bg_r
                buf[y, x, 1] = bg_g
                buf[y, x, 2] = bg_b


def dither_1bit(
    buf: np.ndarray,
    scale: int = 2,
    fg: tuple[int, int, int] = (232, 236, 224),
    bg: tuple[int, int, int] = (18, 22, 20),
) -> None:
    _dither_1bit_kernel(buf, max(1, int(scale)), fg[0], fg[1], fg[2], bg[0], bg[1], bg[2])


@njit(parallel=True, fastmath=True, cache=True)
def _paper_tooth_kernel(buf: np.ndarray, intensity: float) -> None:
    h, w, _ = buf.shape
    for y in prange(h):
        for x in range(w):
            n = ((x * 374761393 + y * 668265263) ^ ((x >> 2) * 1274126177)) & 0xFFFF
            tooth = ((n / 65535.0) - 0.5) * intensity * 26.0
            for c in range(3):
                v = buf[y, x, c] + tooth
                buf[y, x, c] = 0 if v < 0 else (255 if v > 255 else int(v))


def paper_tooth(buf: np.ndarray, intensity: float = 0.65) -> None:
    if intensity > 0.01:
        _paper_tooth_kernel(buf, float(intensity))


@njit(parallel=True, fastmath=True, cache=True)
def _thermal_lut_kernel(buf: np.ndarray) -> None:
    h, w, _ = buf.shape
    for y in prange(h):
        for x in range(w):
            v = (0.299 * buf[y, x, 0] + 0.587 * buf[y, x, 1] + 0.114 * buf[y, x, 2]) / 255.0
            if v < 0.25:
                u = v * 4.0
                r, g, b = int(18 + 70 * u), int(10 + 18 * u), int(64 + 110 * u)
            elif v < 0.55:
                u = (v - 0.25) / 0.30
                r, g, b = int(88 + 145 * u), int(28 + 38 * u), int(174 - 90 * u)
            elif v < 0.85:
                u = (v - 0.55) / 0.30
                r, g, b = int(233 + 22 * u), int(66 + 150 * u), int(84 - 60 * u)
            else:
                u = (v - 0.85) / 0.15
                r, g, b = 255, int(216 + 39 * u), int(24 + 225 * u)
            buf[y, x, 0] = r
            buf[y, x, 1] = g
            buf[y, x, 2] = b


def thermal_lut(buf: np.ndarray) -> None:
    _thermal_lut_kernel(buf)


@njit(parallel=True, fastmath=True, cache=True)
def _xray_lut_kernel(buf: np.ndarray) -> None:
    h, w, _ = buf.shape
    for y in prange(h):
        for x in range(w):
            r0, g0, b0 = buf[y, x, 0], buf[y, x, 1], buf[y, x, 2]
            lum = (0.299 * r0 + 0.587 * g0 + 0.114 * b0) / 255.0
            warmth = (r0 - b0) / 255.0
            if warmth > 0.12:
                # organic / low-Z amber-orange
                buf[y, x, 0] = min(255, int(90 + 165 * lum))
                buf[y, x, 1] = min(255, int(45 + 115 * lum))
                buf[y, x, 2] = min(255, int(12 + 38 * lum))
            else:
                # metallic / high-Z cyan-cobalt
                buf[y, x, 0] = min(255, int(14 + 55 * lum))
                buf[y, x, 1] = min(255, int(45 + 175 * lum))
                buf[y, x, 2] = min(255, int(95 + 160 * lum))


def xray_lut(buf: np.ndarray) -> None:
    _xray_lut_kernel(buf)


@njit(fastmath=True, cache=True)
def _firefly_field_kernel(buf: np.ndarray, t: float, count: int, r0: int, g0: int, b0: int, glow: float) -> None:
    h, w, _ = buf.shape
    for i in range(count):
        seed = (i + 1) * 1664525 + 1013904223
        fx = (((seed ^ (seed >> 13)) & 0xFFFF) / 65535.0)
        fy = ((((seed * 22695477) >> 16) & 0xFFFF) / 65535.0)
        sp = 0.25 + 0.6 * ((i % 11) / 11.0)
        px = ((fx + math.sin(t * sp + i * 0.7) * 0.08 + t * 0.02 * (1 if i % 2 == 0 else -1)) % 1.0) * w
        py = ((fy + math.cos(t * (sp * 0.85) + i * 1.1) * 0.07) % 1.0) * h
        pulse = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * (1.8 + (i % 7) * 0.3) + i))
        rad = int(max(4, min(h, w) * 0.022 * glow * pulse))
        x_lo = max(0, int(px) - rad)
        x_hi = min(w, int(px) + rad + 1)
        y_lo = max(0, int(py) - rad)
        y_hi = min(h, int(py) + rad + 1)
        inv_r2 = 1.0 / (rad * rad + 1.0)
        for y in range(y_lo, y_hi):
            dy = y - py
            dy2 = dy * dy
            for x in range(x_lo, x_hi):
                dx = x - px
                d2 = (dx * dx + dy2) * inv_r2
                if d2 < 1.0:
                    wgt = (1.0 - d2) ** 2 * pulse
                    buf[y, x, 0] = min(255, int(buf[y, x, 0] + r0 * wgt))
                    buf[y, x, 1] = min(255, int(buf[y, x, 1] + g0 * wgt))
                    buf[y, x, 2] = min(255, int(buf[y, x, 2] + b0 * wgt))


def firefly_field(
    buf: np.ndarray,
    t: float,
    count: int = 85,
    color: tuple[int, int, int] = (245, 224, 118),
    glow: float = 1.0,
) -> None:
    _firefly_field_kernel(buf, float(t), int(count), color[0], color[1], color[2], float(glow))
