"""Core Film & Scene orchestrator: single-buffer RGBA pipe -> FFmpeg + mastered audio + Hindi/English SRT."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from typing import Any, Callable
import math

import numpy as np
from PIL import Image

from . import gl3d, telemetry, ui
from .audio import sfx, synth
from .canvas import Canvas
from .checks import qc, readcheck, srt
from .presets import StylePreset, get_preset
from .presets.families import render_style_frame
from .tts import synthesize_cues

_HW_PROBED: dict[tuple[int, int, str], str] = {}


def _ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def _probe_hw_encoder(exe: str, cand: str, w: int, h: int, fps: int = 24) -> bool:
    """Probe a hardware encoder using the exact rawvideo rgba input pipe and geometry."""
    vf_args: list[str] = []
    if cand == "h264_vaapi":
        vf_args = ["-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload"]
    frame_bytes = b"\x00" * (w * h * 4)
    cmd = [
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
        *vf_args,
        "-frames:v",
        "1",
        "-c:v",
        cand,
        "-pix_fmt",
        "nv12" if cand == "h264_vaapi" else "yuv420p",
        "-f",
        "null",
        "-",
    ]
    try:
        probe = subprocess.run(cmd, input=frame_bytes, capture_output=True, timeout=6)
        return probe.returncode == 0
    except Exception:
        return False


def detect_encoder(
    mode: str = "hd",
    dur: float = 12.0,
    w: int | None = None,
    h: int | None = None,
    fps: int = 24,
) -> list[str]:
    """Probe hardware H.264 encoders against the exact rgba pipe geometry, falling back to libx264."""
    tw, th = (w, h) if (w and h) else ((854, 480) if mode == "draft" else (1920, 1080))
    cache_key = (int(tw), int(th), "rgba")
    exe = _ffmpeg_exe()
    if cache_key not in _HW_PROBED:
        chosen = "libx264"
        try:
            r = subprocess.run([exe, "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=5)
            out = r.stdout
            cands = ["h264_videotoolbox", "h264_qsv", "h264_nvenc"]
            if os.environ.get("MOVIPY_ENABLE_VAAPI") == "1":
                cands.append("h264_vaapi")
            for cand in cands:
                if cand in out and _probe_hw_encoder(exe, cand, int(tw), int(th), fps=fps):
                    chosen = cand
                    break
        except Exception:
            chosen = "libx264"
        _HW_PROBED[cache_key] = chosen

    enc = _HW_PROBED[cache_key]
    if enc == "libx264":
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
    if enc == "h264_vaapi":
        return ["-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload", "-c:v", enc]
    return ["-c:v", enc, "-pix_fmt", "yuv420p"]


SUBS_MODES: tuple[str, ...] = ("burn", "srt", "both")


def resolve_subs_mode(
    subs: str = "burn",
    passes: str | list[str] | tuple[str, ...] | None = None,
    force_clean: bool = False,
) -> str:
    """Resolve effective subtitle mode, auto-forcing clean plate ('srt') for passes/storyboard/slice_grid."""
    if force_clean or (passes is not None and bool(passes)):
        return "srt"
    mode = str(subs or "burn").strip().lower()
    if mode not in SUBS_MODES:
        raise ValueError(f"Invalid subs mode {subs!r}; expected one of {SUBS_MODES}")
    return mode


def equal_power_gains(n: int) -> tuple[list[float], list[float]]:
    """Return equal-power (fade_in, fade_out) cosine/sine gain curves satisfying in^2 + out^2 == 1."""
    count = max(1, int(n))
    if count == 1:
        return [1.0], [0.0]
    fade_in: list[float] = []
    fade_out: list[float] = []
    for i in range(count):
        theta = (i / (count - 1)) * (math.pi * 0.5)
        fade_in.append(math.sin(theta))
        fade_out.append(math.cos(theta))
    return fade_in, fade_out


def apply_equal_power_crossfade(
    buf: np.ndarray,
    cut_sample: int,
    fade_samples: int,
    lead_samples: int = 0,
) -> None:
    """Apply an equal-power sin/cos crossfade across a scene cut boundary without a 3 dB dip."""
    n = len(buf)
    if n <= 2 or fade_samples <= 1:
        return
    half = fade_samples // 2
    s0 = max(0, min(n - 2, int(cut_sample - lead_samples - half)))
    s1 = max(s0 + 2, min(n, s0 + fade_samples))
    length = s1 - s0
    if length < 2:
        return
    theta = np.linspace(0.0, np.pi * 0.5, length, dtype=np.float32)
    # Sum of out-going cos and in-coming sin maintains constant energy envelope on ambience
    g_out = np.cos(theta)[:, None]
    g_in = np.sin(theta)[:, None]
    seg_arr = buf[s0:s1]
    seg_out = seg_arr * g_out
    seg_in = seg_arr * g_in
    # Recombine with equal-power weighting across the transition window
    buf[s0:s1] = np.sqrt(np.clip(seg_out * seg_out + seg_in * seg_in, 0.0, None)) * np.sign(seg_arr)


@dataclass
class StoryMotif:
    """Recurring visual motif parameter evolving across scenes from Act 1 to Act 3."""

    name: str
    start: float = 0.0
    end: float = 1.0
    description: str = ""
    values: dict[str, float] | None = None

    def value_at(self, progress: float, shot_id: str | None = None) -> float:
        if shot_id is not None and self.values and shot_id in self.values:
            return float(self.values[shot_id])
        u = max(0.0, min(1.0, float(progress)))
        return float(self.start + (self.end - self.start) * u)


@dataclass
class Scene:
    name: str
    dur: float
    draw: Callable[[Canvas, float, float], None] | None = None
    hi: str = ""
    en: str = ""
    shot_id: str | None = None
    shot_size: str | None = None
    incoming_state: str | None = None
    visual_turn: str | None = None
    outgoing_state: str | None = None
    motifs: dict[str, Any] | None = None
    audio_lead_sec: float = 0.0
    score: list[tuple] | None = None
    foley: list[tuple] | None = None
    seed: int | None = None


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
    motifs: dict[str, StoryMotif] = field(default_factory=dict)
    draw_fn: Callable[[Canvas, float, float], None] | None = None
    credit: str = ""
    still_t: float | None = None
    silence_windows: list[tuple[float, float]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.preset: StylePreset = get_preset(self.style)
        if self.fps is None:
            self.fps = self.preset.fps

    def motif(
        self,
        name: str,
        start: float = 0.0,
        end: float = 1.0,
        description: str = "",
        values: dict[str, float] | None = None,
    ) -> "Film":
        self.motifs[name] = StoryMotif(name=name, start=start, end=end, description=description, values=values)
        return self

    def scene(
        self,
        name: str,
        dur: float,
        draw: Callable[[Canvas, float, float], None] | None = None,
        hi: str = "",
        en: str = "",
        shot_id: str | None = None,
        shot_size: str | None = None,
        incoming_state: str | None = None,
        visual_turn: str | None = None,
        outgoing_state: str | None = None,
        motifs: dict[str, Any] | None = None,
        audio_lead_sec: float = 0.0,
        score: list[tuple] | None = None,
        foley: list[tuple] | None = None,
        seed: int | None = None,
    ) -> "Film":
        self.scenes.append(
            Scene(
                name=name,
                dur=dur,
                draw=draw,
                hi=hi,
                en=en,
                shot_id=shot_id,
                shot_size=shot_size,
                incoming_state=incoming_state,
                visual_turn=visual_turn,
                outgoing_state=outgoing_state,
                motifs=motifs,
                audio_lead_sec=float(audio_lead_sec),
                score=score,
                foley=foley,
                seed=seed,
            )
        )
        return self

    def scene_boundaries(self) -> list[tuple[Scene, float, float, float, float]]:
        """Return (scene, vis_start, vis_end, audio_start, audio_end) clamping J-cuts on Scene 0 to 0.0."""
        out: list[tuple[Scene, float, float, float, float]] = []
        acc = 0.0
        for idx, sc in enumerate(self.scenes):
            vis_start = acc
            vis_end = acc + float(sc.dur)
            lead = float(sc.audio_lead_sec or 0.0)
            audio_start = max(0.0, vis_start - lead) if idx == 0 else max(0.0, min(self.dur, vis_start - lead))
            audio_end = max(audio_start, min(self.dur, vis_end))
            out.append((sc, vis_start, vis_end, audio_start, audio_end))
            acc = vis_end
        return out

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

    def render_frame(
        self,
        c: Canvas,
        t: float,
        frame_idx: int = 0,
        strict: bool = False,
        subs: str = "burn",
    ) -> None:
        eff_subs = resolve_subs_mode(subs)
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
                        render_style_frame(c, self.preset, t, self.dur, frame_idx=frame_idx, strict=strict)
                    break
                acc += sc.dur
        else:
            render_style_frame(c, self.preset, t, self.dur, frame_idx=frame_idx, strict=strict)

        # Bilingual title plate during opening when using pure preset mode (suppressed on clean plates)
        if eff_subs in ("burn", "both") and t <= 5.6 and not self.draw_fn and not self.scenes:
            ui.title_card(c, self.title_hi, self.title_en, t, t0=0.0, t1=5.6, accent=self.preset.accent, bg=self.preset.bg, ink=self.preset.fg)

        if eff_subs in ("burn", "both"):
            cue = self._active_cue(t)
            if cue is not None:
                if self.preset.motif == "angular_ninja":
                    ui.skewed_subtitle_plate(c, cue["hi"], cue["en"], bg=self.preset.bg, border="#0B0C10", accent=self.preset.accent)
                elif self.preset.motif == "twilight_cape":
                    ui.twilight_subtitle_plate(c, cue["hi"], cue["en"], bg=self.preset.bg, accent=self.preset.accent, rim=self.preset.alt)
                else:
                    ui.draw_caption(c, self.preset.slug, cue["hi"], cue["en"], bg=self.preset.bg, border=self.preset.accent)
        c.sync_to_buf()

    def build_audio(self, wav_path: str, tts_mode: str = "none", strict: bool = False) -> None:
        n_samples = max(1, int(round(self.dur * sfx.SR)))
        boundaries = self.scene_boundaries()
        all_score = list(self.score)
        for sc, _vs, _ve, aud_start, _ae in boundaries:
            if sc.score:
                for ev in sc.score:
                    shifted_t = max(0.0, aud_start + float(ev[0]))
                    all_score.append((shifted_t, *ev[1:]))

        if all_score:
            music = synth.render_score(all_score, dur=self.dur, strict=strict)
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
            music = synth.render_score(auto_score, dur=self.dur, strict=strict)

        bed = np.zeros((n_samples, 2), dtype=np.float32)
        m_len = min(n_samples, len(music))
        bed[:m_len] += music[:m_len] * 0.72

        for item in self.foley:
            kind, at, gain, pan = item[:4]
            kw = item[4] if len(item) > 4 else {}
            fn = getattr(sfx, kind, None)
            if callable(fn):
                sfx.add(bed, fn(**kw), at=at, gain=gain, pan=pan)

        # Scene-scoped foley respects J/L-cut audio_lead_sec clamped on Scene 0 to 0.0
        for sc, _vs, _ve, aud_start, _ae in boundaries:
            if sc.foley:
                for item in sc.foley:
                    kind, rel_at, gain, pan = item[:4]
                    kw = item[4] if len(item) > 4 else {}
                    fn = getattr(sfx, kind, None)
                    if callable(fn):
                        sfx.add(bed, fn(**kw), at=max(0.0, aud_start + float(rel_at)), gain=gain, pan=pan)

        # Apply equal-power sin/cos crossfades across scene cuts with non-zero J/L-cut lead
        for idx, (sc, vis_start, _vis_end, aud_start, _ae) in enumerate(boundaries):
            if idx == 0:
                continue
            lead = float(sc.audio_lead_sec or 0.0)
            if abs(lead) > 1e-4:
                fade_sec = min(1.0, max(0.08, abs(lead)))
                apply_equal_power_crossfade(
                    bed,
                    cut_sample=int(round(vis_start * sfx.SR)),
                    fade_samples=int(round(fade_sec * sfx.SR)),
                    lead_samples=int(round((vis_start - aud_start) * sfx.SR)),
                )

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

    def run_check(
        self,
        w: int = 854,
        h: int = 480,
        step: float = 0.10,
        strict: bool = True,
    ) -> tuple[bool, list[str]]:
        buf = np.zeros((h, w, 4), dtype=np.uint8)
        c = Canvas(w, h, buf=buf)
        samples: list[tuple[float, list[dict]]] = []
        t = 0.0
        idx = 0
        while t <= self.dur + 1e-6:
            self.render_frame(c, min(t, self.dur), frame_idx=idx, strict=strict)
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
        strict: bool = False,
        check_step: float = 0.10,
        exact_check: bool = False,
        subs: str = "burn",
        passes: str | list[str] | tuple[str, ...] | None = None,
        force_clean: bool = False,
    ) -> str:
        eff_subs = resolve_subs_mode(subs, passes=passes, force_clean=force_clean)
        w, h, fps = (854, 480, 15) if mode == "draft" else (1920, 1080, self.fps or 24)
        out_dir = os.path.dirname(os.path.abspath(out_mp4))
        os.makedirs(out_dir, exist_ok=True)
        srt_path = os.path.splitext(out_mp4)[0] + ".srt"
        if self.cues and (eff_subs in ("srt", "both") or subs == "burn"):
            srt.write_srt(self.cues, srt_path)

        if check_only:
            cw, ch = (1920, 1080) if exact_check else (854, 480)
            cstep = (1.0 / fps) if exact_check else float(check_step)
            ok, report = self.run_check(w=cw, h=ch, step=cstep, strict=strict)
            for line in report:
                print(line)
            if not ok:
                raise SystemExit("readcheck failed")
            print(f"OK readcheck passed ({len(report)} text items, {cw}x{ch} @ step={cstep:.3f}s) -> {srt_path}")
            return srt_path

        buf = np.zeros((h, w, 4), dtype=np.uint8)
        canvas = Canvas(w, h, buf=buf)

        req_passes = gl3d.parse_passes(passes)
        trun = telemetry.TelemetryRun(out_mp4, style=self.preset.slug, mode=mode)
        trun.set_meta(
            subs_mode=eff_subs,
            passes=",".join(req_passes) if req_passes else None,
            depth_backend=gl3d.depth_backend(),
            resolution=f"{w}x{h}",
            fps=fps,
            dur=self.dur,
        )

        if still_t is not None:
            try:
                with trun.phase("render_still", t=round(float(still_t), 3)):
                    telemetry.set_context(frame=int(still_t * fps), t=round(float(still_t), 3), shot_id="still", seed=gl3d.shot_seed_value(42, "still"))
                    self.render_frame(canvas, float(still_t), frame_idx=int(still_t * fps), strict=strict, subs=eff_subs)
                    still_png = os.path.splitext(out_mp4)[0] + "_still.png"
                    Image.fromarray(buf, mode="RGBA").convert("RGB").save(still_png)
                    if req_passes:
                        import json as _json

                        sid = "still"
                        seed_val = gl3d.shot_seed_value(42, sid)
                        pass_maps = gl3d.render_passes_for_frame(buf, req_passes, shot_seed=seed_val)
                        pass_files: dict[str, str] = {}
                        stem = os.path.splitext(out_mp4)[0]
                        for pname, parr in pass_maps.items():
                            pfile = f"{stem}_{pname}.png"
                            Image.fromarray(parr).save(pfile)
                            pass_files[pname] = pfile
                        manifest = {
                            "shot_id": sid,
                            "shot_seed": seed_val,
                            "subs_mode": eff_subs,
                            "clean_plate": True,
                            "depth_backend": gl3d.depth_backend(),
                            "passes": pass_files,
                        }
                        with open(f"{stem}_passes.json", "w", encoding="utf-8") as mf:
                            _json.dump(manifest, mf, indent=2)
                if canvas.render_flags:
                    trun.set_meta(render_flags=sorted(canvas.render_flags))
                trun.finish(status="ok")
            except BaseException as exc:
                trun.capture_exception(exc)
                trun.finish(status="fail")
                raise
            print(still_png)
            return still_png

        sampled_frames: list[np.ndarray] = []
        pixel_gates: list[dict] = []
        scene_spans = [
            (
                vs,
                ve,
                sc.shot_id or sc.name or f"shot_{idx + 1:02d}",
                int(sc.seed) if sc.seed is not None else gl3d.shot_seed_value(42, sc.shot_id or sc.name or f"shot_{idx + 1:02d}"),
            )
            for idx, (sc, vs, ve, _as, _ae) in enumerate(self.scene_boundaries())
        ]
        try:
            with tempfile.TemporaryDirectory(prefix="movipy_") as tmpdir:
                wav_path = os.path.join(tmpdir, "mix.wav")
                raw_mp4 = os.path.join(tmpdir, "raw.mp4")

                with trun.phase("contracts", strict=strict, motif=self.preset.motif, sound_role=self.preset.sound_role):
                    trun.record_event("contracts", style=self.preset.slug, motif=self.preset.motif, sound_role=self.preset.sound_role, scenes=len(self.scenes))

                with trun.phase("build_audio", tts=tts):
                    self.build_audio(wav_path, tts_mode=tts, strict=strict)

                with trun.phase("env_probe"):
                    exe = _ffmpeg_exe()
                    enc_args = detect_encoder(mode=mode, dur=self.dur, w=w, h=h, fps=fps)
                    trun.record_event("encoder", exe=exe, args=enc_args[:4])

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
                stderr_ring = telemetry.TailRingBuffer(maxlen=25)
                sample_stride = max(1, fps // 2)
                mid_idx = total_frames // 2
                mid_frame: np.ndarray | None = None
                span_idx = 0
                n_spans = len(scene_spans)

                with trun.phase("render_loop", total_frames=total_frames):
                    proc = subprocess.Popen(cmd_v, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                    assert proc.stdin is not None
                    if proc.stderr is not None:
                        stderr_ring.start_reader(proc.stderr)
                    try:
                        for i in range(total_frames):
                            t = i / fps
                            while span_idx + 1 < n_spans and t >= scene_spans[span_idx][1]:
                                span_idx += 1
                            if n_spans:
                                _vs, _ve, cur_sid, cur_seed = scene_spans[span_idx]
                            else:
                                cur_sid, cur_seed = None, None
                            telemetry.set_context(frame=i, t=round(t, 3), shot_id=cur_sid, seed=cur_seed)
                            f_t0 = time.perf_counter()
                            self.render_frame(canvas, t, frame_idx=i, strict=strict, subs=eff_subs)
                            dt_ms = (time.perf_counter() - f_t0) * 1000.0
                            luma_val: float | None = None
                            if i % sample_stride == 0:
                                sub = buf[::8, ::8, :3]
                                sampled_frames.append(sub.copy())
                                luma_val = float(sub[::4, ::4, :].mean())
                            if i == mid_idx:
                                mid_frame = buf[:, :, :3].copy()
                            trun.frame_stats.record(i, t, dt_ms, luma=luma_val)
                            try:
                                proc.stdin.write(buf.tobytes())
                            except BrokenPipeError:
                                break
                    finally:
                        try:
                            if not proc.stdin.closed:
                                proc.stdin.close()
                        except (BrokenPipeError, OSError):
                            pass
                        rc = proc.wait()
                        stderr_ring.join(timeout=1.0)
                    if rc != 0:
                        tail = stderr_ring.lines()
                        trun.set_ffmpeg_tail(tail)
                        raise RuntimeError(f"ffmpeg video pipe failed with exit code {rc}: " + " | ".join(tail[-5:]))

                # Two-pass or direct loudnorm -14 LUFS mux
                with trun.phase("mux"):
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
                        tail = telemetry.tail_lines(r2.stderr)
                        trun.set_ffmpeg_tail(tail)
                        raise RuntimeError("ffmpeg mux failed: " + "\n".join(tail))

                if mid_frame is not None:
                    pixel_gates.append(qc.check_blank_or_nan(mid_frame))
                    pixel_gates.append(
                        qc.check_palette_drift(
                            mid_frame,
                            (self.preset.bg, self.preset.fg, self.preset.accent, self.preset.alt),
                        )
                    )
                if sampled_frames:
                    pixel_gates.append(qc.check_dead_frames(sampled_frames, fps=fps / sample_stride))

                with trun.phase("run_media_qc"):
                    report = qc.run_media_qc(
                        out_mp4,
                        slug=self.preset.slug,
                        expected_dur=self.dur,
                        expected_w=w,
                        expected_h=h,
                        expect_audio=True,
                        expect_pix_fmt="yuv420p",
                        fg_hex=self.preset.fg,
                        bg_hex=self.preset.bg,
                        extra_gates=pixel_gates,
                        ffmpeg_exe=exe,
                    )
                    if canvas.render_flags:
                        report["render_flags"] = sorted(canvas.render_flags)
                        trun.set_meta(render_flags=report["render_flags"])
                    report["subs_mode"] = eff_subs
                    if req_passes:
                        import json as _json

                        passes_dir = os.path.join(out_dir, "passes", self.preset.slug)
                        os.makedirs(passes_dir, exist_ok=True)
                        manifest_shots = []
                        for idx, (sc, vs, ve, _as, _ae) in enumerate(self.scene_boundaries()):
                            t_mid = min(self.dur - 1e-3, max(0.0, 0.5 * (vs + ve)))
                            sid = sc.shot_id or sc.name or f"shot_{idx + 1:02d}"
                            seed_val = int(sc.seed) if sc.seed is not None else gl3d.shot_seed_value(42, sid)
                            self.render_frame(canvas, t_mid, frame_idx=int(t_mid * fps), strict=strict, subs="srt")
                            pass_maps = gl3d.render_passes_for_frame(buf, req_passes, shot_seed=seed_val)
                            saved_paths: dict[str, str] = {}
                            for pname, parr in pass_maps.items():
                                dest = os.path.join(passes_dir, f"{sid}_{pname}.png")
                                Image.fromarray(parr).save(dest)
                                saved_paths[pname] = dest
                            manifest_shots.append({"shot_id": sid, "shot_seed": seed_val, "t": round(t_mid, 3), "files": saved_paths})
                        manifest_path = os.path.join(passes_dir, "manifest.json")
                        with open(manifest_path, "w", encoding="utf-8") as mf:
                            _json.dump(
                                {
                                    "style": self.preset.slug,
                                    "subs_mode": eff_subs,
                                    "clean_plate": True,
                                    "depth_backend": gl3d.depth_backend(),
                                    "passes": req_passes,
                                    "shots": manifest_shots,
                                },
                                mf,
                                indent=2,
                            )
                        report["passes_manifest"] = manifest_path
                    qc_path = os.path.join(out_dir, "qc", f"{self.preset.slug}.json")
                    qc.write_qc_report(report, qc_path)
                    trun.set_qc_link(qc_path, report["status"], report.get("failed_gates"))
                    if report["status"] == "FAIL":
                        msg = f"QC failed for {self.preset.slug}: {report['failed_gates']}"
                        if strict:
                            raise RuntimeError(msg)
                        print(f"WARN {msg}", file=sys.stderr)
            trun.finish(status="fail" if report["status"] == "FAIL" else "ok")
        except BaseException as exc:
            trun.capture_exception(exc)
            trun.finish(status="fail")
            raise

        print(f"{out_mp4} ({w}x{h} @ {fps}fps, {self.dur:.1f}s, subs={eff_subs})")
        return out_mp4

    def cli(self, default_out: str | None = None) -> str:
        ap = argparse.ArgumentParser(description=f"{self.title_en} ({self.style})")
        g = ap.add_mutually_exclusive_group()
        g.add_argument("--draft", action="store_true", help="854x480 @ 15fps ultrafast")
        g.add_argument("--hd", action="store_true", help="1920x1080 @ 24fps (default)")
        ap.add_argument("--tts", default="none", choices=("none", "edge", "kokoro"))
        ap.add_argument("--subs", default="burn", choices=SUBS_MODES, help="burn | srt | both (auto-forces srt when --passes is set)")
        ap.add_argument("--passes", default=None, help="Optional conditioning passes (e.g. depth,canny); auto-forces clean plate (--subs srt)")
        ap.add_argument("--out", default=default_out or f"out/{self.style}.mp4")
        ap.add_argument("--still", default=None, help="Render single PNG frame at t seconds or 'auto'")
        ap.add_argument("--check", action="store_true", help="Verify Hindi/English reading time & SRT")
        ap.add_argument("--strict", action="store_true", help="Fail loudly on generic motifs, unknown instruments, or QC failures")
        ap.add_argument("--step", type=float, default=0.10, help="readcheck sample interval in seconds (default 0.10)")
        ap.add_argument("--exact", action="store_true", help="Run readcheck at full 1920x1080 and 1/fps step")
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
        return self.render(
            a.out,
            mode=mode,
            tts=a.tts,
            still_t=still_val,
            check_only=a.check,
            strict=bool(a.strict or (a.check and a.exact)),
            check_step=a.step,
            exact_check=bool(a.exact),
            subs=a.subs,
            passes=a.passes,
        )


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
