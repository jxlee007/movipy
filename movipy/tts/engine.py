"""Optional TTS engine (--tts none | edge | kokoro) with Hindi + English defaults.

- none (default): zero neural models loaded; returns None (score + foley + synced .srt only).
- edge: cloud Microsoft neural voices (hi-IN-SwaraNeural, hi-IN-MadhurNeural, en-IN-NeerjaNeural, en-US-AvaNeural), 0 local model RAM.
- kokoro: lazy-loaded local kokoro-onnx only when explicitly requested via --tts kokoro.
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import os
import subprocess
from typing import Sequence

import numpy as np
import soundfile as sf

from ..audio.sfx import SR, compress
from ..fonts import has_devanagari

DEFAULT_HI_VOICE = "hi-IN-SwaraNeural"
DEFAULT_EN_VOICE = "en-IN-NeerjaNeural"


def _ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


async def _edge_synth(text: str, voice: str, out_mp3: str) -> None:
    import edge_tts  # lazy import
    await edge_tts.Communicate(text, voice).save(out_mp3)


def _decode_audio(path: str) -> np.ndarray | None:
    try:
        r = subprocess.run(
            [_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", path, "-ar", str(SR), "-ac", "1", "-f", "wav", "-"],
            capture_output=True,
            check=True,
        )
        y, _ = sf.read(io.BytesIO(r.stdout), dtype="float32")
        return y
    except Exception:
        return None


def synthesize_cues(
    cues: Sequence[dict],
    dur: float,
    mode: str = "none",
    cache_dir: str | None = None,
    hi_voice: str = DEFAULT_HI_VOICE,
    en_voice: str = DEFAULT_EN_VOICE,
) -> np.ndarray | None:
    """Return mono 48 kHz voice track aligned to cues, or None when mode == 'none'."""
    if mode == "none" or not cues:
        return None

    voice_buf = np.zeros(max(1, int(dur * SR)), dtype=np.float32)
    cdir = cache_dir or os.path.expanduser("~/.cache/lemo-opuscar/tts")
    os.makedirs(cdir, exist_ok=True)

    if mode == "edge":
        try:
            import edge_tts  # noqa: F401
        except ImportError:
            raise RuntimeError("edge-tts is not installed. Run: uv pip install 'lemo-opuscar[voice]'") from None
        for cue in cues:
            hi = cue.get("hi", "").strip()
            en = cue.get("en", "").strip()
            text = cue.get("say") or (hi if hi else en)
            if not text:
                continue
            voice = cue.get("voice") or (hi_voice if has_devanagari(text) else en_voice)
            key = hashlib.sha1(f"{voice}:{text}".encode("utf-8")).hexdigest()[:16]
            mp3 = os.path.join(cdir, f"{key}.mp3")
            if not os.path.isfile(mp3):
                asyncio.run(_edge_synth(text, voice, mp3))
            y = _decode_audio(mp3)
            if y is not None and len(y):
                s = int(float(cue["t0"]) * SR)
                e = min(len(voice_buf), s + len(y))
                if e > s:
                    voice_buf[s:e] += y[: e - s]

    elif mode == "kokoro":
        try:
            from kokoro_onnx import Kokoro  # lazy import
        except ImportError:
            raise RuntimeError("kokoro-onnx is not installed. Run: uv pip install 'lemo-opuscar[voice]'") from None
        here = os.path.dirname(os.path.abspath(__file__))
        model = os.path.join(here, "kokoro-v1.0.onnx")
        voices = os.path.join(here, "voices-v1.0.bin")
        if not (os.path.isfile(model) and os.path.isfile(voices)):
            raise RuntimeError(f"Kokoro ONNX model files missing in {here}; use --tts edge or --tts none.")
        kokoro = Kokoro(model, voices)
        import soxr
        for cue in cues:
            en = cue.get("en", "").strip()
            hi = cue.get("hi", "").strip()
            text = cue.get("say_en") or en or hi
            if not text:
                continue
            lang = "hi" if has_devanagari(text) else "en-us"
            voice = cue.get("voice") or ("hf_alpha" if lang == "hi" else "af_bella")
            a, sr = kokoro.create(text, voice=voice, speed=0.95, lang=lang)
            y = soxr.resample(a.astype(np.float32), sr, SR, quality="HQ")
            s = int(float(cue["t0"]) * SR)
            e = min(len(voice_buf), s + len(y))
            if e > s:
                voice_buf[s:e] += y[: e - s]
    else:
        raise ValueError(f"Unknown --tts mode {mode!r} (expected none, edge, kokoro)")

    if float(np.abs(voice_buf).max()) > 1e-4:
        voice_buf = compress(voice_buf, thr=0.2, ratio=3.5)
        pk = float(np.abs(voice_buf).max())
        if pk > 0:
            voice_buf *= 0.72 / pk
    return voice_buf
