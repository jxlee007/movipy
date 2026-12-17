"""Core engine unit tests: math/easing, camera rigs, audio synthesis/ducking, SRT, and zero-JS preview HTML."""
from __future__ import annotations

import numpy as np

from movipy import cam
from movipy import math as m
from movipy.audio import pluck, sfx
from movipy.checks import srt
from movipy.server import _render_home_html


def test_math_easing_and_tracks():
    assert m.clamp(-1.0, 0.0, 1.0) == 0.0
    assert m.clamp(2.5, 0.0, 1.0) == 1.0
    assert m.lerp(10.0, 20.0, 0.25) == 12.5
    assert m.seg(1.5, 1.0, 3.0) == 0.25
    assert 0.0 <= m.eio(0.5) <= 1.0
    assert abs(m.eo(1.0) - 1.0) < 1e-6
    assert m.spring(2.0) > 0.99
    interp = m.monotone([(0.0, 0.0), (1.0, 10.0)])
    assert interp(0.5) == 5.0
    assert m.env(0.5, 0.0, 1.0, fi=0.2, fo=0.2) == 1.0


def test_camera_rigs():
    z = cam.dolly(0.5, 0.0, 1.0, z0=1.0, z1=1.5)
    assert 1.0 < z < 1.5
    px, py = cam.pan(1.0, 0.0, 1.0, (0.0, -10.0), (100.0, 10.0))
    assert px == 100.0 and py == 10.0
    sx, sy = cam.shake(0.25, amp=8.0)
    assert abs(sx) <= 8.0 and abs(sy) <= 8.0


def test_audio_sfx_pluck_and_ducking():
    c = sfx.click()
    assert c.ndim == 1 and len(c) > 1000
    s = pluck.pluck("sitar", "C4", dur=0.25)
    assert s.ndim == 1 and len(s) >= int(round(0.25 * sfx.SR))

    # Speech-band ducking should noticeably attenuate 1 kHz bed energy when voice is present
    tt = sfx.t_(0.5)
    tone = np.sin(2.0 * np.pi * 1000.0 * tt) * 0.5
    bed = np.stack([tone, tone], axis=1).astype(np.float32)
    voice = np.sin(2.0 * np.pi * 350.0 * tt).astype(np.float32) * 0.8
    ducked = sfx.duck_speech_band(bed, voice, db=-10.0)
    assert float(np.sqrt(np.mean(ducked[:, 0] ** 2))) < float(np.sqrt(np.mean(bed[:, 0] ** 2))) * 0.7

    limited = sfx.limit(np.array([0.0, 2.0, -2.0], dtype=np.float32), ceil=0.9)
    assert float(np.abs(limited).max()) <= 0.91


def test_srt_bilingual_format(tmp_path):
    out_srt = tmp_path / "sample.srt"
    cues = [{"t0": 0.2, "t1": 2.4, "hi": "स्विस ग्रिड", "en": "Swiss Grid"}]
    srt.write_srt(cues, str(out_srt))
    text = out_srt.read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    assert lines[0] == "1"
    assert "00:00:00,200 --> 00:00:02,400" in lines[1]
    assert lines[2] == "स्विस ग्रिड"
    assert lines[3] == "Swiss Grid"


def test_preview_server_zero_js_html():
    raw = _render_home_html().decode("utf-8")
    assert "<script" not in raw.lower()
    assert "Movipy" in raw
    assert "swiss-motion" in raw
    assert "firefly-pointillism" in raw
