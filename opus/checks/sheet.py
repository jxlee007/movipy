"""Contact sheet helper (Pillow) for multi-frame visual inspection."""
from __future__ import annotations

from PIL import Image, ImageDraw


def make_sheet(paths: list[str], out_path: str, cols: int = 4, cell_w: int = 480) -> tuple[int, int]:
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
