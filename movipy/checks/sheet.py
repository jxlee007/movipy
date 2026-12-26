"""Contact sheet & storyboard helpers for multi-frame inspection and clean keyframe slicing."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any


def make_sheet(paths: list[str], out_path: str, cols: int = 4, cell_w: int = 480) -> tuple[int, int]:
    from PIL import Image, ImageDraw

    if not paths:
        raise ValueError("No images passed to make_sheet")
    im0 = Image.open(paths[0])
    cell_h = max(1, cell_w * im0.height // max(1, im0.width))
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w, rows * (cell_h + 22)), (20, 20, 24))
    draw = ImageDraw.Draw(sheet)
    for k, p in enumerate(paths):
        im = Image.open(p).convert("RGB").resize((cell_w, cell_h))
        x, y = (k % cols) * cell_w, (k // cols) * (cell_h + 22)
        sheet.paste(im, (x, y + 22))
        draw.text((x + 6, y + 5), p.split("/")[-1], fill=(230, 230, 230))
    sheet.save(out_path, quality=88)
    return sheet.size


def compute_slice_boxes(
    count: int,
    cols: int = 3,
    cell_w: int = 640,
    cell_h: int = 360,
    footer_h: int = 118,
    gutter: int = 0,
) -> list[tuple[int, int, int, int]]:
    """Return (x0, y0, x1, y1) crop boxes for ONLY the unannotated 16:9 image cells.

    Metadata footers (``footer_h``) and outer/inter-cell ``gutter`` spacing are
    strictly excluded so ``slice_grid()`` yields clean keyframes with no text pixels.
    """
    n = max(0, int(count))
    if n == 0:
        return []
    c = max(1, int(cols))
    cw = max(1, int(cell_w))
    ch = max(1, int(cell_h))
    fh = max(0, int(footer_h))
    g = max(0, int(gutter))
    boxes: list[tuple[int, int, int, int]] = []
    for k in range(n):
        col = k % c
        row = k // c
        x0 = g + col * (cw + g)
        y0 = g + row * (ch + fh + g)
        boxes.append((x0, y0, x0 + cw, y0 + ch))
    return boxes


def _grid_meta_path(sheet_path: str | Path) -> Path:
    return Path(f"{sheet_path}.grid.json")


def _load_cell_image(src: Any):
    from PIL import Image

    if isinstance(src, Image.Image):
        return src.convert("RGB")
    if isinstance(src, (str, os.PathLike)):
        return Image.open(src).convert("RGB")
    # numpy RGBA/RGB array
    return Image.fromarray(src).convert("RGB")


def _truncate(text: str, max_chars: int) -> str:
    s = " ".join(str(text or "").split())
    if len(s) <= max_chars:
        return s
    return s[: max(1, max_chars - 1)].rstrip() + "…"


def _draw_footer_line(sheet_arr, text: str, x: int, y: int, size: int, color: tuple[int, int, int, int], role: str, bold: bool = False) -> None:
    if not text:
        return
    try:
        from .. import fonts

        bmp = fonts.render_shaped_rgba(text, size=size, color=color, role=role, bold=bold)
        fonts.blit_rgba(sheet_arr, bmp, x, y)
        return
    except Exception:
        pass
    from PIL import Image, ImageDraw

    im = Image.fromarray(sheet_arr, mode="RGBA")
    ImageDraw.Draw(im).text((x, y + 2), text, fill=color)
    sheet_arr[:, :, :] = _as_rgba_array(im)


def _as_rgba_array(img):
    import numpy as np

    return np.array(img.convert("RGBA"), dtype=np.uint8)


def make_storyboard_sheet(
    cells: list[dict[str, Any]],
    out_path: str | Path,
    cols: int = 3,
    cell_w: int = 640,
    footer_h: int = 118,
    gutter: int = 8,
    bg_color: tuple[int, int, int] = (18, 19, 24),
    return_meta: bool = False,
):
    """Build a storyboard contact sheet with raw clean frames and footer-gutter metadata.

    Each entry in ``cells`` may contain:
    ``image`` (PIL Image / ndarray / path), ``shot_id``, ``dur``, ``shot_size``,
    ``hi``, ``en``, ``visual_turn``, and optional ``incoming_state`` / ``outgoing_state``.
    Writes ``<out_path>.grid.json`` sidecar so ``slice_grid()`` extracts exact clean plates.
    """
    import numpy as np
    from PIL import Image, ImageDraw

    if not cells:
        raise ValueError("No cells passed to make_storyboard_sheet")
    c = max(1, int(cols))
    cw = max(16, int(cell_w))
    ch = max(9, int(round(cw * 9 / 16)))
    fh = max(0, int(footer_h))
    g = max(0, int(gutter))
    rows = int(math.ceil(len(cells) / c))
    sheet_w = g + c * (cw + g)
    sheet_h = g + rows * (ch + fh + g)

    boxes = compute_slice_boxes(len(cells), cols=c, cell_w=cw, cell_h=ch, footer_h=fh, gutter=g)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (*bg_color, 255))
    draw = ImageDraw.Draw(sheet)

    # Paste raw unannotated 16:9 keyframes and paint footer backdrop rectangles
    for cell, (x0, y0, x1, y1) in zip(cells, boxes):
        im = _load_cell_image(cell["image"]).resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(im.convert("RGBA"), (x0, y0))
        if fh > 0:
            draw.rectangle([x0, y1, x1 - 1, y1 + fh - 1], fill=(24, 26, 33, 255))
            draw.line([(x0, y1), (x1 - 1, y1)], fill=(66, 72, 86, 255), width=1)

    # Draw shaped Hindi/English + shot metadata strictly inside the footer gutter
    sheet_arr = np.array(sheet, dtype=np.uint8)
    shot_ids: list[str] = []
    max_chars_wide = max(24, cw // 9)
    for idx, (cell, (x0, _y0, x1, y1)) in enumerate(zip(cells, boxes)):
        sid = str(cell.get("shot_id") or f"shot_{idx + 1:02d}")
        shot_ids.append(sid)
        if fh < 24:
            continue
        dur_val = cell.get("dur")
        dur_txt = f"{float(dur_val):.2f}s" if isinstance(dur_val, (int, float)) else ""
        size_txt = str(cell.get("shot_size") or "")
        header_parts = [sid]
        if dur_txt:
            header_parts.append(dur_txt)
        if size_txt:
            header_parts.append(size_txt)
        header = "  ·  ".join(header_parts)

        hi_txt = _truncate(str(cell.get("hi") or ""), max_chars_wide)
        en_txt = _truncate(str(cell.get("en") or ""), max_chars_wide + 8)
        turn_txt = _truncate(str(cell.get("visual_turn") or ""), max_chars_wide + 8)

        pad_x = x0 + 8
        cy = y1 + 4
        _draw_footer_line(sheet_arr, header, pad_x, cy, 14, (245, 210, 125, 255), role="mono", bold=True)
        cy += 22
        if hi_txt and cy + 20 <= y1 + fh:
            _draw_footer_line(sheet_arr, hi_txt, pad_x, cy, 16, (244, 240, 232, 255), role="hi_sans")
            cy += 26
        if en_txt and cy + 16 <= y1 + fh:
            _draw_footer_line(sheet_arr, en_txt, pad_x, cy, 13, (192, 198, 210, 255), role="en_sans")
            cy += 21
        if turn_txt and cy + 14 <= y1 + fh:
            _draw_footer_line(sheet_arr, f"TURN: {turn_txt}", pad_x, cy, 12, (120, 212, 184, 255), role="mono")

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(sheet_arr, mode="RGBA").convert("RGB").save(out_p, quality=92)

    meta = {
        "cols": c,
        "rows": rows,
        "cell_w": cw,
        "cell_h": ch,
        "footer_h": fh,
        "gutter": g,
        "sheet_size": [sheet_w, sheet_h],
        "shot_ids": shot_ids,
        "boxes": [list(b) for b in boxes],
        "clean_plate": True,
    }
    _grid_meta_path(out_p).write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    if return_meta:
        return (sheet_w, sheet_h), meta
    return (sheet_w, sheet_h)


def slice_grid(
    sheet_path: str | Path,
    out_dir: str | Path,
    cols: int | None = None,
    rows: int | None = None,
    cell_w: int | None = None,
    cell_h: int | None = None,
    footer_h: int = 118,
    gutter: int = 0,
    grid_meta: dict[str, Any] | None = None,
) -> list[str]:
    """Slice a storyboard contact sheet into clean unannotated 16:9 keyframes."""
    from PIL import Image

    sp = Path(sheet_path)
    meta = dict(grid_meta) if grid_meta is not None else None
    if meta is None:
        mp = _grid_meta_path(sp)
        if mp.is_file():
            meta = json.loads(mp.read_text(encoding="utf-8"))

    im = Image.open(sp).convert("RGB")
    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)

    boxes: list[tuple[int, int, int, int]]
    shot_ids: list[str]
    if meta and meta.get("boxes"):
        boxes = [tuple(int(v) for v in b) for b in meta["boxes"]]
        shot_ids = [str(s) for s in meta.get("shot_ids") or []]
    else:
        c = max(1, int(cols or 3))
        g = max(0, int(gutter))
        fh = max(0, int(footer_h))
        cw = int(cell_w) if cell_w else max(1, (im.width - g * (c + 1)) // c)
        ch = int(cell_h) if cell_h else max(1, int(round(cw * 9 / 16)))
        r = int(rows) if rows else max(1, (im.height - g) // max(1, ch + fh + g))
        boxes = compute_slice_boxes(r * c, cols=c, cell_w=cw, cell_h=ch, footer_h=fh, gutter=g)
        shot_ids = [f"shot_{i + 1:02d}" for i in range(len(boxes))]

    saved: list[str] = []
    for i, (x0, y0, x1, y1) in enumerate(boxes):
        if x1 > im.width or y1 > im.height:
            continue
        sid = shot_ids[i] if i < len(shot_ids) else f"shot_{i + 1:02d}"
        safe = "".join(ch_ if (ch_.isalnum() or ch_ in ("-", "_")) else "_" for ch_ in sid).strip("_") or f"shot_{i + 1:02d}"
        dest = out_p / f"{safe}.png"
        im.crop((x0, y0, x1, y1)).save(dest)
        saved.append(str(dest))
    return saved


def render_storyboard(
    film: Any,
    out_path: str | Path,
    cols: int = 3,
    cell_w: int = 640,
    footer_h: int = 118,
    gutter: int = 8,
    sample_frac: float = 0.5,
    strict: bool = False,
    slice_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Render clean-plate (captions OFF) storyboard cells for a Film and optionally slice keyframes."""
    cells: list[dict[str, Any]] = []
    frac = max(0.0, min(1.0, float(sample_frac)))
    scenes = list(getattr(film, "scenes", []) or [])
    if strict and scenes:
        from . import contracts

        scene_dicts = [
            {
                "name": getattr(sc, "name", None),
                "dur": getattr(sc, "dur", None),
                "shot_id": getattr(sc, "shot_id", None),
                "shot_size": getattr(sc, "shot_size", None),
                "incoming_state": getattr(sc, "incoming_state", None),
                "visual_turn": getattr(sc, "visual_turn", None),
                "outgoing_state": getattr(sc, "outgoing_state", None),
                "motifs": getattr(sc, "motifs", None),
            }
            for sc in scenes
        ]
        nrep = contracts.audit_narrative_scenes(scene_dicts, strict=True)
        if nrep["status"] == "FAIL":
            raise ValueError("Storyboard strict narrative check failed: " + "; ".join(nrep["errors"]))
    from ..canvas import Canvas

    cw = max(16, int(cell_w))
    ch = max(9, int(round(cw * 9 / 16)))
    c = Canvas(cw, ch)
    if scenes:
        t_cur = 0.0
        for idx, sc in enumerate(scenes):
            dur = float(sc.dur)
            t_sample = min(float(film.dur) - 1e-3, max(0.0, t_cur + dur * frac))
            # Guardrail: always render storyboard cells with captions OFF ('srt' clean plate)
            film.render_frame(c, t_sample, frame_idx=idx, strict=strict, subs="srt")
            cells.append(
                {
                    "image": c.buf.copy(),
                    "shot_id": sc.shot_id or sc.name or f"shot_{idx + 1:02d}",
                    "dur": dur,
                    "shot_size": sc.shot_size or "",
                    "hi": sc.hi or "",
                    "en": sc.en or "",
                    "visual_turn": sc.visual_turn or "",
                    "incoming_state": sc.incoming_state or "",
                    "outgoing_state": sc.outgoing_state or "",
                }
            )
            t_cur += dur
    else:
        count = max(1, min(9, int(round(float(film.dur) / 2.5))))
        for idx in range(count):
            t_sample = (idx + 0.5) / count * float(film.dur)
            film.render_frame(c, t_sample, frame_idx=idx, strict=strict, subs="srt")
            cells.append(
                {
                    "image": c.buf.copy(),
                    "shot_id": f"beat_{idx + 1:02d}",
                    "dur": float(film.dur) / count,
                    "shot_size": "",
                    "hi": "",
                    "en": "",
                    "visual_turn": "",
                }
            )

    sheet_size, meta = make_storyboard_sheet(
        cells,
        out_path=out_path,
        cols=cols,
        cell_w=cell_w,
        footer_h=footer_h,
        gutter=gutter,
        return_meta=True,
    )
    sliced: list[str] = []
    if slice_dir is not None:
        sliced = slice_grid(out_path, slice_dir, grid_meta=meta)
    return {
        "out_path": str(out_path),
        "grid_meta_path": str(_grid_meta_path(out_path)),
        "sheet_size": list(sheet_size),
        "cell_count": len(cells),
        "clean_plate": True,
        "subs_mode": "srt",
        "sliced_keyframes": sliced,
    }

