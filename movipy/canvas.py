"""Single-buffer 2D drawing canvas (Pillow + HarfBuzz/RAQM + NumPy RGBA backing buffer)."""
from __future__ import annotations

import math
from typing import Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw

from . import fonts
from .math import clamp, lerp

Color = str | Tuple[int, int, int] | Tuple[int, int, int, int]


def parse_color(c: Color, alpha: float | None = None) -> tuple[int, int, int, int]:
    if isinstance(c, str):
        s = c.strip().lstrip("#")
        if len(s) == 3:
            s = "".join(ch * 2 for ch in s)
        if len(s) == 6:
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            a = 255
        elif len(s) == 8:
            r, g, b, a = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(s[6:8], 16)
        else:
            r, g, b, a = 255, 255, 255, 255
    elif len(c) == 3:
        r, g, b, a = int(c[0]), int(c[1]), int(c[2]), 255
    else:
        r, g, b, a = int(c[0]), int(c[1]), int(c[2]), int(c[3])
    if alpha is not None:
        a = int(clamp(alpha, 0.0, 1.0) * 255)
    return (
        max(0, min(255, r)),
        max(0, min(255, g)),
        max(0, min(255, b)),
        max(0, min(255, a)),
    )


def _pil_shares_array(img: Image.Image, arr: np.ndarray) -> bool:
    """Measure whether a PIL image aliases the given NumPy array memory."""
    try:
        view = np.asarray(img)
        return bool(np.shares_memory(arr, view))
    except Exception:
        return False


class Canvas:
    """Draws deterministically into a single pre-allocated (H, W, 4) uint8 RGBA frame buffer."""

    def __init__(self, w: int, h: int, buf: np.ndarray | None = None):
        self.w = int(w)
        self.h = int(h)
        if buf is None:
            self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        else:
            self.buf = buf
        self.buf[:, :, 3] = 255
        self._img = Image.fromarray(self.buf[:, :, :3], mode="RGB")
        self._draw = ImageDraw.Draw(self._img, "RGBA")
        self._pil_shares_buf = _pil_shares_array(self._img, self.buf[:, :, :3])
        self._pil_dirty = False
        self._buf_dirty = False
        self.texts_frame: list[dict] = []
        self.render_flags: set[str] = set()

    def sync_from_buf(self) -> None:
        """Refresh PIL view after direct NumPy/Numba in-place buffer writes."""
        self._img = Image.fromarray(self.buf[:, :, :3], mode="RGB")
        self._draw = ImageDraw.Draw(self._img, "RGBA")
        self._pil_shares_buf = _pil_shares_array(self._img, self.buf[:, :, :3])
        self._buf_dirty = False
        self._pil_dirty = False

    def sync_to_buf(self) -> None:
        """Copy PIL raster changes back into self.buf only when PIL does not alias self.buf."""
        if not self._pil_dirty:
            return
        if not self._pil_shares_buf:
            self.buf[:, :, :3] = np.asarray(self._img, dtype=np.uint8)
        self.buf[:, :, 3] = 255
        self._pil_dirty = False

    def _ensure_pil(self) -> None:
        """Ensure PIL image reflects buffer writes before drawing PIL shapes."""
        if self._buf_dirty:
            self.sync_from_buf()
        self._pil_dirty = True

    @property
    def scale(self) -> float:
        return min(self.w / 1920.0, self.h / 1080.0)

    def clear(self, color: Color = "#0d0b09") -> None:
        r, g, b, _ = parse_color(color)
        self.buf[:, :, 0] = r
        self.buf[:, :, 1] = g
        self.buf[:, :, 2] = b
        self.buf[:, :, 3] = 255
        self.sync_from_buf()

    def gradient_v(self, top: Color, bottom: Color) -> None:
        c0 = parse_color(top)
        c1 = parse_color(bottom)
        t = np.linspace(0.0, 1.0, self.h, dtype=np.float32)[:, None, None]
        grad = np.zeros((self.h, 1, 3), dtype=np.uint8)
        for ch in range(3):
            grad[:, 0, ch] = np.clip(c0[ch] * (1.0 - t[:, 0, 0]) + c1[ch] * t[:, 0, 0], 0, 255).astype(np.uint8)
        self.buf[:, :, :3] = grad
        self.buf[:, :, 3] = 255
        self.sync_from_buf()

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: Color | None = None,
        stroke: Color | None = None,
        width: float = 2.0,
        radius: float = 0.0,
    ) -> None:
        self._ensure_pil()
        xy = [x, y, x + w, y + h]
        fc = parse_color(fill) if fill is not None else None
        sc = parse_color(stroke) if stroke is not None else None
        sw = max(1, int(round(width))) if sc else 0
        if radius > 0.5:
            self._draw.rounded_rectangle(xy, radius=radius, fill=fc, outline=sc, width=sw)
        else:
            self._draw.rectangle(xy, fill=fc, outline=sc, width=sw)

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: Color | None = None,
        stroke: Color | None = None,
        width: float = 2.0,
    ) -> None:
        if r <= 0.2:
            return
        self._ensure_pil()
        xy = [cx - r, cy - r, cx + r, cy + r]
        fc = parse_color(fill) if fill is not None else None
        sc = parse_color(stroke) if stroke is not None else None
        sw = max(1, int(round(width))) if sc else 0
        self._draw.ellipse(xy, fill=fc, outline=sc, width=sw)

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: Color | None = None,
        stroke: Color | None = None,
        width: float = 2.0,
    ) -> None:
        if rx <= 0.5 or ry <= 0.5:
            return
        self._ensure_pil()
        xy = [cx - rx, cy - ry, cx + rx, cy + ry]
        fc = parse_color(fill) if fill is not None else None
        sc = parse_color(stroke) if stroke is not None else None
        sw = max(1, int(round(width))) if sc else 0
        self._draw.ellipse(xy, fill=fc, outline=sc, width=sw)

    def line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: Color = "#f3d98b",
        width: float = 2.0,
    ) -> None:
        self._ensure_pil()
        self._draw.line([(x0, y0), (x1, y1)], fill=parse_color(color), width=max(1, int(round(width))))

    def polyline(
        self,
        pts: Sequence[tuple[float, float]],
        color: Color = "#f3d98b",
        width: float = 2.0,
        closed: bool = False,
    ) -> None:
        if len(pts) < 2:
            return
        self._ensure_pil()
        seq = list(pts) + ([pts[0]] if closed else [])
        self._draw.line(seq, fill=parse_color(color), width=max(1, int(round(width))), joint="curve")

    def polygon(
        self,
        pts: Sequence[tuple[float, float]],
        fill: Color | None = None,
        stroke: Color | None = None,
        width: float = 2.0,
    ) -> None:
        if len(pts) < 3:
            return
        self._ensure_pil()
        fc = parse_color(fill) if fill is not None else None
        sc = parse_color(stroke) if stroke is not None else None
        self._draw.polygon(list(pts), fill=fc, outline=sc, width=max(1, int(round(width))) if sc else 1)

    def arc(
        self,
        cx: float,
        cy: float,
        r: float,
        start_deg: float,
        end_deg: float,
        color: Color = "#f3d98b",
        width: float = 3.0,
    ) -> None:
        if r <= 0.5:
            return
        self._ensure_pil()
        self._draw.arc(
            [cx - r, cy - r, cx + r, cy + r],
            start=start_deg,
            end=end_deg,
            fill=parse_color(color),
            width=max(1, int(round(width))),
        )

    def gline(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        gold: Color = "#c9a24b",
        hi: Color = "#fff4d2",
        width: float = 3.0,
    ) -> None:
        """Engraved keyline: dark recess + metallic gold stroke + hairline highlight."""
        self.line(x0, y0, x1, y1, color="#060504", width=width + 2.5 * self.scale)
        self.line(x0, y0, x1, y1, color=gold, width=width)
        self.line(x0, y0 - 0.6 * self.scale, x1, y1 - 0.6 * self.scale, color=hi, width=max(1.0, width * 0.35))

    def airbrush(
        self,
        pts: Sequence[tuple[float, float]],
        dark: Color,
        light: Color,
        rim: Color | None = None,
    ) -> None:
        """Hard-edged stepped airbrushed polygon + subtle upper-left lit rim."""
        self.polygon(pts, fill=dark)
        if len(pts) >= 3:
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            inner = [(lerp(p[0], cx, 0.22) - 2.0 * self.scale, lerp(p[1], cy, 0.22) - 2.0 * self.scale) for p in pts]
            c_light = parse_color(light, alpha=0.55)
            self.polygon(inner, fill=c_light)
        if rim is not None:
            self.polyline(pts, color=rim, width=max(1.2, 2.0 * self.scale), closed=True)

    def bezier(
        self,
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
        p3: tuple[float, float],
        color: Color = "#f3d98b",
        width: float = 2.0,
        steps: int = 24,
        progress: float = 1.0,
    ) -> None:
        n = max(2, int(steps * clamp(progress)))
        pts = []
        for i in range(n + 1):
            u = (i / steps) * clamp(progress)
            iu = 1.0 - u
            x = iu**3 * p0[0] + 3 * iu**2 * u * p1[0] + 3 * iu * u**2 * p2[0] + u**3 * p3[0]
            y = iu**3 * p0[1] + 3 * iu**2 * u * p1[1] + 3 * iu * u**2 * p2[1] + u**3 * p3[1]
            pts.append((x, y))
        self.polyline(pts, color=color, width=width)

    def grid(
        self,
        step_px: float = 64.0,
        color: Color = (255, 255, 255, 24),
        width: float = 1.0,
    ) -> None:
        self._ensure_pil()
        step = max(12.0, step_px * self.scale)
        c = parse_color(color)
        x = step
        while x < self.w:
            self._draw.line([(x, 0), (x, self.h)], fill=c, width=max(1, int(round(width))))
            x += step
        y = step
        while y < self.h:
            self._draw.line([(0, y), (self.w, y)], fill=c, width=max(1, int(round(width))))
            y += step

    def arrow(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: Color = "#f3d98b",
        width: float = 3.0,
        head: float = 14.0,
    ) -> None:
        self.line(x0, y0, x1, y1, color=color, width=width)
        ang = math.atan2(y1 - y0, x1 - x0)
        hl = head * self.scale
        a1 = ang + math.pi * 0.82
        a2 = ang - math.pi * 0.82
        self.polygon([(x1, y1), (x1 + math.cos(a1) * hl, y1 + math.sin(a1) * hl), (x1 + math.cos(a2) * hl, y1 + math.sin(a2) * hl)], fill=color)

    def chart_bar(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        values: Sequence[float],
        colors: Sequence[Color] | None = None,
        progress: float = 1.0,
    ) -> None:
        if not values:
            return
        vmax = max(max(values), 1e-6)
        n = len(values)
        gap = max(4.0, w * 0.04)
        bw = (w - gap * (n - 1)) / n
        for i, val in enumerate(values):
            bh = h * (val / vmax) * clamp(progress)
            col = colors[i % len(colors)] if colors else "#e09f3e"
            self.rect(x + i * (bw + gap), y + h - bh, bw, bh, fill=col, radius=3.0 * self.scale)

    def chart_line(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        values: Sequence[float],
        color: Color = "#7ee0c6",
        width: float = 3.5,
        progress: float = 1.0,
    ) -> None:
        if len(values) < 2:
            return
        vmin, vmax = min(values), max(values)
        span = max(1e-6, vmax - vmin)
        n = len(values)
        pts = []
        limit_idx = max(1, int(round((n - 1) * clamp(progress))))
        for i in range(limit_idx + 1):
            px = x + (i / (n - 1)) * w
            py = y + h - ((values[i] - vmin) / span) * h
            pts.append((px, py))
        self.polyline(pts, color=color, width=width)

    def text(
        self,
        text: str,
        x: float,
        y: float,
        size: float = 40.0,
        color: Color = "#f7f4eb",
        role: str = "hi_sans",
        bold: bool = False,
        align: str = "center",
        alpha: float = 1.0,
        track_id: str | None = None,
        pass_check: bool = False,
        shadow: Color | None = (0, 0, 0, 160),
    ) -> tuple[int, int, int, int]:
        """Shape and draw Hindi/Latin text using HarfBuzz RAQM, syncing to buffer and registering readcheck box."""
        if not text or alpha <= 0.001:
            return (0, 0, 0, 0)
        self.sync_to_buf()
        px_size = max(10, int(round(size * self.scale)))
        rgba_col = parse_color(color, alpha=alpha)
        sh_col = parse_color(shadow, alpha=alpha * 0.7) if shadow else None
        bmp = fonts.render_shaped_rgba(text, size=px_size, color=rgba_col, role=role, bold=bold, shadow=sh_col)
        bh, bw = bmp.shape[0], bmp.shape[1]
        if align == "center":
            dx = int(round(x - bw * 0.5))
        elif align == "right":
            dx = int(round(x - bw))
        else:
            dx = int(round(x))
        dy = int(round(y - bh * 0.5))
        fonts.blit_rgba(self.buf, bmp, dx, dy, alpha=1.0)
        self._buf_dirty = True
        box = (dx, dy, dx + bw, dy + bh)
        if track_id is not None:
            self.texts_frame.append({
                "id": str(track_id),
                "text": text,
                "x0": box[0],
                "y0": box[1],
                "x1": box[2],
                "y1": box[3],
                "pass": bool(pass_check),
            })
        return box


def benchmark_canvas(w: int = 1920, h: int = 1080, iters: int = 20) -> dict[str, object]:
    """Measure frame time and verify whether PIL shares memory with the RGBA backing buffer."""
    import time

    c = Canvas(w, h)
    # Warm-up
    c.clear("#10141c")
    c.rect(120, 120, 420, 220, fill="#e1251b")
    c.sync_to_buf()

    t0 = time.perf_counter()
    for i in range(max(1, iters)):
        c.clear("#10141c")
        c.rect(100 + (i % 10), 120, 480, 240, fill="#e1251b", stroke="#ffffff", width=3.0)
        c.circle(w * 0.5, h * 0.5, 110, fill="#38bdf8")
        c.sync_to_buf()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0 / max(1, iters)

    t1 = time.perf_counter()
    for _ in range(max(1, iters)):
        c._pil_dirty = True
        c.buf[:, :, :3] = np.asarray(c._img, dtype=np.uint8)
        c._pil_dirty = False
    copy_ms = (time.perf_counter() - t1) * 1000.0 / max(1, iters)

    return {
        "width": w,
        "height": h,
        "pil_shares_buf": bool(c._pil_shares_buf),
        "avg_frame_ms": round(elapsed_ms, 3),
        "avg_explicit_copy_ms": round(copy_ms, 3),
    }
