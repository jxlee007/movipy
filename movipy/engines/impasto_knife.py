"""Numba-accelerated height-field palette-knife impasto engine (grey/colour dual pigment, raking light, wet reflections)."""
from __future__ import annotations

import math

import numpy as np
from numba import njit, prange
from PIL import Image, ImageDraw, ImageFilter

from ..canvas import Color, parse_color
from ..math import clamp, hash1, lerp


def _to_cool_grey(rgb: tuple[int, int, int], residue: float = 0.06) -> tuple[int, int, int]:
    """Luminance-matched cool rainy grey preserving a faint pigment residue."""
    r, g, b = float(rgb[0]), float(rgb[1]), float(rgb[2])
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    gr = lum * 0.94
    gg = lum * 0.98
    gb = min(255.0, lum * 1.07 + 4.0)
    return (
        int(clamp(lerp(gr, r, residue), 0.0, 255.0)),
        int(clamp(lerp(gg, g, residue), 0.0, 255.0)),
        int(clamp(lerp(gb, b, residue), 0.0, 255.0)),
    )


def _jitter_col(rgb: tuple[int, int, int], dv: float, warm_shift: float = 0.0) -> tuple[int, int, int]:
    r = clamp(rgb[0] * (1.0 + dv) + warm_shift * 14.0, 0.0, 255.0)
    g = clamp(rgb[1] * (1.0 + dv) + warm_shift * 6.0, 0.0, 255.0)
    b = clamp(rgb[2] * (1.0 + dv) - warm_shift * 10.0, 0.0, 255.0)
    return (int(r), int(g), int(b))


@njit(cache=True, fastmath=True)
def _sample_plate_bilinear_nb(
    src_rgb: np.ndarray,
    src_h: np.ndarray,
    src_spec: np.ndarray,
    src_grp: np.ndarray,
    out_rgb: np.ndarray,
    out_h: np.ndarray,
    out_spec: np.ndarray,
    out_grp: np.ndarray,
    cx_src: float,
    cy_src: float,
    inv_zoom: float,
    cos_r: float,
    sin_r: float,
) -> None:
    """Deterministic camera crop/pan/zoom/rotate from cached overscanned painted plate into frame buffers."""
    sh, sw, _ = src_rgb.shape
    oh, ow, _ = out_rgb.shape
    ocx = ow * 0.5
    ocy = oh * 0.5
    scale_x = sw / float(ow) * (1.0 / 1.38)
    inv_z_s = inv_zoom * scale_x
    max_x = sw - 1.001
    max_y = sh - 1.001
    for py in range(oh):
        dy = (py - ocy) * inv_z_s
        for px in range(ow):
            dx = (px - ocx) * inv_z_s
            sx = cx_src + dx * cos_r - dy * sin_r
            sy = cy_src + dx * sin_r + dy * cos_r
            if sx < 0.0:
                sx = 0.0
            elif sx > max_x:
                sx = max_x
            if sy < 0.0:
                sy = 0.0
            elif sy > max_y:
                sy = max_y
            x0 = int(sx)
            y0 = int(sy)
            fx = sx - x0
            fy = sy - y0
            w00 = (1.0 - fx) * (1.0 - fy)
            w10 = fx * (1.0 - fy)
            w01 = (1.0 - fx) * fy
            w11 = fx * fy
            x1 = x0 + 1
            y1 = y0 + 1
            out_rgb[py, px, 0] = (
                src_rgb[y0, x0, 0] * w00 + src_rgb[y0, x1, 0] * w10 + src_rgb[y1, x0, 0] * w01 + src_rgb[y1, x1, 0] * w11
            )
            out_rgb[py, px, 1] = (
                src_rgb[y0, x0, 1] * w00 + src_rgb[y0, x1, 1] * w10 + src_rgb[y1, x0, 1] * w01 + src_rgb[y1, x1, 1] * w11
            )
            out_rgb[py, px, 2] = (
                src_rgb[y0, x0, 2] * w00 + src_rgb[y0, x1, 2] * w10 + src_rgb[y1, x0, 2] * w01 + src_rgb[y1, x1, 2] * w11
            )
            out_h[py, px] = (
                src_h[y0, x0] * w00 + src_h[y0, x1] * w10 + src_h[y1, x0] * w01 + src_h[y1, x1] * w11
            )
            out_spec[py, px] = (
                src_spec[y0, x0] * w00 + src_spec[y0, x1] * w10 + src_spec[y1, x0] * w01 + src_spec[y1, x1] * w11
            )
            nx = x0 + (1 if fx > 0.5 else 0)
            ny = y0 + (1 if fy > 0.5 else 0)
            out_grp[py, px] = src_grp[ny, nx]


@njit(cache=True, fastmath=True)
def _rasterize_strokes_nb(
    paint_rgb: np.ndarray,
    height: np.ndarray,
    spec_map: np.ndarray,
    group_buf: np.ndarray,
    strokes: np.ndarray,
    use_group_lock: int,
    chroma_override: float,
    wave_cx: float,
    wave_cy: float,
    wave_rad: float,
) -> None:
    """Rasterize palette-knife strokes with slanted blade ends, ridge bevels, c1->c2 drag, and broken streaks."""
    H, W, _ = paint_rgb.shape
    N = strokes.shape[0]
    for i in range(N):
        cx = strokes[i, 0]
        cy = strokes[i, 1]
        hlen = strokes[i, 2]
        hwid = strokes[i, 3]
        if hlen < 0.7 or hwid < 0.7:
            continue
        ang = strokes[i, 4]
        skew = strokes[i, 5]
        grp_lock = int(strokes[i, 6])

        # Colour selection (full chroma vs cool grey or radial reveal wave)
        r1, g1, b1 = strokes[i, 7], strokes[i, 8], strokes[i, 9]
        r2, g2, b2 = strokes[i, 10], strokes[i, 11], strokes[i, 12]
        gr1, gg1, gb1 = strokes[i, 13], strokes[i, 14], strokes[i, 15]
        gr2, gg2, gb2 = strokes[i, 16], strokes[i, 17], strokes[i, 18]

        cmix = chroma_override
        if wave_rad > 0.0:
            dxw = cx - wave_cx
            dyw = cy - wave_cy
            dist = math.sqrt(dxw * dxw + dyw * dyw)
            local = (wave_rad - dist) / 70.0
            if local < 0.0:
                local = 0.0
            elif local > 1.0:
                local = 1.0
            if local > cmix:
                cmix = local

        cr1 = gr1 + (r1 - gr1) * cmix
        cg1 = gg1 + (g1 - gg1) * cmix
        cb1 = gb1 + (b1 - gg1) * cmix
        # Note blue channel of grey accurately
        cb1 = gb1 + (b1 - gb1) * cmix
        cr2 = gr2 + (r2 - gr2) * cmix
        cg2 = gg2 + (g2 - gg2) * cmix
        cb2 = gb2 + (b2 - gb2) * cmix

        alpha = strokes[i, 19]
        h_amp = strokes[i, 20]
        sp_amp = strokes[i, 21]
        run_out = strokes[i, 22]
        seed = strokes[i, 23]

        ca = math.cos(ang)
        sa = math.sin(ang)
        pad_x = abs(hlen * ca) + abs(hwid * sa) + abs(skew * hwid) + 2.0
        pad_y = abs(hlen * sa) + abs(hwid * ca) + abs(skew * hwid) + 2.0
        x0 = max(0, int(cx - pad_x))
        x1 = min(W, int(cx + pad_x) + 1)
        y0 = max(0, int(cy - pad_y))
        y1 = min(H, int(cy + pad_y) + 1)
        inv_l = 1.0 / hlen
        inv_w = 1.0 / hwid

        for py in range(y0, y1):
            dy = py - cy
            for px in range(x0, x1):
                if use_group_lock != 0 and grp_lock > 0 and group_buf[py, px] != grp_lock:
                    continue
                dx = px - cx
                u = (dx * ca + dy * sa) * inv_l
                v = (-dx * sa + dy * ca) * inv_w
                if v < -1.0 or v > 1.0:
                    continue
                us = u + skew * v * 0.45
                if us < -1.0 or us > 1.0:
                    continue

                # Soft crisp blade edge without plastic blur
                cov = 1.0
                if abs(v) > 0.88:
                    cov *= (1.0 - abs(v)) / 0.12
                if abs(us) > 0.90:
                    cov *= (1.0 - abs(us)) / 0.10

                # Dry-knife broken tail streaks when paint runs thin near lift-off edge
                if run_out > 0.01 and us > 1.0 - run_out:
                    tail_u = (us - (1.0 - run_out)) / run_out
                    tooth = 0.5 + 0.5 * math.sin(v * 14.5 + seed * 1.7) * math.cos(v * 29.0 - seed * 0.8)
                    if tooth < tail_u * 0.86:
                        continue
                    cov *= 1.0 - tail_u * 0.32

                a = alpha * cov
                if a <= 0.02:
                    continue

                # Two-colour blade drag + fine longitudinal knife striations
                drag = 0.5 * (us + 1.0)
                stria = 0.08 * math.sin(v * 9.0 + seed)
                dmix = drag + stria
                if dmix < 0.0:
                    dmix = 0.0
                elif dmix > 1.0:
                    dmix = 1.0
                pr = cr1 + (cr2 - cr1) * dmix
                pg = cg1 + (cg2 - cg1) * dmix
                pb = cb1 + (cb2 - cb1) * dmix

                # Height ridge profile: pressed edge along v=+0.74, lift-off lip at us=+0.82
                ridge_v = math.exp(-((v - 0.74) * 5.2) ** 2) * 0.65
                lip_u = math.exp(-((us - 0.80) * 6.5) ** 2) * 0.52
                groove = 0.08 * math.sin(v * 13.0 + seed * 2.1)
                h_val = h_amp * (0.48 + ridge_v + lip_u + groove)

                ia = 1.0 - a
                paint_rgb[py, px, 0] = paint_rgb[py, px, 0] * ia + pr * a
                paint_rgb[py, px, 1] = paint_rgb[py, px, 1] * ia + pg * a
                paint_rgb[py, px, 2] = paint_rgb[py, px, 2] * ia + pb * a
                if h_val > height[py, px]:
                    height[py, px] = height[py, px] * (1.0 - a * 0.65) + h_val * (a * 0.65 + 0.35)
                else:
                    height[py, px] = height[py, px] * ia + h_val * a
                if sp_amp > spec_map[py, px]:
                    spec_map[py, px] = spec_map[py, px] * (1.0 - a * 0.7) + sp_amp * (a * 0.7)


@njit(parallel=True, cache=True, fastmath=True)
def _shade_impasto_nb(
    paint_rgb: np.ndarray,
    height: np.ndarray,
    spec_map: np.ndarray,
    out_rgba: np.ndarray,
    lx: float,
    ly: float,
    lz: float,
    norm_strength: float,
    amb: float,
    dif: float,
    spec_boost: float,
    ao_strength: float,
    spec_r: float,
    spec_g: float,
    spec_b: float,
    lum_warmth: float,
) -> None:
    """Raking light height-field shader (norm, amb, dif, wet specular, crevice AO, zero grain)."""
    H, W, _ = paint_rgb.shape
    l_len = math.sqrt(lx * lx + ly * ly + lz * lz) + 1e-9
    nx_l, ny_l, nz_l = lx / l_len, ly / l_len, lz / l_len
    # Half vector H = normalize(L + V), V = (0, 0, 1)
    hx, hy, hz = nx_l, ny_l, nz_l + 1.0
    h_len = math.sqrt(hx * hx + hy * hy + hz * hz) + 1e-9
    hx /= h_len
    hy /= h_len
    hz /= h_len

    for y in prange(H):
        ym = y - 1 if y > 0 else 0
        yp = y + 1 if y < H - 1 else H - 1
        for x in range(W):
            xm = x - 1 if x > 0 else 0
            xp = x + 1 if x < W - 1 else W - 1

            hc = height[y, x]
            dhdx = (height[y, xp] - height[y, xm]) * norm_strength
            dhdy = (height[yp, x] - height[ym, x]) * norm_strength
            nx = -dhdx
            ny = -dhdy
            nz = 1.0
            inv_n = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            nx *= inv_n
            ny *= inv_n
            nz *= inv_n

            ndotl = nx * nx_l + ny * ny_l + nz * nz_l
            if ndotl < 0.0:
                ndotl = 0.0
            ndoth = nx * hx + ny * hy + nz * hz
            if ndoth < 0.0:
                ndoth = 0.0

            # Crevice ambient occlusion from concave ridges
            h_avg = 0.25 * (height[y, xm] + height[y, xp] + height[ym, x] + height[yp, x])
            crev = h_avg - hc
            ao = 1.0
            if crev > 0.0:
                ao = 1.0 - crev * ao_strength * 0.42
                if ao < 0.58:
                    ao = 0.58

            shade = (amb + dif * ndotl) * ao
            sp = (ndoth ** 22.0) * spec_map[y, x] * spec_boost

            r = paint_rgb[y, x, 0] * shade * (1.0 + lum_warmth * 0.08 * ndotl) + sp * spec_r
            g = paint_rgb[y, x, 1] * shade * (1.0 + lum_warmth * 0.04 * ndotl) + sp * spec_g
            b = paint_rgb[y, x, 2] * shade * (1.0 - lum_warmth * 0.05 * ndotl) + sp * spec_b

            if r < 0.0:
                r = 0.0
            elif r > 255.0:
                r = 255.0
            if g < 0.0:
                g = 0.0
            elif g > 255.0:
                g = 255.0
            if b < 0.0:
                b = 0.0
            elif b > 255.0:
                b = 255.0

            out_rgba[y, x, 0] = int(r)
            out_rgba[y, x, 1] = int(g)
            out_rgba[y, x, 2] = int(b)
            out_rgba[y, x, 3] = 255


@njit(cache=True, fastmath=True)
def blend_painted_layer_nb(
    dst_rgb: np.ndarray,
    dst_h: np.ndarray,
    dst_spec: np.ndarray,
    src_rgb: np.ndarray,
    src_h: np.ndarray,
    src_spec: np.ndarray,
    sweep_p: float,
    tilt: float = 0.22,
) -> None:
    """Paint-over transition sweep with diagonal knife edge and physical paint ridge lip."""
    H, W, _ = dst_rgb.shape
    cut_base = sweep_p * (1.0 + abs(tilt)) - (0.0 if tilt >= 0.0 else abs(tilt))
    for y in range(H):
        ny = y / float(H)
        cut_x = (cut_base + (ny - 0.5) * tilt) * W
        edge_w = 24.0
        for x in range(W):
            dx = x - cut_x
            if dx < -edge_w:
                continue
            if dx >= edge_w:
                dst_rgb[y, x, 0] = src_rgb[y, x, 0]
                dst_rgb[y, x, 1] = src_rgb[y, x, 1]
                dst_rgb[y, x, 2] = src_rgb[y, x, 2]
                dst_h[y, x] = src_h[y, x]
                dst_spec[y, x] = src_spec[y, x]
            else:
                # Active knife blade edge lip
                u = (dx + edge_w) / (2.0 * edge_w)
                lip = math.exp(-((dx / 7.5) ** 2)) * 1.1
                dst_rgb[y, x, 0] = dst_rgb[y, x, 0] * (1.0 - u) + src_rgb[y, x, 0] * u
                dst_rgb[y, x, 1] = dst_rgb[y, x, 1] * (1.0 - u) + src_rgb[y, x, 1] * u
                dst_rgb[y, x, 2] = dst_rgb[y, x, 2] * (1.0 - u) + src_rgb[y, x, 2] * u
                dst_h[y, x] = dst_h[y, x] * (1.0 - u) + src_h[y, x] * u + lip
                dst_spec[y, x] = dst_spec[y, x] * (1.0 - u) + src_spec[y, x] * u


def make_stroke(
    cx: float,
    cy: float,
    length: float,
    width: float,
    angle_deg: float,
    c1: Color,
    c2: Color | None = None,
    *,
    skew: float = 0.25,
    group_id: int = 0,
    alpha: float = 0.94,
    height: float = 1.0,
    spec: float = 0.16,
    run_out: float = 0.22,
    seed: int = 1,
    grey_residue: float = 0.06,
) -> list[float]:
    rgb1 = parse_color(c1)[:3]
    rgb2 = parse_color(c2)[:3] if c2 is not None else _jitter_col(rgb1, (hash1(seed * 13) - 0.5) * 0.12)
    gr1 = _to_cool_grey(rgb1, residue=grey_residue)
    gr2 = _to_cool_grey(rgb2, residue=grey_residue)
    return [
        float(cx),
        float(cy),
        float(length * 0.5),
        float(width * 0.5),
        float(math.radians(angle_deg)),
        float(skew),
        float(group_id),
        float(rgb1[0]),
        float(rgb1[1]),
        float(rgb1[2]),
        float(rgb2[0]),
        float(rgb2[1]),
        float(rgb2[2]),
        float(gr1[0]),
        float(gr1[1]),
        float(gr1[2]),
        float(gr2[0]),
        float(gr2[1]),
        float(gr2[2]),
        float(alpha),
        float(height),
        float(spec),
        float(run_out),
        float(seed),
    ]


class ImpastoPlate:
    """Cached overscanned oil-painting plate holding colour + grey-compatible reference, strokes, height, and wet spec."""

    def __init__(self, w: int, h: int, bg_col: Color = "#2A303C"):
        self.w = int(w)
        self.h = int(h)
        self.scale = min(w / 1920.0, h / 1080.0)
        rgb = parse_color(bg_col)[:3]
        self._ref_img = Image.new("RGB", (self.w, self.h), rgb)
        self._ref_draw = ImageDraw.Draw(self._ref_img)
        self._grp_img = Image.new("I", (self.w, self.h), 1)
        self._grp_draw = ImageDraw.Draw(self._grp_img)
        self.strokes: list[list[float]] = []

        self.paint_rgb = np.zeros((self.h, self.w, 3), dtype=np.float32)
        self.height = np.zeros((self.h, self.w), dtype=np.float32)
        self.spec_map = np.full((self.h, self.w), 0.14, dtype=np.float32)
        self.group_buf = np.ones((self.h, self.w), dtype=np.int32)
        self._built_chroma: float = -1.0

    def add_rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        c1: Color,
        c2: Color | None = None,
        *,
        group_id: int = 2,
        stroke_r: float = 34.0,
        angle_deg: float = 0.0,
        spec: float = 0.16,
        run_out: float = 0.25,
        seed: int = 1,
    ) -> None:
        rgb1 = parse_color(c1)[:3]
        self._ref_draw.rectangle([x, y, x + w, y + h], fill=rgb1)
        self._grp_draw.rectangle([x, y, x + w, y + h], fill=int(group_id))
        step_x = max(10.0, stroke_r * 1.18 * self.scale)
        step_y = max(8.0, stroke_r * 0.72 * self.scale)
        cols = max(1, int(math.ceil(w / step_x)))
        rows = max(1, int(math.ceil(h / step_y)))
        for ry in range(rows):
            for cx_i in range(cols):
                idx = seed * 131 + ry * 41 + cx_i * 17
                jx = (hash1(idx) - 0.5) * step_x * 0.48
                jy = (hash1(idx + 3) - 0.5) * step_y * 0.48
                sx = x + (cx_i + 0.5) * (w / cols) + jx
                sy = y + (ry + 0.5) * (h / rows) + jy
                dv = (hash1(idx + 7) - 0.5) * 0.12
                ang = angle_deg + (hash1(idx + 11) - 0.5) * 22.0
                ln = stroke_r * (1.85 + 0.9 * hash1(idx + 19)) * self.scale
                wd = stroke_r * (1.02 + 0.35 * hash1(idx + 23)) * self.scale
                col_a = _jitter_col(rgb1, dv)
                col_b = parse_color(c2)[:3] if c2 is not None else _jitter_col(rgb1, -dv * 1.2, warm_shift=0.35 if dv > 0 else -0.25)
                self.strokes.append(
                    make_stroke(
                        sx,
                        sy,
                        ln,
                        wd,
                        ang,
                        col_a,
                        col_b,
                        skew=(hash1(idx + 29) - 0.5) * 0.9,
                        group_id=group_id,
                        height=0.85 + 0.45 * hash1(idx + 31),
                        spec=spec,
                        run_out=run_out,
                        seed=idx,
                    )
                )

    def add_poly(
        self,
        pts: list[tuple[float, float]],
        c1: Color,
        c2: Color | None = None,
        *,
        group_id: int = 3,
        stroke_r: float = 22.0,
        angle_deg: float = -12.0,
        spec: float = 0.16,
        run_out: float = 0.18,
        seed: int = 1,
    ) -> None:
        if len(pts) < 3:
            return
        rgb1 = parse_color(c1)[:3]
        self._ref_draw.polygon(pts, fill=rgb1)
        self._grp_draw.polygon(pts, fill=int(group_id))
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1 = min(xs), max(xs)
        y0, y1 = min(ys), max(ys)
        pw, ph = max(4.0, x1 - x0), max(4.0, y1 - y0)
        step_x = max(8.0, stroke_r * 1.15 * self.scale)
        step_y = max(6.0, stroke_r * 0.72 * self.scale)
        cols = max(2, int(math.ceil(pw / step_x)))
        rows = max(2, int(math.ceil(ph / step_y)))
        for ry in range(rows):
            for cx_i in range(cols):
                idx = seed * 97 + ry * 37 + cx_i * 13
                sx = x0 + (cx_i + 0.5) * (pw / cols) + (hash1(idx) - 0.5) * step_x * 0.42
                sy = y0 + (ry + 0.5) * (ph / rows) + (hash1(idx + 5) - 0.5) * step_y * 0.42
                dv = (hash1(idx + 9) - 0.5) * 0.12
                ang = angle_deg + (hash1(idx + 13) - 0.5) * 20.0
                ln = stroke_r * (1.8 + 0.85 * hash1(idx + 17)) * self.scale
                wd = stroke_r * (0.98 + 0.36 * hash1(idx + 21)) * self.scale
                col_a = _jitter_col(rgb1, dv)
                col_b = parse_color(c2)[:3] if c2 is not None else _jitter_col(rgb1, -dv * 1.1)
                self.strokes.append(
                    make_stroke(
                        sx,
                        sy,
                        ln,
                        wd,
                        ang,
                        col_a,
                        col_b,
                        skew=(hash1(idx + 25) - 0.5) * 0.85,
                        group_id=group_id,
                        height=0.85 + 0.45 * hash1(idx + 27),
                        spec=spec,
                        run_out=run_out,
                        seed=idx,
                    )
                )

    def add_wet_reflection_stack(
        self,
        cx: float,
        y_top: float,
        y_bot: float,
        base_w: float,
        c1: Color,
        c2: Color = "#F4BC2A",
        *,
        group_id: int = 9,
        seed: int = 400,
    ) -> None:
        """Explicit broken stack of short horizontal knife dabs under a light source."""
        s = self.scale
        n_dabs = max(6, int((y_bot - y_top) / max(8.0, 14.0 * s)))
        for k in range(n_dabs):
            u = k / max(1, n_dabs - 1)
            yy = lerp(y_top, y_bot, u)
            w_dab = base_w * (1.05 - 0.55 * u) * (0.65 + 0.65 * hash1(seed + k * 7)) * s
            dx = (hash1(seed + k * 13) - 0.5) * base_w * 0.38 * s
            ang = (hash1(seed + k * 19) - 0.5) * 8.0
            a = lerp(0.92, 0.32, u)
            if hash1(seed + k * 23) > 0.16:
                self.strokes.append(
                    make_stroke(
                        cx + dx,
                        yy,
                        w_dab,
                        7.5 * s,
                        ang,
                        c1,
                        c2,
                        skew=0.18,
                        group_id=group_id,
                        alpha=a,
                        height=1.18 - 0.4 * u,
                        spec=0.30,
                        run_out=0.28,
                        seed=seed + k,
                    )
                )

    def build(self, chroma: float = 0.0) -> None:
        if abs(self._built_chroma - chroma) < 1e-4:
            return
        self._built_chroma = chroma
        # Convert group buffer and blurred 1.5px underpainting into working float32 arrays
        self.group_buf = np.asarray(self._grp_img, dtype=np.int32)
        blurred = self._ref_img.filter(ImageFilter.GaussianBlur(radius=max(0.8, 1.5 * self.scale)))
        ref_arr = np.asarray(blurred, dtype=np.float32)
        if chroma < 0.999:
            lum = 0.299 * ref_arr[:, :, 0] + 0.587 * ref_arr[:, :, 1] + 0.114 * ref_arr[:, :, 2]
            gr = np.stack([lum * 0.94, lum * 0.98, np.minimum(255.0, lum * 1.07 + 4.0)], axis=2)
            self.paint_rgb = gr * (1.0 - chroma) + ref_arr * chroma
        else:
            self.paint_rgb = ref_arr.copy()
        self.height.fill(0.18)
        self.spec_map.fill(0.14)
        if self.strokes:
            arr = np.asarray(self.strokes, dtype=np.float32)
            _rasterize_strokes_nb(self.paint_rgb, self.height, self.spec_map, self.group_buf, arr, 1, float(chroma), 0.0, 0.0, -1.0)


class ImpastoFramePainter:
    """Reusable per-frame working buffers + Numba stroke & raking-light pipeline."""

    def __init__(self, w: int, h: int):
        self.w = int(w)
        self.h = int(h)
        self.scale = min(w / 1920.0, h / 1080.0)
        self.paint_rgb = np.zeros((self.h, self.w, 3), dtype=np.float32)
        self.height = np.zeros((self.h, self.w), dtype=np.float32)
        self.spec_map = np.full((self.h, self.w), 0.15, dtype=np.float32)
        self.group_buf = np.zeros((self.h, self.w), dtype=np.int32)
        # Secondary layer for paint-over transitions
        self.alt_rgb = np.zeros((self.h, self.w, 3), dtype=np.float32)
        self.alt_h = np.zeros((self.h, self.w), dtype=np.float32)
        self.alt_spec = np.full((self.h, self.w), 0.15, dtype=np.float32)

    def load_plate(
        self,
        plate: ImpastoPlate,
        cam_x_norm: float = 0.5,
        cam_y_norm: float = 0.5,
        zoom: float = 1.0,
        rot_rad: float = 0.0,
        into_alt: bool = False,
    ) -> None:
        cx_src = plate.w * cam_x_norm
        cy_src = plate.h * cam_y_norm
        inv_z = 1.0 / max(0.35, zoom)
        ca, sa = math.cos(rot_rad), math.sin(rot_rad)
        t_rgb = self.alt_rgb if into_alt else self.paint_rgb
        t_h = self.alt_h if into_alt else self.height
        t_sp = self.alt_spec if into_alt else self.spec_map
        _sample_plate_bilinear_nb(
            plate.paint_rgb,
            plate.height,
            plate.spec_map,
            plate.group_buf,
            t_rgb,
            t_h,
            t_sp,
            self.group_buf,
            cx_src,
            cy_src,
            inv_z,
            ca,
            sa,
        )

    def stamp_strokes(
        self,
        strokes: list[list[float]],
        chroma: float = 1.0,
        wave_cx: float = 0.0,
        wave_cy: float = 0.0,
        wave_rad: float = -1.0,
        use_group_lock: bool = False,
        into_alt: bool = False,
    ) -> None:
        if not strokes:
            return
        arr = np.asarray(strokes, dtype=np.float32)
        t_rgb = self.alt_rgb if into_alt else self.paint_rgb
        t_h = self.alt_h if into_alt else self.height
        t_sp = self.alt_spec if into_alt else self.spec_map
        _rasterize_strokes_nb(
            t_rgb,
            t_h,
            t_sp,
            self.group_buf,
            arr,
            1 if use_group_lock else 0,
            float(chroma),
            float(wave_cx),
            float(wave_cy),
            float(wave_rad),
        )

    def apply_paint_over_from_alt(self, sweep_p: float, tilt: float = 0.22) -> None:
        blend_painted_layer_nb(self.paint_rgb, self.height, self.spec_map, self.alt_rgb, self.alt_h, self.alt_spec, float(sweep_p), float(tilt))

    def finish(
        self,
        out_rgba: np.ndarray,
        light: tuple[float, float, float] = (-0.55, -0.60, 0.70),
        norm_strength: float = 3.2,
        amb: float = 0.80,
        dif: float = 0.28,
        spec_boost: float = 1.25,
        ao_strength: float = 1.2,
        spec_col: tuple[int, int, int] = (232, 238, 250),
        lum_warmth: float = 0.0,
    ) -> None:
        _shade_impasto_nb(
            self.paint_rgb,
            self.height,
            self.spec_map,
            out_rgba,
            float(light[0]),
            float(light[1]),
            float(light[2]),
            float(norm_strength),
            float(amb),
            float(dif),
            float(spec_boost),
            float(ao_strength),
            float(spec_col[0]),
            float(spec_col[1]),
            float(spec_col[2]),
            float(lum_warmth),
        )
