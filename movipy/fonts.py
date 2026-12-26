"""Devanagari (Hindi) + Latin font resolution and HarfBuzz shaping engine.

CRITICAL RULE: Never use raw drawString() for Devanagari text, as it breaks
matras and conjuncts. All Devanagari rendering shapes glyphs with HarfBuzz:
1. Primary: Pillow RAQM layout engine (libharfbuzz + libfribidi) when compiled in.
2. Fallback: skia.textlayout.ParagraphBuilder (bundled in skia-python>=130.0)
   for cross-OS shaping (e.g., Windows PyPI Pillow wheels without libraqm DLLs).
3. Last resort: Pillow BASIC with a one-time RuntimeWarning.
"""
from __future__ import annotations

import os
import re
import warnings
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
    "en_serif_italic": [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        os.path.join(_WIN_FONTS, "georgiai.ttf"),
        os.path.join(_WIN_FONTS, "timesi.ttf"),
    ],
    "en_serif_italic_bold": [
        "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf",
        os.path.join(_WIN_FONTS, "georgiaz.ttf"),
        os.path.join(_WIN_FONTS, "timesbi.ttf"),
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


_WARNED_BASIC = False


def _has_raqm() -> bool:
    layout = getattr(ImageFont, "Layout", None)
    if layout is not None and hasattr(layout, "RAQM"):
        try:
            from PIL import features
            return bool(features.check("raqm"))
        except Exception:
            return False
    return False


def _try_skia_textlayout():
    try:
        import skia  # type: ignore
        if hasattr(skia, "textlayout") and hasattr(skia.textlayout, "ParagraphBuilder"):
            return skia
    except Exception:
        pass
    return None


def shaping_backend() -> str:
    """Return active Devanagari shaping backend: 'raqm', 'skia', or 'basic'."""
    if _has_raqm():
        return "raqm"
    if _try_skia_textlayout() is not None:
        return "skia"
    return "basic"


def _layout_engine():
    layout = getattr(ImageFont, "Layout", None)
    if _has_raqm() and layout is not None:
        return layout.RAQM
    return layout.BASIC if layout is not None else 0


@lru_cache(maxsize=128)
def load_font(role: str, size: int, bold: bool = False, text_hint: str = "") -> ImageFont.FreeTypeFont:
    effective_role = role
    if has_devanagari(text_hint) and not role.startswith("hi_"):
        effective_role = "hi_serif" if "serif" in role else "hi_sans"
    path = resolve_font(effective_role, bold=bold)
    return ImageFont.truetype(path, max(8, int(size)), layout_engine=_layout_engine())


_SCRIPT_RUN_RE = re.compile(r"[\u0900-\u097F\uA8E0-\uA8FF]+(?:\s+[\u0900-\u097F\uA8E0-\uA8FF]+)*|[^\u0900-\u097F\uA8E0-\uA8FF]+")


def _script_runs(text: str, role: str, size: int, bold: bool) -> list[tuple[str, ImageFont.FreeTypeFont]]:
    if not text:
        return []
    if not has_devanagari(text):
        return [(text, load_font(role, size, bold=bold, text_hint=""))]
    parts = _SCRIPT_RUN_RE.findall(text)
    if len(parts) <= 1:
        return [(text, load_font(role, size, bold=bold, text_hint=text))]
    hi_role = "hi_serif" if "serif" in role else "hi_sans"
    en_role = "en_serif" if "serif" in role else ("mono" if "mono" in role else "en_sans")
    out: list[tuple[str, ImageFont.FreeTypeFont]] = []
    for part in parts:
        r_name = hi_role if has_devanagari(part) else en_role
        out.append((part, load_font(r_name, size, bold=bold, text_hint=part)))
    return out


def measure_text(
    text: str,
    size: int = 36,
    role: str = "hi_sans",
    bold: bool = False,
) -> tuple[int, int]:
    runs = _script_runs(text, role, size, bold)
    if not runs:
        return 1, 1
    if len(runs) == 1:
        run, font = runs[0]
        dummy = Image.new("RGBA", (8, 8))
        d = ImageDraw.Draw(dummy)
        l, t, r, b = d.textbbox((0, 0), run, font=font)
        return max(1, int(r - l)), max(1, int(b - t))
    dummy = Image.new("RGBA", (8, 8))
    d = ImageDraw.Draw(dummy)
    total_w = 0.0
    min_t, max_b = 0.0, 0.0
    for run, font in runs:
        adv = d.textlength(run, font=font)
        _, t, _, b = d.textbbox((0, 0), run, font=font, anchor="ls")
        total_w += adv
        min_t = min(min_t, t)
        max_b = max(max_b, b)
    return max(1, int(round(total_w))), max(1, int(round(max_b - min_t)))


_SKIA_UNICODE_INIT = False
_SKIA_UNICODE_OBJ: object | None = None


def _get_skia_unicode(skia_mod):
    """Lazily initialize and cache a reusable skia.Unicode instance for ParagraphBuilder."""
    global _SKIA_UNICODE_INIT, _SKIA_UNICODE_OBJ
    if _SKIA_UNICODE_INIT:
        return _SKIA_UNICODE_OBJ
    _SKIA_UNICODE_INIT = True
    uni_cls = getattr(skia_mod, "Unicode", None)
    if uni_cls is not None:
        for attr in ("ICU_Make", "Make"):
            fn = getattr(uni_cls, attr, None)
            if callable(fn):
                try:
                    _SKIA_UNICODE_OBJ = fn()
                    return _SKIA_UNICODE_OBJ
                except Exception:
                    continue
    unicodes_cls = getattr(skia_mod, "Unicodes", None)
    if unicodes_cls is not None:
        icu = getattr(unicodes_cls, "ICU", None)
        make_fn = getattr(icu, "Make", None) if icu is not None else None
        if callable(make_fn):
            try:
                _SKIA_UNICODE_OBJ = make_fn()
            except Exception:
                pass
    return _SKIA_UNICODE_OBJ


def _render_skia_paragraph_rgba(
    text: str,
    size: int,
    color: Tuple[int, int, int, int],
    role: str,
    bold: bool,
    shadow: Tuple[int, int, int, int] | None,
) -> np.ndarray:
    """Shape mixed Devanagari/Latin text natively via skia.textlayout.ParagraphBuilder."""
    import math

    skia = _try_skia_textlayout()
    if skia is None:
        raise RuntimeError("skia.textlayout is unavailable")

    tl = skia.textlayout
    provider = tl.TypefaceFontProvider() if hasattr(tl, "TypefaceFontProvider") else None
    families: list[str] = []
    # Register primary + paired script font files so Windows/Linux resolve Devanagari cleanly
    roles_to_load = [role]
    if has_devanagari(text) and not role.startswith("hi_"):
        roles_to_load.insert(0, "hi_serif" if "serif" in role else "hi_sans")
    elif not role.startswith("en_") and role != "mono":
        roles_to_load.append("en_serif" if "serif" in role else "en_sans")
    if provider is not None:
        for r_name in roles_to_load:
            try:
                fpath = resolve_font(r_name, bold=bold)
                tf = skia.Typeface.MakeFromFile(fpath)
                if tf is not None:
                    fam = tf.getFamilyName()
                    provider.registerTypeface(tf)
                    if fam not in families:
                        families.append(fam)
            except Exception:
                continue

    fc = tl.FontCollection()
    registered_provider = False
    if provider is not None:
        for setter_name in ("setAssetFontManager", "setDynamicFontManager", "setTestFontManager"):
            setter = getattr(fc, setter_name, None)
            if callable(setter):
                try:
                    setter(provider)
                    registered_provider = True
                    break
                except Exception:
                    continue
    default_mgr = skia.FontMgr.RefDefault()
    if hasattr(fc, "setDefaultFontManager"):
        if not registered_provider and provider is not None and families:
            try:
                fc.setDefaultFontManager(provider)
            except Exception:
                fc.setDefaultFontManager(default_mgr)
        else:
            fc.setDefaultFontManager(default_mgr)

    def _build_para(rgba: Tuple[int, int, int, int]):
        pstyle = tl.ParagraphStyle()
        tstyle = tl.TextStyle()
        tstyle.setFontSize(float(max(8, int(size))))
        tstyle.setColor(skia.Color(int(rgba[0]), int(rgba[1]), int(rgba[2]), int(rgba[3])))
        if families:
            tstyle.setFontFamilies(families)
        if bold:
            tstyle.setFontStyle(skia.FontStyle.Bold())
        sk_unicode = _get_skia_unicode(skia)
        if sk_unicode is not None:
            try:
                builder = tl.ParagraphBuilder.make(pstyle, fc, sk_unicode)
            except TypeError:
                builder = tl.ParagraphBuilder.make(pstyle, fc)
        else:
            builder = tl.ParagraphBuilder.make(pstyle, fc)
        builder.pushStyle(tstyle)
        builder.addText(text)
        builder.pop()
        para = builder.Build()
        para.layout(float(max(4096, int(size) * max(8, len(text)) * 2)))
        max_iw = getattr(para, "MaxIntrinsicWidth", None)
        if max_iw is None:
            max_iw = para.maxIntrinsicWidth
        tight_w = max(4.0, float(max_iw) + 2.0)
        para.layout(tight_w)
        return para

    para = _build_para(color)
    pad = max(6, int(size * 0.25))
    sh_off = 2 if shadow is not None else 0
    max_iw = getattr(para, "MaxIntrinsicWidth", None)
    if max_iw is None:
        max_iw = para.maxIntrinsicWidth
    para_h = getattr(para, "Height", None)
    if para_h is None:
        para_h = para.height
    tw = max(4, int(math.ceil(float(max_iw))) + pad * 2 + sh_off)
    th = max(4, int(math.ceil(float(para_h))) + pad * 2 + sh_off)

    info = skia.ImageInfo.Make(
        tw,
        th,
        skia.ColorType.kRGBA_8888_ColorType,
        skia.AlphaType.kUnpremul_AlphaType,
    )
    surface = skia.Surface.MakeRaster(info)
    canvas = surface.getCanvas()
    canvas.clear(skia.ColorTRANSPARENT)
    if shadow is not None:
        p_sh = _build_para(shadow)
        p_sh.paint(canvas, float(pad + 2), float(pad + 2))
    para.paint(canvas, float(pad), float(pad))
    img = surface.makeImageSnapshot()
    arr = img.toarray(
        colorType=skia.ColorType.kRGBA_8888_ColorType,
        alphaType=skia.AlphaType.kUnpremul_AlphaType,
    )
    return np.ascontiguousarray(arr, dtype=np.uint8)


def render_shaped_rgba(
    text: str,
    size: int = 36,
    color: Tuple[int, int, int, int] = (245, 240, 230, 255),
    role: str = "hi_sans",
    bold: bool = False,
    shadow: Tuple[int, int, int, int] | None = None,
) -> np.ndarray:
    """Shape Hindi/English text via HarfBuzz (RAQM -> skia.textlayout -> BASIC) into RGBA."""
    global _WARNED_BASIC
    key = (text, int(size), tuple(color), role, bool(bold), tuple(shadow) if shadow else None)
    if key in _TEXT_LRU:
        _TEXT_LRU.move_to_end(key)
        return _TEXT_LRU[key][0]

    backend = shaping_backend()
    if backend == "skia":
        arr = _render_skia_paragraph_rgba(text, int(size), color, role, bool(bold), shadow)
        _TEXT_LRU[key] = (arr, arr.shape[1], arr.shape[0])
        if len(_TEXT_LRU) > _MAX_LRU:
            _TEXT_LRU.popitem(last=False)
        return arr

    if backend == "basic" and has_devanagari(text) and not _WARNED_BASIC:
        _WARNED_BASIC = True
        warnings.warn(
            "Neither Pillow RAQM nor skia.textlayout is available; Devanagari conjuncts may mis-shape under BASIC layout.",
            RuntimeWarning,
            stacklevel=2,
        )

    runs = _script_runs(text, role, size, bold)
    probe = Image.new("RGBA", (8, 8))
    d0 = ImageDraw.Draw(probe)
    pad = max(6, int(size * 0.25))

    if len(runs) <= 1:
        font = runs[0][1] if runs else load_font(role, size, bold=bold, text_hint=text)
        l, t, r, b = d0.textbbox((0, 0), text, font=font)
        tw = max(4, int(r - l) + pad * 2)
        th = max(4, int(b - t) + pad * 2)
        img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        ox = pad - l
        oy = pad - t
        if shadow is not None:
            draw.text((ox + 2, oy + 2), text, font=font, fill=shadow)
        draw.text((ox, oy), text, font=font, fill=color)
    else:
        total_w = 0.0
        min_t, max_b = 0.0, 0.0
        advances: list[float] = []
        for run, font in runs:
            adv = float(d0.textlength(run, font=font))
            _, rt, _, rb = d0.textbbox((0, 0), run, font=font, anchor="ls")
            advances.append(adv)
            total_w += adv
            min_t = min(min_t, float(rt))
            max_b = max(max_b, float(rb))
        tw = max(4, int(round(total_w)) + pad * 2)
        th = max(4, int(round(max_b - min_t)) + pad * 2)
        img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cur_x = float(pad)
        base_y = float(pad) - min_t
        for (run, font), adv in zip(runs, advances):
            if shadow is not None:
                draw.text((cur_x + 2, base_y + 2), run, font=font, fill=shadow, anchor="ls")
            draw.text((cur_x, base_y), run, font=font, fill=color, anchor="ls")
            cur_x += adv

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
