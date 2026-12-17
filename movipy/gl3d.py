"""Headless ModernGL 3.3 3D backend with automatic pure-Python/NumPy CPU projection fallback."""
from __future__ import annotations

import math
from typing import Sequence

from .cam import iso_project, project_3d
from .canvas import Canvas, Color, parse_color


def _has_moderngl() -> bool:
    try:
        import moderngl  # type: ignore
        ctx = moderngl.create_standalone_context()
        ctx.release()
        return True
    except Exception:
        return False


GL_AVAILABLE: bool | None = None


def is_gl_available() -> bool:
    global GL_AVAILABLE
    if GL_AVAILABLE is None:
        GL_AVAILABLE = _has_moderngl()
    return GL_AVAILABLE


def _shade_color(base: Color, factor: float) -> tuple[int, int, int, int]:
    r, g, b, a = parse_color(base)
    return (
        max(0, min(255, int(r * factor))),
        max(0, min(255, int(g * factor))),
        max(0, min(255, int(b * factor))),
        a,
    )


def draw_iso_box(
    c: Canvas,
    gx: float,
    gy: float,
    gz: float,
    sx: float = 1.0,
    sy: float = 1.0,
    sz: float = 1.0,
    scale: float = 75.0,
    color: Color = "#d99b43",
    edge: Color | None = "#1e1a16",
    ox: float = 0.0,
    oy: float = 0.0,
) -> None:
    """3-tone shaded isometric box (top bright, left mid, right shaded) using CPU projection."""
    def p(x: float, y: float, z: float):
        return iso_project(gx + x, gy + y, gz + z, scale=scale, w=c.w, h=c.h, ox=ox, oy=oy)
    # Top face
    top = [p(0, sy, 0), p(sx, sy, 0), p(sx, sy, sz), p(0, sy, sz)]
    # Left face (facing -z/viewer-left)
    left = [p(0, 0, sz), p(sx, 0, sz), p(sx, sy, sz), p(0, sy, sz)]
    # Right face (facing +x/viewer-right)
    right = [p(sx, 0, 0), p(sx, 0, sz), p(sx, sy, sz), p(sx, sy, 0)]
    c.polygon(left, fill=_shade_color(color, 0.82), stroke=edge, width=1.5 * c.scale)
    c.polygon(right, fill=_shade_color(color, 0.62), stroke=edge, width=1.5 * c.scale)
    c.polygon(top, fill=_shade_color(color, 1.08), stroke=edge, width=1.5 * c.scale)


def draw_cube_3d(
    c: Canvas,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
    size: float = 1.2,
    yaw: float = 0.4,
    pitch: float = 0.35,
    cam_pos: tuple[float, float, float] = (0.0, 0.0, 4.5),
    color: Color = "#5ea8e6",
    wire: Color | None = "#f4f6fa",
) -> None:
    """Painter's-sorted 3D cube with directional Lambertian shading (works headless without GPU)."""
    h = size * 0.5
    verts = [
        (-h, -h, -h), (h, -h, -h), (h, h, -h), (-h, h, -h),
        (-h, -h, h), (h, -h, h), (h, h, h), (-h, h, h),
    ]
    cy, sy_ = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    transformed = []
    for vx, vy, vz in verts:
        rx, rz = vx * cy - vz * sy_, vx * sy_ + vz * cy
        ry, rz2 = vy * cp - rz * sp, vy * sp + rz * cp
        transformed.append((center[0] + rx, center[1] + ry, center[2] + rz2))

    proj = [project_3d(vx, vy, vz, cam_pos=cam_pos, w=c.w, h=c.h) for vx, vy, vz in transformed]
    faces = [
        (0, 1, 2, 3, 0.65),
        (4, 5, 6, 7, 1.05),
        (0, 4, 7, 3, 0.80),
        (1, 5, 6, 2, 0.72),
        (3, 2, 6, 7, 1.12),
        (0, 1, 5, 4, 0.55),
    ]
    sorted_faces = sorted(
        faces,
        key=lambda f: sum(proj[i][2] for i in f[:4]) * 0.25,
        reverse=True,
    )
    for i0, i1, i2, i3, lit in sorted_faces:
        pts = [(proj[i][0], proj[i][1]) for i in (i0, i1, i2, i3)]
        c.polygon(pts, fill=_shade_color(color, lit), stroke=wire, width=1.6 * c.scale)


def draw_point_cloud(
    c: Canvas,
    points: Sequence[tuple[float, float, float]],
    yaw: float = 0.0,
    pitch: float = 0.25,
    cam_pos: tuple[float, float, float] = (0.0, 0.0, 5.2),
    color: Color = "#39e5b6",
    radius: float = 4.0,
) -> None:
    """LiDAR / 3D particle point cloud rendered cleanly with depth sizing."""
    cy, sy_ = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    base_col = parse_color(color)
    projected = []
    for vx, vy, vz in points:
        rx, rz = vx * cy - vz * sy_, vx * sy_ + vz * cy
        ry, rz2 = vy * cp - rz * sp, vy * sp + rz * cp
        sx, sy, d = project_3d(rx, ry, rz2, cam_pos=cam_pos, w=c.w, h=c.h)
        projected.append((d, sx, sy))
    projected.sort(reverse=True)
    for d, sx, sy in projected:
        if 0 <= sx < c.w and 0 <= sy < c.h:
            r = max(1.2, radius * c.scale * (4.0 / max(1.0, d)))
            fade = max(0.3, min(1.0, 4.5 / max(1.2, d)))
            c.circle(sx, sy, r, fill=(int(base_col[0] * fade), int(base_col[1] * fade), int(base_col[2] * fade), 225))
