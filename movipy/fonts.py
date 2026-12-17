"""Devanagari (Hindi) + Latin font resolution and HarfBuzz/RAQM shaping engine.

CRITICAL RULE: Never use raw skia.Canvas.drawString() for Devanagari text, as it
breaks matras and conjuncts. All Devanagari rendering shapes glyphs with HarfBuzz
via Pillow's RAQM layout engine (libharfbuzz + libfribidi) or skia.textlayout
ParagraphBuilder before compositing into the frame buffer.
"""
from __future__ import annotations

import os
import re
from collections import OrderedDict
from functools import lru_cache
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F\uA8E0-\uA8FF]")

_WIN_FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")

_FONT_CANDIDATES = {
    "hi_sans": [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/noto/NotoSansDevanagari-Regular.ttf",
        os.path.join(_WIN_FONTS, "Nirmala.ttf"),
        os.path.join(_WIN_FONTS, "mangal.ttf"),
    ],
    "hi_sans_bold": [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
        "/usr/share/fonts/noto/NotoSansDevanagari-Bold.ttf",
        os.path.join(_WIN_FONTS, "NirmalaB.ttf"),
        os.path.join(_WIN_FONTS, "mangalb.ttf"),
    ],
    "hi_serif": [
        "/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Regular.ttf",
        "/usr/share/fonts/noto/NotoSerifDevanagari-Regular.ttf",
        os.path.join(_WIN_FONTS, "Nirmala.ttf"),
        os.path.join(_WIN_FONTS, "mangal.ttf"),
    ],
    "hi_serif_bold": [
        "/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf",
        "/usr/share/fonts/noto/NotoSerifDevanagari-Bold.ttf",
        os.path.join(_WIN_FONTS, "NirmalaB.ttf"),
        os.path.join(_WIN_FONTS, "mangalb.ttf"),
    ],
    "en_sans": [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        os.path.join(_WIN_FONTS, "segoeui.ttf"),
        os.path.join(_WIN_FONTS, "arial.ttf"),
    ],
    "en_sans_bold": [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        os.path.join(_WIN_FONTS, "segoeuib.ttf"),
        os.path.join(_WIN_FONTS, "arialbd.ttf"),
    ],
    "en_serif": [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        os.path.join(_WIN_FONTS, "georgia.ttf"),
        os.path.join(_WIN_FONTS, "times.ttf"),
    ],
    "en_serif_bold": [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        os.path.join(_WIN_FONTS, "georgiab.ttf"),
        os.path.join(_WIN_FONTS, "timesbd.ttf"),
    ],
    "mono": [
        "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        os.path.join(_WIN_FONTS, "consola.ttf"),
        os.path.join(_WIN_FONTS, "cour.ttf"),
    ],
    "mono_bold": [
        "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        os.path.join(_WIN_FONTS, "consolab.ttf"),
        os.path.join(_WIN_FONTS, "courbd.ttf"),
    ],
}

_FONT_CACHE_DIR = os.path.expanduser(
    os.environ.get("MOVIPY_CACHE_DIR") or os.environ.get("OPUS_CACHE_DIR", "~/.cache/movipy")
)
_TEXT_LRU: OrderedDict[tuple, tuple[np.ndarray, int, int]] = OrderedDict()
_MAX_LRU = 256


def has_devanagari(text: str) -> bool:
    return bool(DEVANAGARI_RE.search(text))


def _scan_system_fonts(pattern: str) -> str | None:
    roots = ["/usr/share/fonts", os.path.expanduser("~/.local/share/fonts"), _FONT_CACHE_DIR]
    if os.name == "nt":
        roots.append(os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts"))
    elif os.uname().sysname == "Darwin":
        roots.extend(["/System/Library/Fonts", "/Library/Fonts", os.path.expanduser("~/Library/Fonts")])
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, _, files in os.walk(root):
            for fn in files:
                if fn.lower().endswith((".ttf", ".otf")) and pattern.lower() in fn.lower():
                    return os.path.join(dirpath, fn)
    return None


@lru_cache(maxsize=32)
def resolve_font(role: str = "hi_sans", bold: bool = False) -> str:
    key = role
    if bold and not role.endswith("_bold"):
        if f"{role}_bold" in _FONT_CANDIDATES:
            key = f"{role}_bold"
    for path in _FONT_CANDIDATES.get(key, []):
        if os.path.isfile(path):
            return path
    # Sketch fallback -> NotoSansDevanagari or Liberation
    if "sketch" in role:
        found = _scan_system_fonts("kalam")
        if found:
            return found
        return resolve_font("hi_sans" if "hi" in role else "en_sans", bold=bold)
    if "hi" in role or "devanagari" in role:
        found = _scan_system_fonts("devanagari")
        if found:
            return found
    if "mono" in role:
        found = _scan_system_fonts("mono")
        if found:
            return found
    for fallback_key in ("hi_sans", "en_sans"):
        for path in _FONT_CANDIDATES[fallback_key]:
            if os.path.isfile(path):
                return path
    raise FileNotFoundError(f"No suitable OFL font found for role={role!r}")


def _layout_engine():
    layout = getattr(ImageFont, "Layout", None)
    if layout is not None and hasattr(layout, "RAQM"):
        try:
            from PIL import features
            if features.check("raqm"):
                return layout.RAQM
        except Exception:
            pass
    return layout.BASIC if layout is not None else 0


@lru_cache(maxsize=128)
def load_font(role: str, size: int, bold: bool = False, text_hint: str = "") -> ImageFont.FreeTypeFont:
    effective_role = role
    if has_devanagari(text_hint) and not role.startswith("hi_"):
        effective_role = "hi_serif" if "serif" in role else "hi_sans"
    path = resolve_font(effective_role, bold=bold)
    return ImageFont.truetype(path, max(8, int(size)), layout_engine=_layout_engine())


def measure_text(
    text: str,
    size: int = 36,
    role: str = "hi_sans",
    bold: bool = False,
) -> tuple[int, int]:
    font = load_font(role, size, bold=bold, text_hint=text)
    dummy = Image.new("RGBA", (8, 8))
    d = ImageDraw.Draw(dummy)
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    return max(1, int(r - l)), max(1, int(b - t))


def render_shaped_rgba(
    text: str,
    size: int = 36,
    color: Tuple[int, int, int, int] = (245, 240, 230, 255),
    role: str = "hi_sans",
    bold: bool = False,
    shadow: Tuple[int, int, int, int] | None = None,
) -> np.ndarray:
    """Shape Hindi/English text via HarfBuzz (RAQM) into a crisp RGBA numpy array."""
    key = (text, int(size), tuple(color), role, bool(bold), tuple(shadow) if shadow else None)
    if key in _TEXT_LRU:
        _TEXT_LRU.move_to_end(key)
        return _TEXT_LRU[key][0]

    font = load_font(role, size, bold=bold, text_hint=text)
    probe = Image.new("RGBA", (8, 8))
    d0 = ImageDraw.Draw(probe)
    l, t, r, b = d0.textbbox((0, 0), text, font=font)
    pad = max(6, int(size * 0.25))
    tw = max(4, int(r - l) + pad * 2)
    th = max(4, int(b - t) + pad * 2)
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ox = pad - l
    oy = pad - t
    if shadow is not None:
        draw.text((ox + 2, oy + 2), text, font=font, fill=shadow)
    draw.text((ox, oy), text, font=font, fill=color)
    arr = np.array(img, dtype=np.uint8)
    _TEXT_LRU[key] = (arr, tw, th)
    if len(_TEXT_LRU) > _MAX_LRU:
        _TEXT_LRU.popitem(last=False)
    return arr


def blit_rgba(dst: np.ndarray, src: np.ndarray, x: int, y: int, alpha: float = 1.0) -> None:
    """Fast zero-copy-slice alpha composite of shaped text bitmap onto dst RGBA buffer."""
    if alpha <= 0.001:
        return
    dh, dw, _ = dst.shape
    sh, sw, _ = src.shape
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(dw, x + sw)
    y1 = min(dh, y + sh)
    if x0 >= x1 or y0 >= y1:
        return
    sx0, sy0 = x0 - x, y0 - y
    sx1, sy1 = sx0 + (x1 - x0), sy0 + (y1 - y0)
    patch = src[sy0:sy1, sx0:sx1]
    a = (patch[:, :, 3:4].astype(np.float32) * (alpha / 255.0))
    region = dst[y0:y1, x0:x1, :3].astype(np.float32)
    out = patch[:, :, :3].astype(np.float32) * a + region * (1.0 - a)
    dst[y0:y1, x0:x1, :3] = np.clip(out, 0, 255).astype(np.uint8)
