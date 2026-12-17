"""Hindi (Devanagari) HarfBuzz shaping, reading-time checks, and UI auto-contrast tests."""
from __future__ import annotations

import numpy as np
from PIL import Image

from movipy import cli, fonts, ui
from movipy.canvas import Canvas
from movipy.checks import readcheck


def test_devanagari_harfbuzz_shaping_produces_valid_glyphs():
    complex_hi = "प्रक्षेपण प्रारंभ: कृत्रिम बुद्धिमत्ता, ज्ञान-विज्ञान और शिल्प का अद्भुत संगम।"
    assert fonts.has_devanagari(complex_hi)
    bmp = fonts.render_shaped_rgba(complex_hi, size=36, color=(250, 240, 210, 255), role="hi_sans", bold=True)
    assert bmp.ndim == 3 and bmp.shape[2] == 4
    assert bmp.shape[0] >= 24 and bmp.shape[1] >= 200
    # Alpha channel must have crisp rendered ink pixels
    assert int((bmp[:, :, 3] > 128).sum()) > 500


def test_verify_hindi_cli_writes_png(tmp_path):
    out_png = tmp_path / "hindi_check.png"
    rc = cli.main(["verify-hindi", str(out_png)])
    assert rc == 0
    assert out_png.is_file()
    with Image.open(out_png) as im:
        assert im.size == (1280, 360)


def test_devanagari_readcheck_timing():
    samples = [
        (0.0, [{"id": "c1", "text": "सरल वाक्य", "x0": 100, "y0": 100, "x1": 400, "y1": 160}]),
        (1.0, [{"id": "c1", "text": "सरल वाक्य", "x0": 100, "y0": 100, "x1": 400, "y1": 160}]),
        (2.0, [{"id": "c1", "text": "सरल वाक्य", "x0": 100, "y0": 100, "x1": 400, "y1": 160}]),
        (3.0, [{"id": "c1", "text": "सरल वाक्य", "x0": 100, "y0": 100, "x1": 400, "y1": 160}]),
    ]
    ok, _ = readcheck.check_frames(samples, 1920, 1080, step=1.0, dur=4.0)
    assert ok

    short_samples = [(0.0, [{"id": "c1", "text": "बहुत लंबा देवनागरी वाक्य जो जल्दी गायब हो जाता है", "x0": 100, "y0": 100, "x1": 400, "y1": 160}])]
    ok_short, _ = readcheck.check_frames(short_samples, 1920, 1080, step=0.5, dur=4.0)
    assert not ok_short


def test_ui_auto_contrast_on_light_and_dark_backgrounds():
    # Light cream background (#f2efe8) -> subtitle ink pixels should be dark (< 60 luminance), not white
    c_light = Canvas(960, 540)
    c_light.clear("#f2efe8")
    ui.subtitle_plate(c_light, "तीसरा नियम", "Rule 3", bg="#f2efe8", border="#e1251b")
    roi_light = c_light.buf[int(540 * 0.84) : int(540 * 0.93), 300:660, :3]
    min_lum_light = float(np.min(roi_light.mean(axis=2)))
    assert min_lum_light < 60.0

    # Dark background (#0d0b09) -> subtitle ink pixels should be bright (> 190 luminance)
    c_dark = Canvas(960, 540)
    c_dark.clear("#0d0b09")
    ui.subtitle_plate(c_dark, "प्रकाश के कण", "Fireflies", bg="#0d0b09", border="#f5e076")
    roi_dark = c_dark.buf[int(540 * 0.84) : int(540 * 0.93), 300:660, :3]
    max_lum_dark = float(np.max(roi_dark.mean(axis=2)))
    assert max_lum_dark > 190.0
