"""All 99 style metadata, bilingual Hindi+English checks, readcheck gates, and draft MP4 render tests."""
from __future__ import annotations

import json
import os
import re
import runpy
import subprocess
import sys

import pytest

from movipy.presets import load_all_presets

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
VALID_FAMILIES = {"vector_print", "sketch_ink", "three_d", "instruments"}
ALL_SLUGS = sorted(load_all_presets().keys())


def test_all_100_styles_metadata_and_no_legacy_js_or_cjk():
    presets = load_all_presets()
    assert len(presets) == 101
    assert "angular-ninja-toon" in presets
    assert "twilight-cape-toon" in presets
    for slug, p in presets.items():
        assert p.hi.strip() != ""
        assert p.en.strip() != ""
        assert p.family in VALID_FAMILIES
        sj_path = os.path.join("styles", slug, "style.json")
        raw_text = open(sj_path, encoding="utf-8").read()
        data = json.loads(raw_text)
        assert "cn" not in data
        assert "line_cn" not in data
        assert not CJK_RE.search(raw_text), f"Unexpected CJK characters in {sj_path}"
        assert os.path.isfile(os.path.join("styles", slug, "STYLE.md"))
        assert os.path.isfile(os.path.join("styles", slug, "DEMO.md"))
        assert os.path.isfile(os.path.join("styles", slug, "demo", "film.py"))


@pytest.mark.parametrize("slug", ALL_SLUGS)
def test_style_demo_readcheck_passes(slug: str, tmp_path):
    script = os.path.join("styles", slug, "demo", "film.py")
    out_mp4 = str(tmp_path / f"{slug}.mp4")
    old_argv = sys.argv
    sys.argv = [script, "--check", "--out", out_mp4]
    try:
        try:
            runpy.run_path(script, run_name="__main__")
        except SystemExit as exc:
            assert exc.code in (0, None)
    finally:
        sys.argv = old_argv
    assert (tmp_path / f"{slug}.srt").is_file()


def test_end_to_end_draft_mp4_render(tmp_path):
    import imageio_ffmpeg

    script = os.path.join("styles", "swiss-motion", "demo", "film.py")
    out_mp4 = tmp_path / "swiss_draft.mp4"
    old_argv = sys.argv
    sys.argv = [script, "--draft", "--out", str(out_mp4)]
    try:
        runpy.run_path(script, run_name="__main__")
    finally:
        sys.argv = old_argv

    assert out_mp4.is_file() and out_mp4.stat().st_size > 10_000
    srt_path = tmp_path / "swiss_draft.srt"
    assert srt_path.is_file()
    srt_txt = srt_path.read_text(encoding="utf-8")
    assert "पहला नियम" in srt_txt
    assert "Rule 1" in srt_txt

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    probe = subprocess.run([ffmpeg, "-i", str(out_mp4)], capture_output=True, text=True)
    info = probe.stderr
    assert "Video: h264" in info
    assert "854x480" in info
    assert "Audio: aac" in info
