"""Pre-baked deterministic 2D & 3D camera rigs (dolly, pan, shake, 1/z inverse-zoom)."""
from __future__ import annotations

import math
from dataclasses import dataclass
from .math import clamp, eio, lerp, seg, vnoise


@dataclass
class CamState:
    x: float = 0.0
    y: float = 0.0
    zoom: float = 1.0
    rot: float = 0.0
    shake_x: float = 0.0
    shake_y: float = 0.0

    def world_to_screen(self, wx: float, wy: float, w: int, h: int) -> tuple[float, float]:
        """Convert normalized or 1080p-space world coordinates around (0,0) center into screen pixels."""
        dx = (wx - self.x) * self.zoom
        dy = (wy - self.y) * self.zoom
        if self.rot:
            c, s = math.cos(self.rot), math.sin(self.rot)
            dx, dy = dx * c - dy * s, dx * s + dy * c
        scale = min(w / 1920.0, h / 1080.0)
        return w * 0.5 + (dx + self.shake_x) * scale, h * 0.5 + (dy + self.shake_y) * scale

    def inv_zoom_stroke(self, base_px: float, w: int, h: int) -> float:
        """1/z inverse-zoom compensation so line weights stay crisp across scale jumps."""
        scale = min(w / 1920.0, h / 1080.0)
        return max(0.75, (base_px * scale) / max(0.2, self.zoom))


def dolly(t: float, t0: float, t1: float, z0: float = 1.0, z1: float = 1.18, ease=eio) -> float:
    return lerp(z0, z1, ease(seg(t, t0, t1)))


def pan(t: float, t0: float, t1: float, p0: tuple[float, float], p1: tuple[float, float], ease=eio) -> tuple[float, float]:
    u = ease(seg(t, t0, t1))
    return lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)


def shake(t: float, amp: float = 8.0, freq: float = 18.0, decay_from: float | None = None, decay_tau: float = 0.25) -> tuple[float, float]:
    att = 1.0
    if decay_from is not None:
        if t < decay_from:
            return 0.0, 0.0
        att = math.exp(-(t - decay_from) / max(1e-4, decay_tau))
    sx = (vnoise(t * freq + 11.3) - 0.5) * 2.0 * amp * att
    sy = (vnoise(t * freq + 47.9) - 0.5) * 2.0 * amp * att
    return sx, sy


def zoom_inv(z: float, base: float = 1.0) -> float:
    """Inverse-zoom scale factor 1/z for scale-invariant labels and stroke widths."""
    return base / max(1e-4, z)


def rig(
    t: float,
    dur: float,
    zoom: tuple[float, float] = (1.0, 1.08),
    pan_xy: tuple[tuple[float, float], tuple[float, float]] = ((0.0, 0.0), (0.0, 0.0)),
    shake_amp: float = 0.0,
    rot: tuple[float, float] = (0.0, 0.0),
) -> CamState:
    u = eio(clamp(t / max(1e-4, dur)))
    sx, sy = shake(t, shake_amp) if shake_amp > 0 else (0.0, 0.0)
    return CamState(
        x=lerp(pan_xy[0][0], pan_xy[1][0], u),
        y=lerp(pan_xy[0][1], pan_xy[1][1], u),
        zoom=lerp(zoom[0], zoom[1], u),
        rot=lerp(rot[0], rot[1], u),
        shake_x=sx,
        shake_y=sy,
    )


def project_3d(
    x: float,
    y: float,
    z: float,
    cam_pos: tuple[float, float, float] = (0.0, 0.0, 5.0),
    yaw: float = 0.0,
    pitch: float = 0.0,
    fov: float = 820.0,
    w: int = 1920,
    h: int = 1080,
) -> tuple[float, float, float]:
    """Deterministic pinhole 3D -> 2D screen projection (returns sx, sy, depth)."""
    dx = x - cam_pos[0]
    dy = y - cam_pos[1]
    dz = z - cam_pos[2]
    cy, sy_ = math.cos(yaw), math.sin(yaw)
    dx, dz = dx * cy - dz * sy_, dx * sy_ + dz * cy
    cp, sp = math.cos(pitch), math.sin(pitch)
    dy, dz = dy * cp - dz * sp, dy * sp + dz * cp
    depth = max(0.15, -dz)
    s = min(w / 1920.0, h / 1080.0)
    px = w * 0.5 + (dx / depth) * fov * s
    py = h * 0.5 - (dy / depth) * fov * s
    return px, py, depth


def iso_project(
    x: float,
    y: float,
    z: float,
    scale: float = 60.0,
    w: int = 1920,
    h: int = 1080,
    ox: float = 0.0,
    oy: float = 0.0,
) -> tuple[float, float]:
    """True 2:1 isometric projection."""
    s = scale * min(w / 1920.0, h / 1080.0)
    sx = w * 0.5 + ox * min(w / 1920.0, h / 1080.0) + (x - z) * 0.8660254 * s
    sy = h * 0.5 + oy * min(w / 1920.0, h / 1080.0) + (x + z) * 0.5 * s - y * s
    return sx, sy
