"""Unit tests for Batch 3 ported functions: asr_check (EN+HI), pluck.strum + 15 presets, and 7 restored sfx helpers."""
from __future__ import annotations

import sys

import numpy as np
import pytest

from movipy.audio import pluck, sfx
from movipy.tts import asr_check

EXPECTED_PLUCK_PRESETS = {
    "sitar", "sarod", "santoor", "tanpura",
    "guqin", "pipa", "shamisen", "koto", "banjo",
    "acoustic_guitar", "nylon_guitar", "upright_bass_pizz", "harp",
    "kalimba", "music_box",
}


def test_asr_check_lazy_import_and_cli_help():
    assert "faster_whisper" not in sys.modules or asr_check.load_model is not None
    with pytest.raises(SystemExit) as exc:
        asr_check.main(["--help"])
    assert exc.value.code == 0


def test_asr_check_english_number_normalization():
    assert asr_check.num_words(0) == ["zero"]
    assert asr_check.num_words(40) == ["forty"]
    assert asr_check.num_words(105) == ["one", "hundred", "five"]
    assert asr_check.num_words(999) == ["nine", "hundred", "ninety", "nine"]
    assert asr_check.normalize_en("40 cats and 100 and 5 dogs") == [
        "forty", "cats", "and", "one", "hundred", "five", "dogs"
    ]
    # Formatted numbers must NOT be converted to spoken readings
    assert asr_check.norm_en("3.5") == ["35"]
    assert asr_check.norm_en("1:30") == ["130"]
    assert asr_check.norm_en("40%") == ["40"]
    assert asr_check.compare("forty birds", "40 birds", "en") == (True, "")
    assert asr_check.compare("one hundred and five", "105", "en") == (True, "")
    ok, _ = asr_check.compare("forty birds", "fifty birds", "en")
    assert not ok


def test_asr_check_hindi_devanagari_and_lang_detect():
    assert asr_check.normalize_hi("१९ वर्ष।") == "19वर्ष"
    assert asr_check.normalize_hi("०१२३४५६७८९") == "0123456789"
    assert asr_check.detect_lang(["नमस्ते दुनिया"]) == "hi"
    assert asr_check.detect_lang(["Hello world"]) == "en"
    assert asr_check.detect_lang(["你好世界"]) == "zh"
    assert asr_check.detect_lang(["こんにちは"]) == "ja"
    assert asr_check.detect_lang(["안녕하세요"]) == "ko"
    assert asr_check.compare_line("नमस्ते १९ दुनिया", "नमस्ते 19 दुनिया")[0]
    ok, reason = asr_check.compare_line("नमस्ते दुनिया", "बिलकुल अलग वाक्य")
    assert not ok and "similarity" in reason


def test_pluck_preserves_15_presets_and_strum():
    assert EXPECTED_PLUCK_PRESETS.issubset(set(pluck.PRESETS.keys()))
    assert len(pluck.PRESETS) == 15

    single = pluck.pluck("sitar", "D4", dur=0.25)
    down = pluck.strum("sitar", ["D4", "F#4", "A4"], dur=0.25, spread=0.03)
    up = pluck.strum("sitar", ["D4", "F#4", "A4"], dur=0.25, spread=0.03, up=True)
    for arr in (single, down, up):
        assert arr.ndim == 1 and arr.dtype == np.float32
        assert arr.size > 0 and np.isfinite(arr).all()
    assert down.size > single.size

    # Verify _string extras, kw overrides, harmonic HPF, and _modal fade-in run cleanly
    for args, kw in [
        (("shamisen", "C4", 0.2), {}),
        (("upright_bass_pizz", "E2", 0.2), {}),
        (("guqin", "D3", 0.25), {"bend": [(0.05, 0), (0.2, 2)], "vib": (5, 0.2, 0.05)}),
        (("guqin", "A4", 0.2), {"harmonic": True}),
        (("kalimba", "C5", 0.2), {}),
        (("sitar", "D4", 0.2), {"t60": 1.2, "bright": 0.5}),
    ]:
        y = pluck.pluck(*args, **kw)
        assert y.ndim == 1 and y.size > 0 and np.isfinite(y).all()


def test_sfx_seven_restored_helpers_at_48k():
    assert sfx.SR == 48000
    for fn, args in [
        (sfx.crash, ()),
        (sfx.creak, ()),
        (sfx.quindar, ()),
        (sfx.rumble, (0.3,)),
        (sfx.roar, (0.3,)),
        (sfx.heartbeat, ()),
    ]:
        y = fn(*args)
        assert isinstance(y, np.ndarray) and y.ndim == 1
        assert y.size > 0 and np.isfinite(y).all(), f"{fn.__name__} returned invalid audio"

    ry = sfx.radio(sfx.quindar())
    assert isinstance(ry, np.ndarray) and ry.ndim == 1
    assert ry.size > 0 and np.isfinite(ry).all()
