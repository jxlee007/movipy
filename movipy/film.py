"""Core Film & Scene orchestrator: single-buffer RGBA pipe -> FFmpeg + mastered audio + Hindi/English SRT."""
from __future__ import annotations

import argparse
import os
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from PIL import Image

from . import ui
from .audio import sfx, synth
from .canvas import Canvas
from .checks import readcheck, srt
from .presets import StylePreset, get_preset
from .presets.families import render_style_frame
from .tts import synthesize_cues

_HW_PROBED: str | None = None


def _ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def detect_encoder(mode: str = "hd") -> list[str]:
    """Probe available hardware H.264 encoders (QuickSync, NVENC, VideoToolbox, VAAPI), falling back to libx264."""
    global _HW_PROBED
    exe = _ffmpeg_exe()
    if _HW_PROBED is None:
        _HW_PROBED = "libx264"
        try:
            r = subprocess.run([exe, "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=5)
            out = r.stdout
            for cand in ("h264_videotoolbox", "h264_qsv", "h264_nvenc", "h264_vaapi"):
                if cand in out:
                    # Verify the hardware device actually initializes on a 64x64 1-frame null test
                    probe = subprocess.run(
                        [exe, "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=0.1", "-c:v", cand, "-f", "null", "-"],
                        capture_output=True,
                        timeout=4,
                    )
                    if probe.returncode == 0:
                        _HW_PROBED = cand
                        break
        except Exception:
            _HW_PROBED = "libx264"

    if _HW_PROBED == "libx264":
        preset = "ultrafast" if mode == "draft" else "veryfast"
        crf = "26" if mode == "draft" else "20"
        return ["-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p"]
    return ["-c:v", _HW_PROBED, "-pix_fmt", "yuv420p"]


@dataclass
class Scene:
    name: str
    dur: float
    draw: Callable[[Canvas, float, float], None] | None = None
    hi: str = ""
    en: str = ""


@dataclass
class Film:
    title_hi: str
    title_en: str
    style: str = "swiss-motion"
    dur: float = 12.0
    fps: int | None = None
    cues: list[dict] = field(default_factory=list)
    score: list[tuple] = field(default_factory=list)
    foley: list[tuple] = field(default_factory=list)
    scenes: list[Scene] = field(default_factory=list)
    draw_fn: Callable[[Canvas, float, float], None] | None = None
    credit: str = ""

    def __post_init__(self) -> None:
        self.preset: StylePreset = get_preset(self.style)
        if self.fps is None:
            self.fps = self.preset.fps

    def scene(self, name: str, dur: float, draw: Callable[[Canvas, float, float], None] | None = None, hi: str = "", en: str = "") -> "Film":
        self.scenes.append(Scene(name=name, dur=dur, draw=draw, hi=hi, en=en))
        return self

    def cue(self, t0: float, t1: float, hi: str, en: str, voice: str | None = None) -> "Film":
        self.cues.append({"t0": float(t0), "t1": float(t1), "hi": hi, "en": en, "voice": voice})
        return self

    def note(self, t: float, inst: str, pitch, dur: float = 0.5, vel: float = 0.75, pan: float = 0.0) -> "Film":
        self.score.append((float(t), inst, pitch, float(dur), float(vel), float(pan)))
        return self

    def hit(self, kind: str, at: float, gain: float = 0.8, pan: float = 0.0) -> "Film":
        self.foley.append((kind, float(at), float(gain), float(pan)))
        return self

    def on_frame(self, fn: Callable[[Canvas, float, float], None]) -> "Film":
        self.draw_fn = fn
        return self

    def _active_cue(self, t: float) -> dict | None:
        for c in self.cues:
            if c["t0"] <= t <= c["t1"]:
                return c
        return None

    def render_frame(self, c: Canvas, t: float, frame_idx: int = 0) -> None:
        c.texts_frame = []
        if self.draw_fn is not None:
            self.draw_fn(c, t, self.dur)
        elif self.scenes:
            acc = 0.0
            for sc in self.scenes:
                if t <= acc + sc.dur or sc is self.scenes[-1]:
                    lt = max(0.0, t - acc)
                    if sc.draw is not None:
                        sc.draw(c, lt, sc.dur)
                    else:
                        render_style_frame(c, self.preset, t, self.dur, frame_idx=frame_idx)
                    break
                acc += sc.dur
        else:
            render_style_frame(c, self.preset, t, self.dur, frame_idx=frame_idx)

        # Bilingual title plate during opening when using pure preset mode
        if t <= 5.6 and not self.draw_fn and not self.scenes:
            ui.title_card(c, self.title_hi, self.title_en, t, t0=0.0, t1=5.6, accent=self.preset.accent, bg=self.preset.bg, ink=self.preset.fg)

        cue = self._active_cue(t)
        if cue is not None:
            if self.preset.motif == "angular_ninja":
                ui.skewed_subtitle_plate(c, cue["hi"], cue["en"], bg=self.preset.bg, border="#0B0C10", accent=self.preset.accent)
            elif self.preset.motif == "twilight_cape":
                ui.twilight_subtitle_plate(c, cue["hi"], cue["en"], bg=self.preset.bg, accent=self.preset.accent, rim=self.preset.alt)
            else:
                ui.subtitle_plate(c, cue["hi"], cue["en"], bg=self.preset.bg, border=self.preset.accent)

    def build_audio(self, wav_path: str, tts_mode: str = "none") -> None:
        n_samples = max(1, int(self.dur * sfx.SR))
        if self.score:
            music = synth.render_score(self.score, dur=self.dur)
        else:
            # Auto-generate subtle thematic motif in the style's sound_role
            role = self.preset.sound_role
            notes = ["C4", "E4", "G4", "B4", "G4", "E4"]
            auto_score = []
            step = 0.65
            k = 0
            while k * step < self.dur - 0.3:
                p = notes[k % len(notes)]
                auto_score.append((k * step, role, p, 0.55, 0.55, (-0.2 if k % 2 == 0 else 0.2)))
                if k % 4 == 0:
                    auto_score.append((k * step, "bass", "C2", 1.8, 0.6, 0.0))
                k += 1
            music = synth.render_score(auto_score, dur=self.dur)

        bed = np.zeros((n_samples, 2), dtype=np.float32)
        m_len = min(n_samples, len(music))
        bed[:m_len] += music[:m_len] * 0.72

        for kind, at, gain, pan in self.foley:
            fn = getattr(sfx, kind, None)
            if callable(fn):
                sfx.add(bed, fn(), at=at, gain=gain, pan=pan)

        voice = synthesize_cues(self.cues, dur=self.dur, mode=tts_mode)
        if voice is not None:
            bed = sfx.duck_speech_band(bed, voice, db=-10.0)
            sfx.add(bed, voice, at=0.0, gain=1.0, pan=0.0)

        sfx.write_wav(wav_path, bed)

    def run_check(self, w: int = 854, h: int = 480, step: float = 0.25) -> tuple[bool, list[str]]:
        buf = np.zeros((h, w, 4), dtype=np.uint8)
        c = Canvas(w, h, buf=buf)
        samples: list[tuple[float, list[dict]]] = []
        t = 0.0
        idx = 0
        while t <= self.dur + 1e-6:
            self.render_frame(c, min(t, self.dur), frame_idx=idx)
            samples.append((t, list(c.texts_frame)))
            t += step
            idx += 1
        return readcheck.check_frames(samples, w=w, h=h, step=step, dur=self.dur)

    def render(
        self,
        out_mp4: str,
        mode: str = "hd",
        tts: str = "none",
        still_t: float | None = None,
        check_only: bool = False,
    ) -> str:
        w, h, fps = (854, 480, 15) if mode == "draft" else (1920, 1080, self.fps or 24)
        out_dir = os.path.dirname(os.path.abspath(out_mp4))
        os.makedirs(out_dir, exist_ok=True)
        srt_path = os.path.splitext(out_mp4)[0] + ".srt"
        if self.cues:
            srt.write_srt(self.cues, srt_path)

        if check_only:
            ok, report = self.run_check()
            for line in report:
                print(line)
            if not ok:
                raise SystemExit("readcheck failed")
            print(f"OK readcheck passed ({len(report)} text items) -> {srt_path}")
            return srt_path

        buf = np.zeros((h, w, 4), dtype=np.uint8)
        canvas = Canvas(w, h, buf=buf)

        if still_t is not None:
            self.render_frame(canvas, float(still_t), frame_idx=int(still_t * fps))
            still_png = os.path.splitext(out_mp4)[0] + "_still.png"
            Image.fromarray(buf, mode="RGBA").convert("RGB").save(still_png)
            print(still_png)
            return still_png

        with tempfile.TemporaryDirectory(prefix="movipy_") as tmpdir:
            wav_path = os.path.join(tmpdir, "mix.wav")
            raw_mp4 = os.path.join(tmpdir, "raw.mp4")
            self.build_audio(wav_path, tts_mode=tts)

            exe = _ffmpeg_exe()
            enc_args = detect_encoder(mode=mode)
            total_frames = max(1, int(round(self.dur * fps)))

            cmd_v = [
                exe,
                "-y",
                "-loglevel",
                "error",
                "-f",
                "rawvideo",
                "-vcodec",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-s",
                f"{w}x{h}",
                "-r",
                str(fps),
                "-i",
                "-",
                *enc_args,
                raw_mp4,
            ]
            proc = subprocess.Popen(cmd_v, stdin=subprocess.PIPE)
            assert proc.stdin is not None
            try:
                for i in range(total_frames):
                    t = i / fps
                    self.render_frame(canvas, t, frame_idx=i)
                    proc.stdin.write(buf.tobytes())
                proc.stdin.close()
            finally:
                rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"ffmpeg video pipe failed with exit code {rc}")

            # Two-pass or direct loudnorm -14 LUFS mux
            ln = _measure_loudnorm(exe, wav_path)
            cmd_mux = [
                exe,
                "-y",
                "-loglevel",
                "error",
                "-i",
                raw_mp4,
                "-i",
                wav_path,
                "-filter_complex",
                f"[1:a]{ln},aresample=48000[a]",
                "-map",
                "0:v",
                "-map",
                "[a]",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                "-shortest",
                out_mp4,
            ]
            r2 = subprocess.run(cmd_mux, capture_output=True, text=True)
            if r2.returncode != 0:
                raise RuntimeError(f"ffmpeg mux failed: {r2.stderr}")

        print(f"{out_mp4} ({w}x{h} @ {fps}fps, {self.dur:.1f}s)")
        return out_mp4

    def cli(self, default_out: str | None = None) -> str:
        ap = argparse.ArgumentParser(description=f"{self.title_en} ({self.style})")
        g = ap.add_mutually_exclusive_group()
        g.add_argument("--draft", action="store_true", help="854x480 @ 15fps ultrafast")
        g.add_argument("--hd", action="store_true", help="1920x1080 @ 24fps (default)")
        ap.add_argument("--tts", default="none", choices=("none", "edge", "kokoro"))
        ap.add_argument("--out", default=default_out or f"out/{self.style}.mp4")
        ap.add_argument("--still", type=float, default=None, help="Render single PNG frame at t seconds")
        ap.add_argument("--check", action="store_true", help="Verify Hindi/English reading time & SRT")
        a = ap.parse_args()
        mode = "draft" if a.draft else "hd"
        return self.render(a.out, mode=mode, tts=a.tts, still_t=a.still, check_only=a.check)


def _measure_loudnorm(exe: str, wav_path: str) -> str:
    import json as _json
    import re as _re

    r = subprocess.run(
        [exe, "-hide_banner", "-nostats", "-i", wav_path, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    m = _re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, _re.S)
    if not m:
        return "loudnorm=I=-14:TP=-1.2:LRA=11"
    try:
        j = _json.loads(m.group(0))
        if any(k in str(j.get("input_i", "")) for k in ("inf", "nan")):
            return "anull"
        return (
            f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
            f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
        )
    except Exception:
        return "loudnorm=I=-14:TP=-1.2:LRA=11"
