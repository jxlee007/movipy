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


def detect_encoder(mode: str = "hd", dur: float = 12.0) -> list[str]:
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
        if mode == "draft":
            return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-maxrate", "2200k", "-bufsize", "4400k", "-pix_fmt", "yuv420p"]
        # Keep total file size safely < 28 MiB across all film durations (including ~114s opuses)
        target_kbps = min(4500, max(1200, int((25.0 * 8192.0) / max(10.0, float(dur))) - 192))
        return [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "23",
            "-maxrate",
            f"{target_kbps}k",
            "-bufsize",
            f"{target_kbps * 2}k",
            "-profile:v",
            "high",
            "-level",
            "4.1",
            "-pix_fmt",
            "yuv420p",
        ]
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
    still_t: float | None = None
    silence_windows: list[tuple[float, float]] = field(default_factory=list)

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

    def hit(self, kind: str, at: float, gain: float = 0.8, pan: float = 0.0, **kwargs) -> "Film":
        self.foley.append((kind, float(at), float(gain), float(pan), kwargs))
        return self

    def silence(self, t0: float, t1: float) -> "Film":
        self.silence_windows.append((float(t0), float(t1)))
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
                ui.draw_caption(c, self.preset.slug, cue["hi"], cue["en"], bg=self.preset.bg, border=self.preset.accent)
        c.sync_to_buf()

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

        for item in self.foley:
            kind, at, gain, pan = item[:4]
            kw = item[4] if len(item) > 4 else {}
            fn = getattr(sfx, kind, None)
            if callable(fn):
                sfx.add(bed, fn(**kw), at=at, gain=gain, pan=pan)

        voice = synthesize_cues(self.cues, dur=self.dur, mode=tts_mode)
        if voice is not None:
            bed = sfx.duck_speech_band(bed, voice, db=-10.0)
            sfx.add(bed, voice, at=0.0, gain=1.0, pan=0.0)

        for t0, t1 in self.silence_windows:
            s0 = max(0, int(round(t0 * sfx.SR)))
            s1 = min(n_samples, int(round(t1 * sfx.SR)))
            ramp = min(int(0.008 * sfx.SR), max(1, (s1 - s0) // 4))
            if s1 > s0:
                bed[s0 : s0 + ramp] *= np.linspace(1.0, 0.0, ramp, dtype=np.float32)[:, None]
                bed[s0 + ramp : s1 - ramp] = 0.0
                bed[max(s0, s1 - ramp) : s1] *= np.linspace(0.0, 1.0, min(ramp, s1 - max(s0, s1 - ramp)), dtype=np.float32)[:, None]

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
            enc_args = detect_encoder(mode=mode, dur=self.dur)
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
        ap.add_argument("--still", default=None, help="Render single PNG frame at t seconds or 'auto'")
        ap.add_argument("--check", action="store_true", help="Verify Hindi/English reading time & SRT")
        a = ap.parse_args()
        mode = "draft" if a.draft else "hd"
        still_val: float | None = None
        if a.still is not None:
            if str(a.still).lower() == "auto":
                if self.still_t is not None:
                    still_val = float(self.still_t)
                else:
                    sj = os.path.join("styles", self.style, "style.json")
                    still_val = round(self.dur * 0.52, 2)
                    if os.path.isfile(sj):
                        try:
                            import json as _json
                            fs = _json.loads(open(sj, encoding="utf-8").read()).get("frame_sec")
                            if fs is not None and float(fs) <= self.dur:
                                still_val = float(fs)
                        except Exception:
                            pass
            else:
                still_val = float(a.still)
        return self.render(a.out, mode=mode, tts=a.tts, still_t=still_val, check_only=a.check)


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
