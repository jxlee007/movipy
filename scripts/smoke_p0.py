"""Local .venv smoke verification for P0 + P1 #9 (run on Windows/Linux with numpy, pillow, skia-python).

Usage:
    python scripts/smoke_p0.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def _check_skia_shaping(out_dir: Path) -> dict:
    from PIL import Image
    from movipy import fonts

    sample = "श्रृंखला — दृष्टि और स्मृति"
    backend = fonts.shaping_backend()
    has_tl = fonts._try_skia_textlayout() is not None
    bmp = fonts.render_shaped_rgba(sample, size=42, color=(248, 240, 215, 255), role="hi_sans")
    alpha_sum = int(bmp[:, :, 3].sum())
    assert alpha_sum > 0, "Shaped Hindi bitmap is blank!"
    dest = out_dir / "skia_hindi_smoke.png"
    bg = Image.new("RGBA", (bmp.shape[1] + 24, bmp.shape[0] + 24), (18, 22, 30, 255))
    import numpy as np

    arr = np.array(bg, dtype=np.uint8)
    fonts.blit_rgba(arr, bmp, 12, 12)
    Image.fromarray(arr, mode="RGBA").convert("RGB").save(dest)
    return {
        "status": "PASS" if backend in ("raqm", "skia") else "WARN",
        "backend": backend,
        "skia_textlayout_exposed": has_tl,
        "shape": list(bmp.shape),
        "alpha_sum": alpha_sum,
        "png": str(dest),
    }


def _check_storyboard_roundtrip(out_dir: Path) -> dict:
    from PIL import Image
    from movipy import cli
    from movipy.checks import sheet

    script = ROOT / "films" / "benchmark_lamp" / "film.py"
    film = cli._load_film_from_script(str(script))
    sb_png = out_dir / "benchmark_storyboard.png"
    keys_dir = out_dir / "benchmark_keys"
    rep = sheet.render_storyboard(film, out_path=sb_png, cols=3, cell_w=640, footer_h=118, gutter=8, strict=True, slice_dir=keys_dir)
    assert rep["clean_plate"] is True and rep["subs_mode"] == "srt"
    assert len(rep["sliced_keyframes"]) == 6, rep["sliced_keyframes"]
    for kp in rep["sliced_keyframes"]:
        with Image.open(kp) as im:
            assert im.size == (640, 360), f"Unexpected keyframe size {im.size} for {kp}"
    return {
        "status": "PASS",
        "storyboard": str(sb_png),
        "sliced_count": len(rep["sliced_keyframes"]),
        "cell_size": [640, 360],
    }


def _check_jcut_audio_bounds(out_dir: Path) -> dict:
    from movipy import Film

    f = Film(title_hi="ध्वनि जाँच", title_en="J-Cut Audio Test", style="blueprint", dur=4.0)
    f.scene("s1", 2.0, shot_id="s1", audio_lead_sec=0.8)  # Scene 0 must clamp to 0.0
    f.scene("s2", 2.0, shot_id="s2", audio_lead_sec=0.8)
    bounds = f.scene_boundaries()
    assert bounds[0][3] == 0.0, f"Scene 0 J-cut not clamped: {bounds[0]}"
    assert abs(bounds[1][3] - 1.2) < 1e-6, f"Scene 1 J-cut offset wrong: {bounds[1]}"

    with tempfile.TemporaryDirectory() as td:
        wav_path = Path(td) / "jcut.wav"
        f.build_audio(str(wav_path), tts_mode="none", strict=True)
        with wave.open(str(wav_path), "rb") as wf:
            sr = wf.getframerate()
            frames = wf.getnframes()
        expected = int(round(f.dur * 48000))
        assert sr == 48000, f"Expected 48000 Hz, got {sr}"
        assert frames == expected, f"Expected {expected} samples, got {frames}"

    pytest_rc = None
    audio_test = ROOT / "tests" / "test_audio_and_asr.py"
    if audio_test.is_file():
        r = subprocess.run([sys.executable, "-m", "pytest", str(audio_test), "-q"], capture_output=True, text=True)
        pytest_rc = r.returncode
    return {
        "status": "PASS" if (pytest_rc in (None, 0)) else "FAIL",
        "sample_rate": sr,
        "frames": frames,
        "expected_frames": expected,
        "scene0_audio_start": bounds[0][3],
        "scene1_audio_start": bounds[1][3],
        "pytest_audio_and_asr_rc": pytest_rc,
    }


def main() -> int:
    out_dir = ROOT / "out" / "smoke_p0"
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "skia_shaping": _check_skia_shaping(out_dir),
        "storyboard_roundtrip": _check_storyboard_roundtrip(out_dir),
        "jcut_audio_bounds": _check_jcut_audio_bounds(out_dir),
    }
    report_path = out_dir / "report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    any_fail = any(v["status"] == "FAIL" for v in report.values())
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
