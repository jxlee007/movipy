"""Kinetic typography, bilingual Hindi+English subtitle plates, badges, dials, and end cards."""
from __future__ import annotations

import math

from .canvas import Canvas, Color, parse_color
from .math import clamp, eo, lerp, seg


def _lum(col: Color) -> float:
    r, g, b, _ = parse_color(col)
    return 0.299 * r + 0.587 * g + 0.114 * b


def title_card(
    c: Canvas,
    hi: str,
    en: str,
    t: float,
    t0: float = 0.0,
    t1: float = 4.5,
    accent: Color = "#f3d98b",
    bg: Color = "#0d0b09",
    ink: Color = "#fff4d2",
    serif: bool = False,
) -> None:
    """Architectural bilingual title plate (Hindi on top, English below) unfolding from center."""
    if t < t0 or t > t1:
        return
    u = eo(seg(t, t0, t0 + 0.55))
    fade_out = 1.0 - seg(t, t1 - 0.35, t1)
    alpha = clamp(u * fade_out)
    cx, cy = c.w * 0.5, c.h * 0.46
    bar_w = c.w * 0.68 * u
    bar_h = 190.0 * c.scale
    c.rect(cx - bar_w * 0.5, cy - bar_h * 0.5, bar_w, bar_h, fill=parse_color(bg, 0.90 * alpha), stroke=parse_color(accent, alpha), width=2.5 * c.scale, radius=6.0 * c.scale)
    if u > 0.25:
        ta = clamp((u - 0.25) / 0.75) * fade_out
        hi_role = "hi_serif" if serif else "hi_sans"
        en_role = "en_serif" if serif else "en_sans"
        sh = None if _lum(bg) > 140 else (0, 0, 0, 160)
        c.text(hi, cx, cy - 34 * c.scale, size=56, color=ink, role=hi_role, bold=True, alpha=ta, track_id="title_hi", shadow=sh)
        c.text(en, cx, cy + 40 * c.scale, size=34, color=accent, role=en_role, bold=False, alpha=ta, track_id="title_en", shadow=sh)


def subtitle_plate(
    c: Canvas,
    hi: str,
    en: str,
    alpha: float = 1.0,
    bg: Color = "#0a0908",
    border: Color = "#c9a24b",
    hi_color: Color | None = None,
    en_color: Color | None = None,
) -> None:
    """Stacked bilingual subtitle bar: Hindi Devanagari on top line, English on bottom line."""
    if alpha <= 0.01 or (not hi and not en):
        return
    light = _lum(bg) > 140
    hi_col = hi_color or ("#111111" if light else "#fff7e2")
    en_col = en_color or ("#3a3a3a" if light else "#dcd4c0")
    sh = None if light else (0, 0, 0, 160)
    cx = c.w * 0.5
    cy = c.h * 0.885
    pw = c.w * 0.82
    ph = 116.0 * c.scale
    c.rect(cx - pw * 0.5, cy - ph * 0.5, pw, ph, fill=parse_color(bg, 0.90 * alpha), stroke=parse_color(border, 0.90 * alpha), width=2.2 * c.scale, radius=8.0 * c.scale)
    if hi:
        c.text(hi, cx, cy - 22 * c.scale, size=38, color=hi_col, role="hi_sans", bold=True, alpha=alpha, shadow=sh)
    if en:
        c.text(en, cx, cy + 28 * c.scale, size=27, color=en_col, role="en_sans", bold=False, alpha=alpha, shadow=sh)


def badge(
    c: Canvas,
    label_hi: str,
    label_en: str,
    x: float,
    y: float,
    accent: Color = "#e07a5f",
    bg: Color = "#16181d",
    alpha: float = 1.0,
    track_id: str | None = None,
) -> None:
    w = 360.0 * c.scale
    h = 88.0 * c.scale
    light = _lum(bg) > 140
    hi_col = "#111111" if light else "#ffffff"
    sh = None if light else (0, 0, 0, 160)
    c.rect(x - w * 0.5, y - h * 0.5, w, h, fill=parse_color(bg, 0.92 * alpha), stroke=parse_color(accent, alpha), width=2.0 * c.scale, radius=10.0 * c.scale)
    c.text(label_hi, x, y - 16 * c.scale, size=26, color=hi_col, role="hi_sans", bold=True, alpha=alpha, track_id=f"{track_id}_hi" if track_id else None, shadow=sh)
    c.text(label_en, x, y + 20 * c.scale, size=20, color=accent, role="en_sans", bold=False, alpha=alpha, track_id=f"{track_id}_en" if track_id else None, shadow=sh)


def dial(
    c: Canvas,
    cx: float,
    cy: float,
    r: float,
    progress: float,
    value_label: str = "",
    color: Color = "#f3d98b",
    bg: Color = "#25211b",
) -> None:
    c.circle(cx, cy, r, fill=parse_color(bg, 0.85), stroke=parse_color(color, 0.4), width=4.0 * c.scale)
    c.arc(cx, cy, r * 0.86, -90, -90 + 360.0 * clamp(progress), color=color, width=7.0 * c.scale)
    if value_label:
        sh = None if _lum(bg) > 140 else (0, 0, 0, 160)
        c.text(value_label, cx, cy, size=34, color=color, role="mono", bold=True, shadow=sh)


def progress_bar(
    c: Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    progress: float,
    color: Color = "#7ee0c6",
    bg: Color = "#1d222b",
) -> None:
    c.rect(x, y, w, h, fill=bg, radius=h * 0.5)
    c.rect(x, y, max(h, w * clamp(progress)), h, fill=color, radius=h * 0.5)


def stat_callout(
    c: Canvas,
    number: str,
    hi: str,
    en: str,
    x: float,
    y: float,
    color: Color = "#f3d98b",
    alpha: float = 1.0,
    track_id: str = "stat",
) -> None:
    sy = max(0, min(c.h - 1, int(round(y))))
    sx = max(0, min(c.w - 1, int(round(x))))
    px = c.buf[sy, sx, :3]
    light = (0.299 * int(px[0]) + 0.587 * int(px[1]) + 0.114 * int(px[2])) > 140
    hi_col = "#121212" if light else "#ffffff"
    en_col = "#3d424b" if light else "#c9ced6"
    sh = None if light else (0, 0, 0, 160)
    c.text(number, x, y - 48 * c.scale, size=76, color=color, role="mono", bold=True, alpha=alpha, track_id=f"{track_id}_num", shadow=sh)
    c.text(hi, x, y + 18 * c.scale, size=34, color=hi_col, role="hi_sans", bold=True, alpha=alpha, track_id=f"{track_id}_hi", shadow=sh)
    c.text(en, x, y + 58 * c.scale, size=24, color=en_col, role="en_sans", alpha=alpha, track_id=f"{track_id}_en", shadow=sh)


def end_card(
    c: Canvas,
    hi: str,
    en: str,
    credit: str,
    t: float,
    t0: float,
    accent: Color = "#f3d98b",
    bg: Color = "#0b0a09",
) -> None:
    if t < t0:
        return
    u = eo(seg(t, t0, t0 + 0.5))
    c.rect(0, 0, c.w, c.h, fill=parse_color(bg, 0.94 * u))
    cx, cy = c.w * 0.5, c.h * 0.45
    c.gline(cx - 280 * c.scale * u, cy - 86 * c.scale, cx + 280 * c.scale * u, cy - 86 * c.scale, gold=accent, width=3.0 * c.scale)
    c.text(hi, cx, cy - 26 * c.scale, size=50, color="#fff6e0", role="hi_sans", bold=True, alpha=u, track_id="end_hi")
    c.text(en, cx, cy + 38 * c.scale, size=32, color=accent, role="en_sans", alpha=u, track_id="end_en")
    if credit:
        c.text(credit, cx, c.h * 0.80, size=20, color="#9a9588", role="mono", alpha=u, track_id="end_credit", pass_check=True)


def skewed_title_card(
    c: Canvas,
    hi: str,
    en: str,
    t: float,
    t0: float = 0.6,
    t1: float = 3.9,
    bg: Color = "#1A1D26",
    ink: Color = "#0B0C10",
    accent: Color = "#E62038",
    fg: Color = "#F7F9FC",
) -> None:
    """Hard-edged skewed action parallelogram title slam with crimson accent bar (Hindi top, English bottom)."""
    if t < t0 or t > t1:
        return
    s = c.scale
    u = eo(seg(t, t0, t0 + 0.25))
    fade = 1.0 - seg(t, t1 - 0.22, t1)
    alpha = clamp(u * fade)
    if alpha <= 0.01:
        return
    cx = lerp(-c.w * 0.3, c.w * 0.44, u)
    cy = c.h * 0.24
    pw, ph, skew = c.w * 0.52, 168.0 * s, 38.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    # Hard offset cel shadow
    sh_pts = [(x0 + skew + 12 * s, y0 + 12 * s), (x0 + pw + skew + 12 * s, y0 + 12 * s), (x0 + pw - skew + 12 * s, y0 + ph + 12 * s), (x0 - skew + 12 * s, y0 + ph + 12 * s)]
    c.polygon(sh_pts, fill=parse_color(ink, alpha))
    # Main slate plate + 6px ink border + crimson left slash bar
    plate = [(x0 + skew, y0), (x0 + pw + skew, y0), (x0 + pw - skew, y0 + ph), (x0 - skew, y0 + ph)]
    c.polygon(plate, fill=parse_color(bg, 0.96 * alpha), stroke=parse_color(ink, alpha), width=max(3.0, 6.0 * s))
    bar = [(x0 + skew, y0), (x0 + skew + 28 * s, y0), (x0 - skew + 28 * s, y0 + ph), (x0 - skew, y0 + ph)]
    c.polygon(bar, fill=parse_color(accent, alpha), stroke=parse_color(ink, alpha), width=max(2.0, 5.0 * s))
    c.text(hi, cx + 8 * s, cy - 28 * s, size=54, color=fg, role="hi_sans", bold=True, alpha=alpha, track_id="ninja_title_hi")
    c.text(en.upper(), cx + 8 * s, cy + 38 * s, size=30, color=accent, role="en_sans", bold=True, alpha=alpha, track_id="ninja_title_en")


def skewed_subtitle_plate(
    c: Canvas,
    hi: str,
    en: str,
    alpha: float = 1.0,
    bg: Color = "#1A1D26",
    border: Color = "#0B0C10",
    accent: Color = "#E62038",
) -> None:
    """Skewed dark-slate bilingual subtitle plate with solid crimson left accent bar."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.885
    pw, ph, skew = c.w * 0.80, 114.0 * s, 26.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    plate = [(x0 + skew, y0), (x0 + pw + skew, y0), (x0 + pw - skew, y0 + ph), (x0 - skew, y0 + ph)]
    c.polygon(plate, fill=parse_color(bg, 0.96 * alpha), stroke=parse_color(border, alpha), width=max(2.5, 5.5 * s))
    bar = [(x0 + skew, y0), (x0 + skew + 22 * s, y0), (x0 - skew + 22 * s, y0 + ph), (x0 - skew, y0 + ph)]
    c.polygon(bar, fill=parse_color(accent, alpha), stroke=parse_color(border, alpha), width=max(2.0, 4.5 * s))
    if hi:
        c.text(hi, cx + 6 * s, cy - 22 * s, size=36, color="#F7F9FC", role="hi_sans", bold=True, alpha=alpha)
    if en:
        c.text(en, cx + 6 * s, cy + 26 * s, size=25, color="#C8D2E3", role="en_sans", bold=False, alpha=alpha)


def twilight_title_card(
    c: Canvas,
    hi: str,
    en: str,
    t: float,
    t0: float = 0.4,
    t1: float = 4.2,
    bg: Color = "#191538",
    gold: Color = "#FFB703",
    rim: Color = "#8CE8FF",
) -> None:
    """Decorative gold-trimmed twilight display title card (Hindi Devanagari top, English below)."""
    if t < t0 or t > t1:
        return
    s = c.scale
    u = eo(seg(t, t0, t0 + 0.48))
    fade = 1.0 - seg(t, t1 - 0.30, t1)
    alpha = clamp(u * fade)
    if alpha <= 0.01:
        return
    cx, cy = c.w * 0.5, c.h * 0.34
    pw, ph = c.w * 0.58 * (0.65 + 0.35 * u), 174.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color(bg, 0.88 * alpha), stroke=parse_color(gold, alpha), width=max(2.0, 3.5 * s), radius=10.0 * s)
    c.rect(x0 + 10 * s, y0 + 10 * s, max(4.0, pw - 20 * s), ph - 20 * s, stroke=parse_color("#F4A261", 0.55 * alpha), width=1.6 * s, radius=6.0 * s)
    for dx in (-pw * 0.5, pw * 0.5):
        c.polygon([(cx + dx, cy - 12 * s), (cx + dx + 12 * s, cy), (cx + dx, cy + 12 * s), (cx + dx - 12 * s, cy)], fill=parse_color(gold, alpha))
    if u > 0.25:
        ta = clamp((u - 0.25) / 0.75) * fade
        c.text(hi, cx, cy - 30 * s, size=56, color="#FFD166", role="hi_sans", bold=True, alpha=ta, track_id="twilight_title_hi", shadow=(0, 0, 0, 180))
        c.text(en.upper(), cx, cy + 36 * s, size=30, color=rim, role="en_sans", bold=True, alpha=ta, track_id="twilight_title_en", shadow=(0, 0, 0, 160))


def twilight_subtitle_plate(
    c: Canvas,
    hi: str,
    en: str,
    alpha: float = 1.0,
    bg: Color = "#191538",
    accent: Color = "#FFB703",
    rim: Color = "#48E5FF",
) -> None:
    """Dark indigo bilingual subtitle plate anchored with a marigold gold left accent bar."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.885
    pw, ph = c.w * 0.82, 114.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color(bg, 0.92 * alpha), stroke=parse_color(rim, 0.55 * alpha), width=2.0 * s, radius=6.0 * s)
    c.rect(x0, y0, 18.0 * s, ph, fill=parse_color(accent, alpha), radius=3.0 * s)
    if hi:
        c.text(hi, cx + 6 * s, cy - 22 * s, size=36, color="#FFD166", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 160))
    if en:
        c.text(en, cx + 6 * s, cy + 26 * s, size=25, color="#F7F9FC", role="en_sans", bold=False, alpha=alpha, shadow=(0, 0, 0, 150))


def ink_inscription_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Boxless serif/ink inscription directly on blank rice paper with vermilion seal mark."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    c.rect(c.w * 0.14, cy - 22 * s, 16 * s, 16 * s, fill=parse_color("#B02E22", alpha))
    if hi:
        c.text(hi, cx, cy - 22 * s, size=36, color="#1D1A17", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=25, color="#3E372F", role="en_serif", bold=False, alpha=alpha, shadow=None)


def hide_placard_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Dark carved-hide placard with gold hairline and vermilion tell seal."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.885
    pw, ph = c.w * 0.80, 112.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#1A100A", 0.93 * alpha), stroke=parse_color("#C98A26", 0.85 * alpha), width=2.2 * s, radius=6.0 * s)
    c.rect(x0 + 6 * s, y0 + 6 * s, pw - 12 * s, ph - 12 * s, stroke=parse_color("#E2BD80", 0.35 * alpha), width=1.2 * s, radius=4.0 * s)
    c.rect(x0 + 18 * s, cy - 18 * s, 32 * s, 36 * s, fill=parse_color("#B8211A", alpha), stroke=parse_color("#E2BD80", 0.6 * alpha), width=1.4 * s, radius=3.0 * s)
    c.text("कथ", x0 + 34 * s, cy, size=18, color="#F3E2BF", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if hi:
        c.text(hi, cx + 14 * s, cy - 21 * s, size=36, color="#F3E2BF", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 170))
    if en:
        c.text(en, cx + 14 * s, cy + 25 * s, size=25, color="#E2BD80", role="en_serif", bold=False, alpha=alpha, shadow=(0, 0, 0, 150))


def washi_cartouche_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Cream washi woodblock cartouche slip with sumi key border and beni seal."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#F3E7C6", 0.96 * alpha), stroke=parse_color("#231F1C", alpha), width=2.8 * s, radius=4.0 * s)
    c.rect(x0 + 5 * s, y0 + 5 * s, pw - 10 * s, ph - 10 * s, stroke=parse_color("#231F1C", 0.55 * alpha), width=1.1 * s)
    c.rect(x0 + 18 * s, cy - 16 * s, 28 * s, 32 * s, fill=parse_color("#B8412F", alpha), radius=2.0 * s)
    if hi:
        c.text(hi, cx + 10 * s, cy - 20 * s, size=35, color="#231F1C", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 25 * s, size=24, color="#3A424D", role="en_serif", bold=False, alpha=alpha, shadow=None)


def papercut_banner_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Crimson paper-cut caption banner flecked with gold and cream cut typography."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.885
    pw, ph = c.w * 0.80, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#A8111F", 0.94 * alpha), stroke=parse_color("#D9A93F", 0.9 * alpha), width=2.4 * s, radius=4.0 * s)
    for k in range(8):
        gx = x0 + 26 * s + k * ((pw - 52 * s) / 7.0)
        gy = y0 + (12 * s if k % 2 == 0 else ph - 12 * s)
        c.polygon([(gx, gy - 5 * s), (gx + 5 * s, gy), (gx, gy + 5 * s), (gx - 5 * s, gy)], fill=parse_color("#D9A93F", 0.8 * alpha))
    if hi:
        c.text(hi, cx, cy - 20 * s, size=36, color="#FFF1D6", role="hi_sans", bold=True, alpha=alpha, shadow=(40, 4, 8, 170))
    if en:
        c.text(en, cx, cy + 26 * s, size=25, color="#FFE3AE", role="en_serif", bold=False, alpha=alpha, shadow=(40, 4, 8, 150))


def stone_course_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Carved stone string-course band with gilded lead rule."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.82, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#161519", 0.92 * alpha), stroke=parse_color("#706C64", 0.85 * alpha), width=2.5 * s)
    c.line(x0, y0 + 5 * s, x0 + pw, y0 + 5 * s, color=parse_color("#DC9A22", 0.7 * alpha), width=1.6 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#F3EADB", role="hi_serif", bold=True, alpha=alpha, shadow=(0, 0, 0, 170))
    if en:
        c.text(en, cx, cy + 25 * s, size=24, color="#FFBA5A", role="en_serif", bold=False, alpha=alpha, shadow=(0, 0, 0, 150))


def vellum_scroll_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Manuscript vellum speech scroll with gold border rules and brown iron-gall ink."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 - 12 * s, y0 + 8 * s, 14 * s, ph - 16 * s, fill=parse_color("#D8C7A0", alpha), stroke=parse_color("#5E4326", alpha), width=1.8 * s, radius=5.0 * s)
    c.rect(x0 + pw - 2 * s, y0 + 8 * s, 14 * s, ph - 16 * s, fill=parse_color("#D8C7A0", alpha), stroke=parse_color("#5E4326", alpha), width=1.8 * s, radius=5.0 * s)
    c.rect(x0, y0, pw, ph, fill=parse_color("#F4EBD3", 0.96 * alpha), stroke=parse_color("#C9962B", alpha), width=2.4 * s, radius=5.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#2C1F14", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 25 * s, size=24, color="#5A3921", role="en_serif", bold=False, alpha=alpha, shadow=None)


def silhouette_band_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Clean borderless Hindi+English subtitle resting on dark foreground silhouette band."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    c.rect(0, c.h * 0.79, c.w, c.h * 0.21, fill=parse_color("#060916", 0.84 * alpha))
    if hi:
        c.text(hi, cx, cy - 20 * s, size=36, color="#FFF4DC", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 170))
    if en:
        c.text(en, cx, cy + 26 * s, size=25, color="#FFC46A", role="en_serif", bold=False, alpha=alpha, shadow=(0, 0, 0, 150))


def paper_slip_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Warm torn book-paper slip with indigo crayon hairline."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#FAF5E8", 0.94 * alpha), stroke=parse_color("#2D3263", 0.85 * alpha), width=2.4 * s, radius=6.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#2D3263", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 25 * s, size=24, color="#49507A", role="en_serif", bold=False, alpha=alpha, shadow=None)


def halo_paper_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Boxless sepia pigment lettering over feathered warm paper wash halo."""
    if alpha <= 0.01 or (not hi and not en):
        return
    from .engines.watercolor_wash import soft_paper_halo_rect

    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    soft_paper_halo_rect(c, cx, cy, c.w * 0.72, 92.0 * s, alpha=0.82 * alpha, radius=24.0)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#2B2520", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 25 * s, size=24, color="#4E4237", role="en_serif", bold=False, alpha=alpha, shadow=None)


def knife_slab_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Thick palette-knife impasto slab with ochre highlight ridge."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.polygon([(x0 + 10 * s, y0), (x0 + pw + 6 * s, y0 + 2 * s), (x0 + pw - 8 * s, y0 + ph), (x0 - 6 * s, y0 + ph - 2 * s)], fill=parse_color("#1C2230", 0.94 * alpha), stroke=parse_color("#DCA064", 0.88 * alpha), width=2.8 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#F7DCA0", role="hi_serif", bold=True, alpha=alpha, shadow=(0, 0, 0, 180))
    if en:
        c.text(en, cx, cy + 25 * s, size=24, color="#E6E1D6", role="en_serif", bold=False, alpha=alpha, shadow=(0, 0, 0, 160))


def chalk_slate_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Dusty slate chalkboard caption tray with warm chalk dust rim."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0F1C15", 0.94 * alpha), stroke=parse_color("#D8DFD5", 0.62 * alpha), width=2.0 * s, radius=4.0 * s)
    c.line(x0 + 18 * s, y0 + ph - 8 * s, x0 + 92 * s, y0 + ph - 8 * s, color=parse_color("#E8883A", alpha), width=3.5 * s)
    if hi:
        c.text(hi, cx, cy - 21 * s, size=35, color="#F4F5EF", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#F3D66B", role="en_sans", bold=False, alpha=alpha, shadow=None)


def marker_tag_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Off-white dry-erase tag with signature orange/red marker bottom-left dash."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#FBFBF8", 0.94 * alpha), stroke=parse_color("#23262C", 0.72 * alpha), width=2.2 * s, radius=8.0 * s)
    c.line(x0 + 22 * s, y0 + ph - 10 * s, x0 + 104 * s, y0 + ph - 10 * s, color=parse_color("#D97757", alpha), width=4.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#1D1F24", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#2A5CB3", role="en_sans", bold=False, alpha=alpha, shadow=None)


def riso_slip_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Warm paper caption slip with misregistered Risograph teal & pink target ticks."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 4 * s, y0 + 3 * s, pw, ph, fill=parse_color("#F03874", 0.22 * alpha), radius=4.0 * s)
    c.rect(x0, y0, pw, ph, fill=parse_color("#F6F0E3", 0.96 * alpha), stroke=parse_color("#1D56B8", 0.9 * alpha), width=2.4 * s, radius=4.0 * s)
    c.circle(x0 + 28 * s, cy, 9 * s, stroke=parse_color("#F03874", alpha), width=2.0 * s)
    c.circle(x0 + 31 * s, cy + 2 * s, 9 * s, stroke=parse_color("#1D56B8", 0.8 * alpha), width=1.6 * s)
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=35, color="#192136", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 8 * s, cy + 24 * s, size=24, color="#A82452", role="en_sans", bold=False, alpha=alpha, shadow=None)


def halftone_strip_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Archival manila dossier tape strip with red case tab."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#EFE8D4", 0.96 * alpha), stroke=parse_color("#1A1918", 0.9 * alpha), width=2.4 * s)
    c.rect(x0, y0, 22 * s, ph, fill=parse_color("#C82824", alpha))
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=35, color="#1A1918", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 8 * s, cy + 25 * s, size=24, color="#4A4238", role="mono", bold=False, alpha=alpha, shadow=None)


def woodcut_carved_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Ink-black woodblock plank caption with carved cream rim and vermilion seal."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#120E0B", 0.95 * alpha), stroke=parse_color("#F1E6D0", 0.88 * alpha), width=2.8 * s)
    c.rect(x0 + 18 * s, cy - 16 * s, 26 * s, 32 * s, fill=parse_color("#B52B1D", alpha))
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=35, color="#F1E6D0", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 8 * s, cy + 25 * s, size=24, color="#DEC9A4", role="en_serif", bold=False, alpha=alpha, shadow=None)


def pop_comic_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """1960s Pop Art bright canary caption banner with heavy 4px black keyline shadow."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 8 * s, y0 + 8 * s, pw, ph, fill=parse_color("#111111", alpha))
    c.rect(x0, y0, pw, ph, fill=parse_color("#FFDA00", 0.98 * alpha), stroke=parse_color("#111111", alpha), width=max(2.5, 4.2 * s))
    c.rect(x0 + 10 * s, y0 + 10 * s, 18 * s, ph - 20 * s, fill=parse_color("#E62429", alpha), stroke=parse_color("#111111", alpha), width=1.8 * s)
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=35, color="#111111", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en.upper(), cx + 8 * s, cy + 25 * s, size=23, color="#005596", role="en_sans", bold=True, alpha=alpha, shadow=None)


def swiss_bar_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Zero-radius Swiss typographic grid bar with signal red square marker."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.82, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#F5F3EE", 0.97 * alpha), stroke=parse_color("#111111", alpha), width=2.0 * s)
    c.rect(x0, y0, 26 * s, ph, fill=parse_color("#E0241A", alpha))
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=35, color="#111111", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 8 * s, cy + 24 * s, size=24, color="#3A3A3A", role="en_sans", bold=False, alpha=alpha, shadow=None)


def spy_slash_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Cut-paper 4-ink 60s spy caption strip with angled silhouette tab."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.polygon([(x0 + 18 * s, y0), (x0 + pw, y0), (x0 + pw - 18 * s, y0 + ph), (x0, y0 + ph)], fill=parse_color("#111111", 0.96 * alpha), stroke=parse_color("#E05224", alpha), width=2.6 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#F3ECD8", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#E05224", role="en_sans", bold=True, alpha=alpha, shadow=None)


def deco_gilt_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Black lacquer Art Deco caption plate with symmetrical double champagne-gold rules."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0A0908", 0.95 * alpha), stroke=parse_color("#D9AF3D", alpha), width=2.4 * s)
    c.rect(x0 + 8 * s, y0 + 8 * s, pw - 16 * s, ph - 16 * s, stroke=parse_color("#D9AF3D", 0.55 * alpha), width=1.1 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#F8E9BE", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en.upper(), cx, cy + 24 * s, size=22, color="#D9AF3D", role="en_serif", bold=False, alpha=alpha, shadow=None)


def pictogram_card_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Clean rounded editorial pictogram caption card with warm yellow beacon dot."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#122442", 0.93 * alpha), stroke=parse_color("#F2C12E", 0.85 * alpha), width=2.4 * s, radius=16.0 * s)
    c.circle(x0 + 34 * s, cy, 10 * s, fill=parse_color("#F2C12E", alpha))
    if hi:
        c.text(hi, cx + 10 * s, cy - 20 * s, size=35, color="#FFFFFF", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 24 * s, size=24, color="#A8D0E6", role="en_sans", bold=False, alpha=alpha, shadow=None)


def bauhaus_grid_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Matte Bauhaus paper caption strip with primary circle+square geometric glyphs."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#F4F1EA", 0.96 * alpha), stroke=parse_color("#181A1D", 0.9 * alpha), width=2.2 * s)
    c.circle(x0 + 30 * s, cy - 12 * s, 9 * s, fill=parse_color("#1E8A5B", alpha))
    c.rect(x0 + 21 * s, cy + 4 * s, 18 * s, 18 * s, fill=parse_color("#2255A4", alpha))
    if hi:
        c.text(hi, cx + 12 * s, cy - 20 * s, size=35, color="#181A1D", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 12 * s, cy + 24 * s, size=24, color="#C87E16", role="en_sans", bold=True, alpha=alpha, shadow=None)


def silent_iris_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """1930s silent/early-sound intertitle plate inside the 4:3 frame with cream flourish border."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.66, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#12110E", 0.94 * alpha), stroke=parse_color("#EBE3CE", alpha), width=2.4 * s, radius=6.0 * s)
    c.rect(x0 + 7 * s, y0 + 7 * s, pw - 14 * s, ph - 14 * s, stroke=parse_color("#B8B09C", 0.55 * alpha), width=1.1 * s, radius=4.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#F3EBD8", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=23, color="#D5CCB6", role="en_serif", bold=False, alpha=alpha, shadow=None)


def anime_telop_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """80s OVA cel telop caption with subtle cyan/magenta broadcast rim."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 3 * s, y0, pw, ph, fill=parse_color("#181632", 0.86 * alpha), stroke=parse_color("#FF3C78", 0.55 * alpha), width=2.0 * s, radius=4.0 * s)
    c.rect(x0, y0, pw, ph, stroke=parse_color("#46E2FF", 0.75 * alpha), width=1.8 * s, radius=4.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=36, color="#FFE86E", role="hi_sans", bold=True, alpha=alpha, shadow=(10, 8, 28, 200))
    if en:
        c.text(en, cx, cy + 25 * s, size=24, color="#E9F2FF", role="en_sans", bold=False, alpha=alpha, shadow=(10, 8, 28, 180))


def portal_slime_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Thick purple-black sitcom caption box with neon lime portal pip."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.78, 110.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 6 * s, y0 + 6 * s, pw, ph, fill=parse_color("#160F24", alpha), radius=8.0 * s)
    c.rect(x0, y0, pw, ph, fill=parse_color("#24193B", 0.95 * alpha), stroke=parse_color("#160F24", alpha), width=4.0 * s, radius=8.0 * s)
    c.circle(x0 + 30 * s, cy, 11 * s, fill=parse_color("#7DF944", alpha), stroke=parse_color("#160F24", alpha), width=2.5 * s)
    if hi:
        c.text(hi, cx + 10 * s, cy - 20 * s, size=35, color="#F6FFE0", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 25 * s, size=24, color="#87FF65", role="en_sans", bold=True, alpha=alpha, shadow=None)


def upa_offreg_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """1950s UPA off-register print card: flat teal fill offset below charcoal broken line."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 6 * s, y0 + 6 * s, pw, ph, fill=parse_color("#8AD0C6", 0.92 * alpha), radius=4.0 * s)
    c.rect(x0, y0, pw, ph, fill=parse_color("#FAF3E0", 0.85 * alpha), stroke=parse_color("#211E1B", alpha), width=2.6 * s, radius=4.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#1F1D1B", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#C84B31", role="en_sans", bold=True, alpha=alpha, shadow=None)


def comic_caption_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Paper cutout comic narration box pinned with brass brads at corners."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 5 * s, y0 + 6 * s, pw, ph, fill=parse_color("#18130D", 0.35 * alpha))
    c.rect(x0, y0, pw, ph, fill=parse_color("#F7EDD2", 0.96 * alpha), stroke=parse_color("#241C14", alpha), width=2.8 * s)
    for bx, by in ((x0 + 16 * s, y0 + 16 * s), (x0 + pw - 16 * s, y0 + 16 * s)):
        c.circle(bx, by, 5.5 * s, fill=parse_color("#C89B3C", alpha), stroke=parse_color("#241C14", alpha), width=1.6 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#1D1710", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#5C442E", role="en_serif", bold=False, alpha=alpha, shadow=None)


def manga_gutter_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Pure paper & black G-pen manga narration box with single vermilion accent dot."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.78, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#F3F0E8", 0.97 * alpha), stroke=parse_color("#121212", alpha), width=3.2 * s)
    c.rect(x0 + 6 * s, y0 + 6 * s, pw - 12 * s, ph - 12 * s, stroke=parse_color("#121212", 0.75 * alpha), width=1.2 * s)
    c.circle(x0 + 26 * s, cy, 7.5 * s, fill=parse_color("#D62828", alpha))
    if hi:
        c.text(hi, cx + 6 * s, cy - 20 * s, size=35, color="#121212", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 6 * s, cy + 24 * s, size=24, color="#303030", role="en_sans", bold=False, alpha=alpha, shadow=None)


def rpg_dialogue_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """16-bit console RPG double-bordered royal-blue window with pixel corner studs."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.82, 112.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#14245C", 0.96 * alpha), stroke=parse_color("#F2F4F8", alpha), width=4.0 * s)
    c.rect(x0 + 8 * s, y0 + 8 * s, pw - 16 * s, ph - 16 * s, stroke=parse_color("#7FA2E0", 0.75 * alpha), width=2.0 * s)
    if hi:
        c.text(hi, cx, cy - 21 * s, size=34, color="#FFFFFF", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 220))
    if en:
        c.text(en, cx, cy + 24 * s, size=23, color="#FFE066", role="mono", bold=True, alpha=alpha, shadow=(0, 0, 0, 220))


def hd2d_parchment_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Warm diorama amber-trimmed dark slate ribbon for 2.5D Pixel Art."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#161114", 0.90 * alpha), stroke=parse_color("#D89D4A", 0.9 * alpha), width=2.4 * s, radius=4.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#FFF2D6", role="hi_serif", bold=True, alpha=alpha, shadow=(0, 0, 0, 190))
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#F2B968", role="en_serif", bold=False, alpha=alpha, shadow=(0, 0, 0, 170))


def gameshow_plate_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Flat-vector variety-show banner with 6px black ink line and hard 10px offset shadow."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.885
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0 + 9 * s, y0 + 9 * s, pw, ph, fill=parse_color("#16141A", alpha), radius=14.0 * s)
    c.rect(x0, y0, pw, ph, fill=parse_color("#FFF8E8", 0.98 * alpha), stroke=parse_color("#16141A", alpha), width=max(3.0, 5.5 * s), radius=14.0 * s)
    c.rect(x0 + 14 * s, y0 + 14 * s, 18 * s, ph - 28 * s, fill=parse_color("#FF3B5C", alpha), stroke=parse_color("#16141A", alpha), width=2.5 * s, radius=6.0 * s)
    if hi:
        c.text(hi, cx + 10 * s, cy - 20 * s, size=35, color="#16141A", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 24 * s, size=24, color="#1C6DD0", role="en_sans", bold=True, alpha=alpha, shadow=None)


def blueprint_titleblock_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Prussian cyanotype engineering sheet block with crisp white drafting lines."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0D2B54", 0.94 * alpha), stroke=parse_color("#EAF3FF", 0.92 * alpha), width=2.2 * s)
    c.line(x0 + 130 * s, y0, x0 + 130 * s, y0 + ph, color=parse_color("#90C2FF", 0.6 * alpha), width=1.4 * s)
    c.text("REV 04", x0 + 65 * s, cy, size=18, color="#90C2FF", role="mono", bold=True, alpha=alpha, shadow=None)
    if hi:
        c.text(hi, cx + 48 * s, cy - 20 * s, size=34, color="#FFFFFF", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en.upper(), cx + 48 * s, cy + 24 * s, size=22, color="#A8D4FF", role="mono", bold=False, alpha=alpha, shadow=None)


def cutaway_callout_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Archival white engineering paper strip with black ink line and single crimson rule."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#FAF7F0", 0.96 * alpha), stroke=parse_color("#18191C", alpha), width=2.2 * s)
    c.rect(x0, y0, 14 * s, ph, fill=parse_color("#D92626", alpha))
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=34, color="#18191C", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 8 * s, cy + 24 * s, size=23, color="#4A4E58", role="en_sans", bold=False, alpha=alpha, shadow=None)


def screencast_hud_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Frosted dark desktop window caption plate with classic traffic dots."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.78, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#141720", 0.92 * alpha), stroke=parse_color("#363E54", alpha), width=2.0 * s, radius=12.0 * s)
    for k, col in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
        c.circle(x0 + (26 + k * 20) * s, y0 + 20 * s, 5.5 * s, fill=parse_color(col, alpha))
    if hi:
        c.text(hi, cx + 18 * s, cy - 18 * s, size=34, color="#F3F6FC", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 18 * s, cy + 25 * s, size=23, color="#84D2FF", role="en_sans", bold=False, alpha=alpha, shadow=None)


def holo_reticle_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Deep holographic cyan reticle corner-bracket tray."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#04131E", 0.88 * alpha), stroke=parse_color("#19A8D6", 0.65 * alpha), width=1.6 * s)
    bl = 20.0 * s
    for bx, by, dx, dy in ((x0, y0, 1, 1), (x0 + pw, y0, -1, 1), (x0, y0 + ph, 1, -1), (x0 + pw, y0 + ph, -1, -1)):
        c.line(bx, by, bx + dx * bl, by, color=parse_color("#5EE8FF", alpha), width=3.0 * s)
        c.line(bx, by, bx, by + dy * bl, color=parse_color("#5EE8FF", alpha), width=3.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#E4FAFF", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en.upper(), cx, cy + 24 * s, size=22, color="#4FE2FF", role="mono", bold=False, alpha=alpha, shadow=None)


def sheet_formula_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Spreadsheet green formula bar plate with fx badge and cell grid hairline."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.82, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#FFFFFF", 0.97 * alpha), stroke=parse_color("#1D6F42", alpha), width=2.6 * s)
    c.rect(x0, y0, 72 * s, ph, fill=parse_color("#1D6F42", alpha))
    c.text("fx", x0 + 36 * s, cy, size=28, color="#FFFFFF", role="en_serif", bold=True, alpha=alpha, shadow=None)
    if hi:
        c.text(hi, cx + 28 * s, cy - 20 * s, size=34, color="#17211C", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 28 * s, cy + 24 * s, size=23, color="#1D6F42", role="mono", bold=True, alpha=alpha, shadow=None)


def onebit_fax_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Strict 1-bit two-ink caption box (#F2EDE0 paper & #111111 ink, zero grey or shadow)."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill="#F2EDE0", stroke="#111111", width=4.0 * s)
    c.rect(x0 + 8 * s, y0 + 8 * s, pw - 16 * s, ph - 16 * s, stroke="#111111", width=1.8 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#111111", role="hi_sans", bold=True, shadow=None)
    if en:
        c.text(en.upper(), cx, cy + 24 * s, size=22, color="#111111", role="mono", bold=True, shadow=None)


def crt_log_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """CRT ASCII monochrome amber LOG strip anchored inside curved glass bezel."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.885
    pw, ph = c.w * 0.84, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0B0703", 0.94 * alpha), stroke=parse_color("#FFB000", 0.72 * alpha), width=2.0 * s)
    c.rect(x0 + 12 * s, y0 + 14 * s, 68 * s, 32 * s, fill=parse_color("#FFB000", alpha))
    c.text("LOG", x0 + 46 * s, y0 + 30 * s, size=18, color="#090604", role="mono", bold=True, alpha=alpha, shadow=None)
    if hi:
        c.text(hi, cx + 36 * s, cy - 20 * s, size=34, color="#FFE8B0", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(f"> {en.upper()}", cx + 36 * s, cy + 24 * s, size=20, color="#FFB000", role="mono", bold=True, alpha=alpha, shadow=None)


def silent_intertitle_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """1920s silent silver-stock deco intertitle band centered inside 4:3 aperture."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.88
    pw, ph = c.w * 0.68, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0A0908", 0.94 * alpha), stroke=parse_color("#EDE7D6", 0.88 * alpha), width=2.4 * s)
    c.rect(x0 + 8 * s, y0 + 8 * s, pw - 16 * s, ph - 16 * s, stroke=parse_color("#C9BFAB", 0.60 * alpha), width=1.2 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=33, color="#F3EFE4", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=22, color="#D8CEB8", role="en_serif", bold=False, alpha=alpha, shadow=None)


def vhs_cea608_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """1990s CEA-608 solid black closed-caption row box inside 4:3 VHS frame."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.875
    pw = c.w * 0.70
    if hi:
        c.rect(cx - pw * 0.5, cy - 46 * s, pw, 44 * s, fill=parse_color("#000000", 0.96 * alpha))
        c.text(hi, cx, cy - 24 * s, size=32, color="#FFFFFF", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.rect(cx - pw * 0.5, cy + 2 * s, pw, 36 * s, fill=parse_color("#000000", 0.96 * alpha))
        c.text(en.upper(), cx, cy + 20 * s, size=20, color="#F0F0F0", role="mono", bold=True, alpha=alpha, shadow=None)


def scratch_cut_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Direct animation unboxed cream caption cut directly into warm black emulsion."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    c.rect(c.w * 0.08, cy - 52 * s, c.w * 0.84, 102 * s, fill=parse_color("#050403", 0.82 * alpha), radius=8.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#FFF4DC", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=22, color="#D8CCB4", role="en_sans", bold=False, alpha=alpha, shadow=None)


def double_exp_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Quiet borderless editorial serif over soft gradient scrim for monochrome double exposure."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.895
    c.rect(0, c.h * 0.81, c.w, c.h * 0.19, fill=parse_color("#08090B", 0.62 * alpha))
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#F5E6CC", role="hi_serif", bold=True, alpha=alpha)
    if en:
        c.text(en, cx, cy + 24 * s, size=23, color="#D8D2C6", role="en_serif", bold=False, alpha=alpha)


def pcb_silkscreen_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """FR-4 solder-mask green plate with bevelled copper trace rim and ENIG gold pin-1 square."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#05190F", 0.94 * alpha), stroke=parse_color("#4AA977", 0.90 * alpha), width=2.4 * s)
    c.rect(x0 + 14 * s, y0 + 14 * s, 16 * s, 16 * s, fill=parse_color("#D9B25B", alpha))
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=34, color="#F2EEE1", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en.upper(), cx + 8 * s, cy + 24 * s, size=21, color="#A8E6B8", role="mono", bold=True, alpha=alpha, shadow=None)


def firefly_night_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """No-box warm firefly night scrim with amber-cream type."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.895
    c.rect(0, c.h * 0.81, c.w, c.h * 0.19, fill=parse_color("#050708", 0.72 * alpha))
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#F5ECC6", role="hi_sans", bold=True, alpha=alpha)
    if en:
        c.text(en, cx, cy + 24 * s, size=23, color="#D8E0BA", role="en_serif", bold=False, alpha=alpha)


def flow_chart_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Engraved sea-chart warm paper foot wash (#ECE0C4) with blue-black serif ink."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.78, 102.0 * s
    c.rect(cx - pw * 0.5, cy - ph * 0.5, pw, ph, fill=parse_color("#ECE0C4", 0.90 * alpha), radius=18.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#262C38", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=23, color="#3E525C", role="en_serif", bold=False, alpha=alpha, shadow=None)


def scope_phosphor_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """P31 green phosphor oscilloscope scrim with thin vertical beam bar."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.80, 104.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#010402", 0.90 * alpha))
    c.rect(x0 + 8 * s, y0 + 10 * s, 6 * s, ph - 20 * s, fill=parse_color("#4DFF88", alpha))
    if hi:
        c.text(hi, cx + 8 * s, cy - 20 * s, size=34, color="#E6FFEC", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 8 * s, cy + 24 * s, size=22, color="#8DFFB0", role="mono", bold=False, alpha=alpha, shadow=None)


def neon_rain_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Dark rainy asphalt fascia plate with turquoise & rose neon edge caps."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.78, 104.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0A101C", 0.90 * alpha), stroke=parse_color("#1FF2D9", 0.82 * alpha), width=2.4 * s, radius=10.0 * s)
    c.circle(x0 + 22 * s, cy, 6 * s, fill=parse_color("#FF3D9E", alpha))
    c.circle(x0 + pw - 22 * s, cy, 6 * s, fill=parse_color("#FF3D9E", alpha))
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#F4FCFF", role="hi_sans", bold=True, alpha=alpha)
    if en:
        c.text(en.upper(), cx, cy + 24 * s, size=21, color="#8EF9EE", role="mono", bold=True, alpha=alpha)


def brick_pill_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Dark rounded toy pill with a glossy yellow 2x1 brick icon on the left."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.78, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#12141A", 0.86 * alpha), stroke=parse_color("#343946", alpha), width=2.0 * s, radius=24.0 * s)
    # 2x1 yellow brick icon with two top studs
    bx, by = x0 + 24 * s, cy - 12 * s
    c.rect(bx, by, 44 * s, 26 * s, fill=parse_color("#F2CD37", alpha), stroke=parse_color("#1B2A34", alpha), width=1.6 * s, radius=3.0 * s)
    c.rect(bx + 7 * s, by - 5 * s, 11 * s, 5 * s, fill=parse_color("#F2CD37", alpha), stroke=parse_color("#1B2A34", alpha), width=1.2 * s)
    c.rect(bx + 26 * s, by - 5 * s, 11 * s, 5 * s, fill=parse_color("#F2CD37", alpha), stroke=parse_color("#1B2A34", alpha), width=1.2 * s)
    if hi:
        c.text(hi, cx + 18 * s, cy - 20 * s, size=34, color="#FFFFFF", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 18 * s, cy + 24 * s, size=23, color="#F2CD37", role="en_sans", bold=False, alpha=alpha, shadow=None)


def popup_cream_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Warm cream picture-book type with thick #3A2A24 dark-brown ink shadow over desk bottom edge."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    c.rect(0, c.h * 0.80, c.w, c.h * 0.20, fill=parse_color("#2C1F17", 0.52 * alpha))
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#FFFAF0", role="hi_sans", bold=True, alpha=alpha, shadow=(58, 42, 36, 235))
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#F3E5CE", role="en_sans", bold=False, alpha=alpha, shadow=(58, 42, 36, 220))


def roadsign_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Highway green #0F5E3C rounded sign plate with inset white keyline and signal dot."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 108.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0F5E3C", 0.94 * alpha), stroke=parse_color("#F4F8F5", alpha), width=2.4 * s, radius=14.0 * s)
    c.rect(x0 + 6 * s, y0 + 6 * s, pw - 12 * s, ph - 12 * s, stroke=parse_color("#D8EFE2", 0.55 * alpha), width=1.1 * s, radius=10.0 * s)
    c.circle(x0 + 34 * s, cy, 8 * s, fill=parse_color("#34D399", alpha), stroke=parse_color("#093522", alpha), width=2 * s)
    if hi:
        c.text(hi, cx + 10 * s, cy - 20 * s, size=34, color="#FFFFFF", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 24 * s, size=23, color="#D4F5E2", role="en_sans", bold=False, alpha=alpha, shadow=None)


def lowpoly_float_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Boxless warm-white type with navy drop shadow and isometric pastel hex badge."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    c.rect(0, c.h * 0.81, c.w, c.h * 0.19, fill=parse_color("#12163A", 0.48 * alpha))
    hx, hy = c.w * 0.14, cy
    pts = [(hx + 16 * s * math.cos(math.radians(a)), hy + 12 * s * math.sin(math.radians(a))) for a in (-90, -30, 30, 90, 150, 210)]
    c.polygon(pts, fill=parse_color("#93C96C", alpha), stroke=parse_color("#FFFFFF", alpha), width=1.6 * s)
    if hi:
        c.text(hi, cx + 12 * s, cy - 20 * s, size=35, color="#FFFDF8", role="hi_sans", bold=True, alpha=alpha, shadow=(18, 22, 58, 210))
    if en:
        c.text(en, cx + 12 * s, cy + 24 * s, size=23, color="#DFE9F8", role="en_sans", bold=False, alpha=alpha, shadow=(18, 22, 58, 200))


def frosted_slab_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Glass-product frosted acrylic rounded bar with cool rim and cyan-to-violet top hairline."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.78, 104.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#282F38", 0.72 * alpha), stroke=parse_color("#D8E2EC", 0.65 * alpha), width=1.6 * s, radius=28.0 * s)
    c.line(x0 + 36 * s, y0 + 2 * s, cx, y0 + 2 * s, color=parse_color("#62DCFF", alpha), width=2.5 * s)
    c.line(cx, y0 + 2 * s, x0 + pw - 36 * s, y0 + 2 * s, color=parse_color("#A98BFF", alpha), width=2.5 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#F4F8FB", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=22, color="#B9C8D8", role="en_sans", bold=False, alpha=alpha, shadow=None)


def memphis_marks_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Warm white #FFFCF6 below-frame typography crowned by yellow dot, pink triangle, blue zigzag."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    ink = "#25214A"
    # Three fixed signature Memphis marks above the centred lines
    my = c.h * 0.79
    c.circle(cx - 56 * s, my, 8.5 * s, fill="#FFD234", stroke=ink, width=2.0 * s)
    c.polygon([(cx, my - 9 * s), (cx + 10 * s, my + 8 * s), (cx - 10 * s, my + 8 * s)], fill="#FF7EB3", stroke=ink, width=2.0 * s)
    c.polyline([(cx + 42 * s, my + 5 * s), (cx + 50 * s, my - 5 * s), (cx + 58 * s, my + 5 * s), (cx + 66 * s, my - 5 * s)], color="#2F5BFF", width=3.4 * s)
    if hi:
        c.text(hi, cx, cy - 16 * s, size=33, color=ink, role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 26 * s, size=22, color="#585478", role="en_sans", bold=False, alpha=alpha, shadow=None)


def iso_floor_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Warm cream architectural paper band with crisp #2A2E29 ink serif text."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.82, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#F1E8D8", 0.94 * alpha), stroke=parse_color("#2A2E29", 0.45 * alpha), width=1.6 * s, radius=6.0 * s)
    if hi:
        c.text(hi, cx, cy - 20 * s, size=34, color="#2A2E29", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=23, color="#555A52", role="en_serif", bold=False, alpha=alpha, shadow=None)


def crayon_blankpaper_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Unboxed blank cotton paper patch (#F4EFE3) with indigo #2C2F6B handwritten ink — zero box or border."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.895
    c.rect(0, c.h * 0.80, c.w, c.h * 0.20, fill=parse_color("#F4EFE3", 0.90 * alpha))
    if hi:
        c.text(hi, cx, cy - 20 * s, size=35, color="#2C2F6B", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=24, color="#494D8A", role="en_sans", bold=False, alpha=alpha, shadow=None)


def caption_news_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Sound-off social news huge left-aligned ivory typography with honey-yellow keyword accent bar."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    c.rect(0, c.h * 0.78, c.w, c.h * 0.22, fill=parse_color("#0E0E0C", 0.80 * alpha))
    c.rect(48 * s, c.h * 0.825, 10 * s, 94 * s, fill=parse_color("#FFC21A", alpha))
    if hi:
        c.text(hi, c.w * 0.50, c.h * 0.865, size=37, color="#F7F5EF", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 220))
    if en:
        c.text(en, c.w * 0.50, c.h * 0.922, size=24, color="#FFC21A", role="en_sans", bold=False, alpha=alpha, shadow=(0, 0, 0, 200))


def newsreel_gate_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """1920s projected gate bottom warm-silver cream strip constrained cleanly inside 1.37:1 gate."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    gw = c.h * 1.37
    gx = (c.w - gw) * 0.5
    c.rect(gx + 10 * s, c.h * 0.80, gw - 20 * s, c.h * 0.19, fill=parse_color("#0A0908", 0.90 * alpha), stroke=parse_color("#D6CFC0", 0.55 * alpha), width=1.5 * s, radius=10 * s)
    if hi:
        c.text(hi, c.w * 0.5, c.h * 0.862, size=32, color="#F3EEE4", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 220))
    if en:
        c.text(en.upper(), c.w * 0.5, c.h * 0.922, size=21, color="#D6CFC0", role="en_sans", bold=False, alpha=alpha, shadow=(0, 0, 0, 200))


def countdown_transcript_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Live countdown broadcast transcript panel with pulsing speaking light and #FF5B1F narrator rim."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.84, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#06080A", 0.92 * alpha), stroke=parse_color("#2E3238", alpha), width=1.6 * s)
    c.rect(x0, y0, 6 * s, ph, fill=parse_color("#FF5B1F", alpha))
    c.circle(x0 + 26 * s, y0 + 22 * s, 5.5 * s, fill=parse_color("#FF3B30", alpha))
    if hi:
        c.text(hi, cx + 10 * s, cy - 18 * s, size=33, color="#F2F5F7", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 22 * s, size=22, color="#9BA6AC", role="mono", bold=False, alpha=alpha, shadow=None)


def symphony_sodium_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Boxless 35mm release-print warm #EDE8DF lettering with thin #D9772F sodium underline."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    c.rect(0, c.h * 0.80, c.w, c.h * 0.18, fill=parse_color("#000000", 0.55 * alpha))
    c.line(c.w * 0.12, c.h * 0.83, c.w * 0.28, c.h * 0.83, color=parse_color("#D9772F", alpha), width=2.5 * s)
    if hi:
        c.text(hi, c.w * 0.50, c.h * 0.875, size=33, color="#EDE8DF", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 210))
    if en:
        c.text(en.upper(), c.w * 0.50, c.h * 0.930, size=20, color="#B0AAA0", role="en_sans", bold=False, alpha=alpha, shadow=(0, 0, 0, 200))


def forensic_audit_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Cold dark #0B0C0E investigation strip with single #FF4A2E red accent tick and sharp hairlines."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.84, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#141619", 0.94 * alpha), stroke=parse_color("#2E3238", alpha), width=1.4 * s)
    c.rect(x0 + 12 * s, y0 + 14 * s, 6 * s, ph - 28 * s, fill=parse_color("#FF4A2E", alpha))
    if hi:
        c.text(hi, cx + 6 * s, cy - 18 * s, size=33, color="#ECEAE4", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 6 * s, cy + 23 * s, size=22, color="#8B9097", role="en_sans", bold=False, alpha=alpha, shadow=None)


def constructivist_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Soviet constructivist ink #141210 bar with #D52B1E red rivet square and warm #EDE4D0 paper text."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.89
    pw, ph = c.w * 0.82, 106.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#141210", 0.95 * alpha), stroke=parse_color("#EDE4D0", 0.7 * alpha), width=2.0 * s)
    c.rect(x0 + 14 * s, cy - 10 * s, 20 * s, 20 * s, fill=parse_color("#D52B1E", alpha))
    if hi:
        c.text(hi, cx + 10 * s, cy - 20 * s, size=34, color="#EDE4D0", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en.upper(), cx + 10 * s, cy + 24 * s, size=22, color="#D52B1E", role="en_sans", bold=True, alpha=alpha, shadow=None)


def telestrator_bar_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Broadcast pundit dark bar anchored left of score bug with fluorescent #FFD400 left border."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    x0, y0, pw, ph = 36 * s, c.h * 0.825, c.w * 0.71, 104.0 * s
    c.rect(x0, y0, pw, ph, fill=parse_color("#080C0E", 0.90 * alpha))
    c.rect(x0, y0, 7 * s, ph, fill=parse_color("#FFD400", alpha))
    cx, cy = x0 + pw * 0.5 + 4 * s, y0 + ph * 0.5
    if hi:
        c.text(hi, cx, cy - 19 * s, size=30, color="#F4F1E8", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 22 * s, size=21, color="#FFD400", role="en_sans", bold=True, alpha=alpha, shadow=None)


def news_package_strap_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Broadcast newsroom persistent lower-third paper strap + accent lemon category tab + ink end block."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    tx, ty = 58 * s, c.h * 0.818
    c.rect(tx, ty - 28 * s, 210 * s, 28 * s, fill=parse_color("#F2CF1D", alpha))
    c.text("BULLETIN DESK", tx + 105 * s, ty - 14 * s, size=14, color="#121417", role="en_sans", bold=True, alpha=alpha, shadow=None, pass_check=True)
    pw, ph = c.w * 0.73, 96.0 * s
    c.rect(tx, ty, pw, ph, fill=parse_color("#F4F1E8", 0.97 * alpha), stroke=parse_color("#121417", alpha), width=2.0 * s)
    c.rect(tx + pw, ty, 64 * s, ph, fill=parse_color("#121417", alpha))
    c.rect(tx + pw + 12 * s, ty + 20 * s, 40 * s, 14 * s, fill=parse_color("#F2CF1D", alpha))
    cx = tx + pw * 0.5
    if hi:
        c.text(hi, cx, ty + 30 * s, size=31, color="#121417", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, ty + 70 * s, size=21, color="#6E5A1E", role="en_sans", bold=True, alpha=alpha, shadow=None)


def satellite_plate_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Dark analyst plate #070B0E with #FFBE55 amber vertical rule."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.82, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#070B0E", 0.90 * alpha), stroke=parse_color("#354046", alpha), width=1.4 * s)
    c.rect(x0 + 10 * s, y0 + 14 * s, 5 * s, ph - 28 * s, fill=parse_color("#FFBE55", alpha))
    if hi:
        c.text(hi, cx + 6 * s, cy - 19 * s, size=33, color="#EDF2F4", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 6 * s, cy + 23 * s, size=22, color="#FFBE55", role="mono", bold=False, alpha=alpha, shadow=None)


def briefing_tape_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Physical briefing whiteboard strip anchored to wall bezel with crisp black marker ink."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.888
    pw, ph = c.w * 0.80, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#FAF8F2", 0.95 * alpha), stroke=parse_color("#20242A", 0.85 * alpha), width=2.0 * s, radius=6 * s)
    c.circle(x0 + 24 * s, cy, 7 * s, fill=parse_color("#D62828", alpha))
    if hi:
        c.text(hi, cx + 8 * s, cy - 19 * s, size=33, color="#191C20", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 8 * s, cy + 23 * s, size=22, color="#1E52A8", role="en_sans", bold=True, alpha=alpha, shadow=None)


def lidar_mono_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Near-black #05080A airborne survey plate with cool #D4FFF0 scan-plane rim."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.82, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#05080A", 0.92 * alpha), stroke=parse_color("#D4FFF0", 0.55 * alpha), width=1.6 * s)
    if hi:
        c.text(hi, cx, cy - 19 * s, size=33, color="#F1F8F5", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 23 * s, size=21, color="#D4FFF0", role="mono", bold=False, alpha=alpha, shadow=None)


def microscope_slide_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Graphite optics console plate with bright mint reticle bar."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.80, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#181B22", 0.92 * alpha), stroke=parse_color("#26C281", 0.72 * alpha), width=1.8 * s, radius=10 * s)
    if hi:
        c.text(hi, cx, cy - 19 * s, size=33, color="#F6F9FC", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 23 * s, size=22, color="#8DEBC4", role="mono", bold=False, alpha=alpha, shadow=None)


def lighttable_orange_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Dark plate with #FF5A1F 3px signal edge on Archive Light Table."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.82, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0E0F11", 0.84 * alpha), stroke=parse_color("#2C3036", alpha), width=1.2 * s)
    c.rect(x0, y0, 4 * s, ph, fill=parse_color("#FF5A1F", alpha))
    if hi:
        c.text(hi, cx + 6 * s, cy - 19 * s, size=33, color="#F7F9FB", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 6 * s, cy + 23 * s, size=22, color="#D8DFE5", role="mono", bold=False, alpha=alpha, shadow=None)


def xray_operator_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Checkpoint operator log plate bottom-left style anchored cleanly with thin white bar."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.84, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#09111D", 0.94 * alpha), stroke=parse_color("#283C5A", alpha), width=1.6 * s)
    c.rect(x0 + 10 * s, y0 + 14 * s, 5 * s, ph - 28 * s, fill=parse_color("#E4EEFA", alpha))
    if hi:
        c.text(hi, cx + 6 * s, cy - 19 * s, size=34, color="#F2F7FC", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 6 * s, cy + 23 * s, size=22, color="#9BB6D4", role="mono", bold=False, alpha=alpha, shadow=None)


def radar_echo_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Cold radar documentary subtitle joined by 1px #B3DBFF vertical echo hairline."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    c.rect(0, c.h * 0.80, c.w, c.h * 0.20, fill=parse_color("#040608", 0.78 * alpha))
    c.line(c.w * 0.08, c.h * 0.835, c.w * 0.08, c.h * 0.945, color=parse_color("#B3DBFF", alpha), width=2.0 * s)
    if hi:
        c.text(hi, cx, cy - 19 * s, size=34, color="#EEF2F6", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 23 * s, size=22, color="#C4CED8", role="en_sans", bold=False, alpha=alpha, shadow=None)


def thermal_scale_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Radiometric thermal console caption with crisp dark halo and subtle iron strip."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.82, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#090612", 0.90 * alpha), stroke=parse_color("#4D0894", 0.8 * alpha), width=1.8 * s)
    c.rect(x0 + 12 * s, y0 + 14 * s, 8 * s, ph - 28 * s, fill=parse_color("#FA7812", alpha))
    if hi:
        c.text(hi, cx + 6 * s, cy - 19 * s, size=33, color="#FFFADB", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 6 * s, cy + 23 * s, size=22, color="#FFBF21", role="mono", bold=False, alpha=alpha, shadow=None)


def dataviz_caption_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Cream editorial figure caption left-aligned feel with crisp hairline rule above."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    c.rect(0, c.h * 0.80, c.w, c.h * 0.20, fill=parse_color("#F7F2E7", 0.94 * alpha))
    c.line(c.w * 0.08, c.h * 0.812, c.w * 0.92, c.h * 0.812, color=parse_color("#1D4E89", alpha), width=2.0 * s)
    if hi:
        c.text(hi, cx, cy - 18 * s, size=33, color="#1D1B18", role="hi_serif", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 24 * s, size=22, color="#524C44", role="en_serif", bold=False, alpha=alpha, shadow=None)


def whitemodel_scrim_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """No-box soft dark gallery scrim centered cleanly beneath white model plinth."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    c.rect(0, c.h * 0.80, c.w, c.h * 0.20, fill=parse_color("#07080B", 0.72 * alpha))
    if hi:
        c.text(hi, cx, cy - 19 * s, size=34, color="#F3F3F1", role="hi_sans", bold=True, alpha=alpha, shadow=(0, 0, 0, 200))
    if en:
        c.text(en, cx, cy + 23 * s, size=23, color="#B8C0CC", role="en_sans", bold=False, alpha=alpha, shadow=(0, 0, 0, 200))


def dataphys_paper_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Studio paper plate fading right on warm greige table with 2px ink rule."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.80, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#EDE7DD", 0.92 * alpha), radius=8 * s)
    c.rect(x0, y0 + 12 * s, 3 * s, ph - 24 * s, fill=parse_color("#1C1D20", alpha))
    if hi:
        c.text(hi, cx, cy - 19 * s, size=34, color="#1C1D20", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx, cy + 23 * s, size=22, color="#4A4740", role="en_sans", bold=False, alpha=alpha, shadow=None)


def transit_enamel_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Dark enamel metro plate with accent #E3002B roundel dot."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.80, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#1B1C1E", 0.94 * alpha), stroke=parse_color("#E3002B", alpha), width=2.0 * s, radius=12 * s)
    c.circle(x0 + 28 * s, cy, 10 * s, fill=parse_color("#FFFFFF", alpha), stroke=parse_color("#E3002B", alpha), width=4.0 * s)
    if hi:
        c.text(hi, cx + 10 * s, cy - 19 * s, size=33, color="#F2EEE5", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 23 * s, size=22, color="#D6D1C6", role="en_sans", bold=False, alpha=alpha, shadow=None)


def map3d_legend_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Map legend shelf on deep bathymetry ground with #FFA63D vertical amber bar."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.82, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#0A1620", 0.90 * alpha), stroke=parse_color("#1F5A5C", alpha), width=1.6 * s)
    c.rect(x0 + 10 * s, y0 + 12 * s, 6 * s, ph - 24 * s, fill=parse_color("#FFA63D", alpha))
    if hi:
        c.text(hi, cx + 6 * s, cy - 19 * s, size=33, color="#F6EEE0", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 6 * s, cy + 23 * s, size=22, color="#BCDBE6", role="en_sans", bold=False, alpha=alpha, shadow=None)


def pip_lab_sub(c: Canvas, hi: str, en: str, alpha: float = 1.0) -> None:
    """Warm paper lab plate #ECE6DA at 86% with deep #262A3B ink and #4FBF8F mint pip dot."""
    if alpha <= 0.01 or (not hi and not en):
        return
    s = c.scale
    cx, cy = c.w * 0.5, c.h * 0.892
    pw, ph = c.w * 0.80, 102.0 * s
    x0, y0 = cx - pw * 0.5, cy - ph * 0.5
    c.rect(x0, y0, pw, ph, fill=parse_color("#ECE6DA", 0.92 * alpha), stroke=parse_color("#C4BFB6", alpha), width=2.0 * s, radius=18 * s)
    c.circle(x0 + 28 * s, cy, 10 * s, fill=parse_color("#4FBF8F", alpha), stroke=parse_color("#262A3B", alpha), width=2.0 * s)
    if hi:
        c.text(hi, cx + 10 * s, cy - 19 * s, size=34, color="#262A3B", role="hi_sans", bold=True, alpha=alpha, shadow=None)
    if en:
        c.text(en, cx + 10 * s, cy + 23 * s, size=22, color="#4A4E60", role="en_sans", bold=False, alpha=alpha, shadow=None)


_SUB_DISPATCH = {
    "ink-wash": ink_inscription_sub,
    "shadow-puppet": hide_placard_sub,
    "ukiyoe": washi_cartouche_sub,
    "papercut-red": papercut_banner_sub,
    "paper-lantern": silhouette_band_sub,
    "stained-glass": stone_course_sub,
    "gilded-illumination": vellum_scroll_sub,
    # Batch 2: Painting & Sketch
    "crayon-book": paper_slip_sub,
    "watercolor": halo_paper_sub,
    "impasto": knife_slab_sub,
    "urban-sketch": halo_paper_sub,
    "colored-pencil": paper_slip_sub,
    "one-line": halo_paper_sub,
    "whiteboard": marker_tag_sub,
    "chalkboard": chalk_slate_sub,
    "sketchnote": paper_slip_sub,
    "stick-explainer": marker_tag_sub,
    "ipad-sketch": paper_slip_sub,
    "marker-paper": marker_tag_sub,
    # Batch 3: Print & Graphic Type
    "risograph": riso_slip_sub,
    "halftone-dossier": halftone_strip_sub,
    "woodcut": woodcut_carved_sub,
    "engraving": vellum_scroll_sub,
    "silkscreen-poster": washi_cartouche_sub,
    "printed-long-take": woodcut_carved_sub,
    "pop-art": pop_comic_sub,
    "vintage-collage": halftone_strip_sub,
    "swiss-motion": swiss_bar_sub,
    "spy-titles": spy_slash_sub,
    "art-deco": deco_gilt_sub,
    "pictogram-motion": pictogram_card_sub,
    "bauhaus-shapes": bauhaus_grid_sub,
    "flat-space-explainer": pictogram_card_sub,
    "text-flash-cuts": spy_slash_sub,
    "silhouette-rhythm": silhouette_band_sub,
    # Batch 4: Cartoons & Games
    "rubber-hose": silent_iris_sub,
    "cel-anime-80s": anime_telop_sub,
    "scifi-toon": portal_slime_sub,
    "midcentury-toon": upa_offreg_sub,
    "comic-history": comic_caption_sub,
    "manga-panels": manga_gutter_sub,
    "pixel-rpg": rpg_dialogue_sub,
    "hd-2d": hd2d_parchment_sub,
    "microgame": pop_comic_sub,
    "game-show": gameshow_plate_sub,
    # Batch 5: Line Diagrams & Screens
    "blueprint": blueprint_titleblock_sub,
    "iso-infographic": pictogram_card_sub,
    "teardown": blueprint_titleblock_sub,
    "hardcore-info": cutaway_callout_sub,
    "precise-mechanism": cutaway_callout_sub,
    "instruction-manual": cutaway_callout_sub,
    "pen-plotter": halo_paper_sub,
    "assembly-line-diagram": paper_slip_sub,
    "dark-keynote": holo_reticle_sub,
    "living-screencast": screencast_hud_sub,
    "hologram-hud": holo_reticle_sub,
    "desktop-flythrough": screencast_hud_sub,
    "spreadsheet": sheet_formula_sub,
    "one-bit-dither": onebit_fax_sub,
    # Batch 6: Film, Tape & Light
    "ascii-crt": crt_log_sub,
    "silent-film": silent_intertitle_sub,
    "backrooms": vhs_cea608_sub,
    "scratch-film": scratch_cut_sub,
    "double-exposure": double_exp_sub,
    "circuit-board": pcb_silkscreen_sub,
    "firefly-pointillism": firefly_night_sub,
    "flow-field": flow_chart_sub,
    "oscilloscope-math": scope_phosphor_sub,
    "neon-tubes": neon_rain_sub,
    # Batch 7: 3D & Miniature
    "brick-toy": brick_pill_sub,
    "paper-popup": popup_cream_sub,
    "tilt-shift": roadsign_sub,
    "lowpoly-island": lowpoly_float_sub,
    "glass-product": frosted_slab_sub,
    "memphis-diorama": memphis_marks_sub,
    "isometric-picture-book": iso_floor_sub,
    "crayon-world": crayon_blankpaper_sub,
    # Batch 8: Edit & Documentary
    "caption-news": caption_news_sub,
    "newsreel": newsreel_gate_sub,
    "countdown": countdown_transcript_sub,
    "city-symphony": symphony_sodium_sub,
    "visual-investigation": forensic_audit_sub,
    "kino-montage": constructivist_sub,
    "telestrator": telestrator_bar_sub,
    "news-package": news_package_strap_sub,
    # Batch 9: Instruments & Data Maps
    "satellite-briefing": satellite_plate_sub,
    "briefing-board": briefing_tape_sub,
    "lidar-survey": lidar_mono_sub,
    "microscope": microscope_slide_sub,
    "archive-lighttable": lighttable_orange_sub,
    "security-xray": xray_operator_sub,
    "dark-documentary": radar_echo_sub,
    "thermal-camera": thermal_scale_sub,
    "dataviz": dataviz_caption_sub,
    "white-model": whitemodel_scrim_sub,
    "data-physical": dataphys_paper_sub,
    "transit-map": transit_enamel_sub,
    "map-explainer": map3d_legend_sub,
    "pip-simulation": pip_lab_sub,
}


def draw_caption(c: Canvas, slug: str, hi: str, en: str, bg: Color = "#0a0908", border: Color = "#c9a24b", alpha: float = 1.0) -> None:
    fn = _SUB_DISPATCH.get(slug)
    if fn is not None:
        fn(c, hi, en, alpha=alpha)
    else:
        subtitle_plate(c, hi, en, alpha=alpha, bg=bg, border=border)




