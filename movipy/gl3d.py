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


# ---------------------------------------------------------------------------
# P1 #6 + #7: Offscreen Z-Depth FBO (ModernGL) + CPU Z-buffer + Sobel passes
# ---------------------------------------------------------------------------

PASS_NAMES: tuple[str, ...] = ("rgb", "depth", "edge")


def parse_passes(passes: str | list[str] | tuple[str, ...] | None) -> list[str]:
    """Parse and validate a requested conditioning pass list (e.g. 'rgb,depth,edge')."""
    if passes is None:
        return []
    if isinstance(passes, str):
        raw = [p.strip().lower() for p in passes.split(",") if p.strip()]
    else:
        raw = [str(p).strip().lower() for p in passes if str(p).strip()]
    out: list[str] = []
    for name in raw:
        if name not in PASS_NAMES:
            raise ValueError(f"Unknown pass {name!r}; expected subset of {PASS_NAMES}")
        if name not in out:
            out.append(name)
    return out


def shot_seed_value(base_seed: int = 42, shot_id: str | None = None) -> int:
    """Return a deterministic 31-bit integer seed stable across revisions for a shot_id."""
    import hashlib

    token = f"{int(base_seed)}::{shot_id or 'default'}".encode("utf-8")
    digest = hashlib.sha256(token).digest()
    return int.from_bytes(digest[:4], "big") & 0x7FFFFFFF


def depth_backend() -> str:
    """Return active depth rasterization backend: 'moderngl_fbo' or 'cpu_zbuffer'."""
    return "moderngl_fbo" if is_gl_available() else "cpu_zbuffer"


class DepthBuffer:
    """Per-pixel CPU Z-buffer rasterizer used when ModernGL/GPU context is unavailable."""

    def __init__(self, w: int, h: int, near: float = 0.2, far: float = 12.0):
        import numpy as np

        self.w = int(w)
        self.h = int(h)
        self.near = float(near)
        self.far = float(far)
        self.zbuf = np.full((self.h, self.w), np.inf, dtype=np.float32)

    def clear(self) -> None:
        import numpy as np

        self.zbuf.fill(np.inf)

    def rasterize_triangle(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
    ) -> None:
        """Rasterize a triangle (x, y, z_depth) with exact barycentric Z-test."""
        import numpy as np

        x0, y0, z0 = float(p0[0]), float(p0[1]), float(p0[2])
        x1, y1, z1 = float(p1[0]), float(p1[1]), float(p1[2])
        x2, y2, z2 = float(p2[0]), float(p2[1]), float(p2[2])

        min_x = max(0, int(math.floor(min(x0, x1, x2))))
        max_x = min(self.w - 1, int(math.ceil(max(x0, x1, x2))))
        min_y = max(0, int(math.floor(min(y0, y1, y2))))
        max_y = min(self.h - 1, int(math.ceil(max(y0, y1, y2))))
        if min_x > max_x or min_y > max_y:
            return

        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-6:
            return
        inv_d = 1.0 / denom

        xs = np.arange(min_x, max_x + 1, dtype=np.float32)[None, :]
        ys = np.arange(min_y, max_y + 1, dtype=np.float32)[:, None]
        w0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) * inv_d
        w1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) * inv_d
        w2 = 1.0 - w0 - w1
        mask = (w0 >= 0.0) & (w1 >= 0.0) & (w2 >= 0.0)
        if not np.any(mask):
            return
        z_interp = w0 * z0 + w1 * z1 + w2 * z2
        region = self.zbuf[min_y : max_y + 1, min_x : max_x + 1]
        closer = mask & (z_interp < region)
        region[closer] = z_interp[closer]

    def to_uint8(self) -> "object":
        """Normalize depth buffer to grayscale uint8 (near=255 bright, far=0 dark)."""
        import numpy as np

        finite = np.isfinite(self.zbuf)
        if not np.any(finite):
            return np.zeros((self.h, self.w), dtype=np.uint8)
        span = max(1e-5, self.far - self.near)
        norm = np.clip(1.0 - (self.zbuf - self.near) / span, 0.0, 1.0)
        out = np.where(finite, norm * 255.0, 0.0)
        return out.astype(np.uint8)


class ModernGLDepthRenderer:
    """Offscreen ModernGL 3.3 FBO renderer emitting synchronized color + linear depth maps."""

    _VS = """
    #version 330
    in vec3 in_pos;
    uniform float u_yaw;
    uniform float u_pitch;
    uniform vec3 u_cam;
    uniform float u_aspect;
    out float v_depth;
    void main() {
        float cy = cos(u_yaw), sy = sin(u_yaw);
        float cp = cos(u_pitch), sp = sin(u_pitch);
        vec3 r1 = vec3(in_pos.x * cy - in_pos.z * sy, in_pos.y, in_pos.x * sy + in_pos.z * cy);
        vec3 r2 = vec3(r1.x, r1.y * cp - r1.z * sp, r1.y * sp + r1.z * cp);
        vec3 rel = r2 - u_cam;
        float z = max(0.1, -rel.z);
        v_depth = z;
        float f = 1.85;
        gl_Position = vec4((rel.x * f) / (z * u_aspect), (rel.y * f) / z, clamp((z - 0.2) / 11.8 * 2.0 - 1.0, -1.0, 1.0), 1.0);
    }
    """

    _FS = """
    #version 330
    in float v_depth;
    uniform float u_near;
    uniform float u_far;
    out vec4 f_color;
    void main() {
        float d = clamp(1.0 - (v_depth - u_near) / max(0.001, u_far - u_near), 0.0, 1.0);
        f_color = vec4(d, d, d, 1.0);
    }
    """

    def __init__(self, w: int, h: int, near: float = 0.2, far: float = 12.0):
        import moderngl  # type: ignore

        self.w = int(w)
        self.h = int(h)
        self.near = float(near)
        self.far = float(far)
        self.ctx = moderngl.create_standalone_context()
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.prog = self.ctx.program(vertex_shader=self._VS, fragment_shader=self._FS)
        self.color_tex = self.ctx.texture((self.w, self.h), 4)
        self.depth_rb = self.ctx.depth_renderbuffer((self.w, self.h))
        self.fbo = self.ctx.framebuffer(color_attachments=[self.color_tex], depth_attachment=self.depth_rb)

    def render_triangles_depth(
        self,
        vertices: Sequence[tuple[float, float, float]],
        yaw: float = 0.0,
        pitch: float = 0.0,
        cam_pos: tuple[float, float, float] = (0.0, 0.0, 4.5),
    ):
        import numpy as np

        data = np.asarray(vertices, dtype=np.float32).reshape(-1, 3)
        vbo = self.ctx.buffer(data.tobytes())
        vao = self.ctx.simple_vertex_array(self.prog, vbo, "in_pos")
        self.fbo.use()
        self.fbo.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)
        self.prog["u_yaw"].value = float(yaw)
        self.prog["u_pitch"].value = float(pitch)
        self.prog["u_cam"].value = tuple(float(v) for v in cam_pos)
        self.prog["u_aspect"].value = float(self.w) / max(1.0, float(self.h))
        self.prog["u_near"].value = self.near
        self.prog["u_far"].value = self.far
        vao.render()
        raw = np.frombuffer(self.fbo.read(components=4), dtype=np.uint8).reshape(self.h, self.w, 4)
        vao.release()
        vbo.release()
        return np.flipud(raw[:, :, 0]).copy()

    def release(self) -> None:
        for obj in (self.fbo, self.color_tex, self.depth_rb, self.prog, self.ctx):
            try:
                obj.release()
            except Exception:
                pass


def sobel_edges(img):
    """Pure-NumPy Sobel gradient magnitude edge map (uint8 HxW)."""
    import numpy as np

    arr = np.asarray(img, dtype=np.float32)
    if arr.ndim == 3:
        gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    else:
        gray = arr
    pad = np.pad(gray, 1, mode="edge")
    gx = (
        -pad[:-2, :-2] + pad[:-2, 2:]
        - 2.0 * pad[1:-1, :-2] + 2.0 * pad[1:-1, 2:]
        - pad[2:, :-2] + pad[2:, 2:]
    )
    gy = (
        -pad[:-2, :-2] - 2.0 * pad[:-2, 1:-1] - pad[:-2, 2:]
        + pad[2:, :-2] + 2.0 * pad[2:, 1:-1] + pad[2:, 2:]
    )
    mag = np.sqrt(gx * gx + gy * gy)
    mx = float(mag.max()) if mag.size else 0.0
    if mx > 1e-6:
        mag = (mag / mx) * 255.0
    return np.clip(mag, 0.0, 255.0).astype(np.uint8)


def estimate_depth_from_rgb(rgb, depth_buf: DepthBuffer | None = None):
    """Return true Z-buffer uint8 depth if supplied, else deterministic luma/perspective proxy."""
    import numpy as np

    if depth_buf is not None:
        return depth_buf.to_uint8()
    arr = np.asarray(rgb, dtype=np.float32)
    h, w = arr.shape[:2]
    luma = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
    # Lower rows sit closer to camera in typical 2D horizon framing
    persp = np.linspace(0.25, 0.95, h, dtype=np.float32)[:, None]
    depth = np.clip(0.55 * persp + 0.45 * luma, 0.0, 1.0)
    return (depth * 255.0).astype(np.uint8)


def render_passes_for_frame(
    rgba,
    passes: str | list[str] | tuple[str, ...] | None,
    depth_buf: DepthBuffer | None = None,
    shot_seed: int | None = None,
) -> dict[str, "object"]:
    """Produce requested conditioning buffers ('rgb', 'depth', 'edge') from a clean-plate frame."""
    import numpy as np

    wanted = parse_passes(passes)
    if not wanted:
        return {}
    arr = np.asarray(rgba, dtype=np.uint8)
    rgb = arr[:, :, :3].copy()
    out: dict[str, object] = {}
    for name in wanted:
        if name == "rgb":
            out["rgb"] = rgb
        elif name == "depth":
            out["depth"] = estimate_depth_from_rgb(rgb, depth_buf=depth_buf)
        elif name == "edge":
            out["edge"] = sobel_edges(rgb)
    return out

