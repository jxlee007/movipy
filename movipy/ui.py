"""Kinetic typography, bilingual Hindi+English subtitle plates, badges, dials, and end cards."""
from __future__ import annotations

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


