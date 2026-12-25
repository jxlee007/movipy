"""Unified quality-control gates for Movipy renders (stdlib media checks + optional NumPy pixel checks)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Sequence


def _hex_to_rgb(color: str | tuple[int, ...]) -> tuple[int, int, int]:
    if isinstance(color, (tuple, list)):
        return int(color[0]), int(color[1]), int(color[2])
    s = str(color).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) < 6:
        return (255, 255, 255)
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _rel_luminance(rgb: tuple[int, int, int]) -> float:
    def _chan(v: int) -> float:
        x = max(0.0, min(1.0, v / 255.0))
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _chan(r) + 0.7152 * _chan(g) + 0.0722 * _chan(b)


def contrast_ratio(fg: str | tuple[int, ...], bg: str | tuple[int, ...]) -> float:
    """Compute WCAG 2.1 contrast ratio between foreground and background colors."""
    l1 = _rel_luminance(_hex_to_rgb(fg))
    l2 = _rel_luminance(_hex_to_rgb(bg))
    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)
    return round((hi + 0.05) / (lo + 0.05), 3)


def check_text_contrast(
    fg: str | tuple[int, ...],
    bg: str | tuple[int, ...],
    min_ratio: float = 4.5,
) -> dict[str, Any]:
    ratio = contrast_ratio(fg, bg)
    ok = ratio >= min_ratio
    return {
        "gate": "text_contrast",
        "status": "PASS" if ok else "FAIL",
        "ratio": ratio,
        "min_ratio": min_ratio,
        "detail": f"contrast={ratio:.2f}:1 (min {min_ratio:.1f}:1)",
    }


def check_blank_or_nan(frame: Any, min_std: float = 1.5) -> dict[str, Any]:
    """Verify a frame array has finite values and non-trivial visual variance."""
    import numpy as np

    arr = np.asarray(frame)
    if arr.size == 0:
        return {"gate": "blank_or_nan", "status": "FAIL", "detail": "empty frame buffer"}
    rgb = arr[:, :, :3].astype(np.float32) if arr.ndim == 3 else arr.astype(np.float32)
    if not np.isfinite(rgb).all():
        return {"gate": "blank_or_nan", "status": "FAIL", "detail": "NaN or Inf detected in frame"}
    std = float(np.std(rgb))
    mean = float(np.mean(rgb))
    ok = std >= min_std
    return {
        "gate": "blank_or_nan",
        "status": "PASS" if ok else "FAIL",
        "mean": round(mean, 2),
        "std": round(std, 2),
        "detail": f"mean={mean:.1f} std={std:.2f} (min_std {min_std:.2f})",
    }


def check_dead_frames(frames: Sequence[Any], fps: float = 24.0, max_freeze_sec: float = 1.5) -> dict[str, Any]:
    """Detect unintended frozen frame runs using SHA-256 digests of sampled frames."""
    if not frames:
        return {"gate": "dead_frames", "status": "FAIL", "detail": "no frames supplied"}
    max_run = 1
    cur_run = 1
    prev_h: str | None = None
    for fr in frames:
        raw = fr.tobytes() if hasattr(fr, "tobytes") else bytes(fr)
        h = hashlib.sha256(raw).hexdigest()
        if h == prev_h:
            cur_run += 1
            if cur_run > max_run:
                max_run = cur_run
        else:
            cur_run = 1
            prev_h = h
    freeze_sec = max_run / max(1.0, float(fps))
    ok = freeze_sec <= max_freeze_sec
    return {
        "gate": "dead_frames",
        "status": "PASS" if ok else "FAIL",
        "max_identical_frames": max_run,
        "max_freeze_sec": round(freeze_sec, 3),
        "limit_sec": max_freeze_sec,
        "detail": f"max_freeze={freeze_sec:.2f}s ({max_run} identical frames, limit {max_freeze_sec:.2f}s)",
    }


def check_palette_drift(
    frame: Any,
    palette: Sequence[str | tuple[int, ...]],
    max_mean_dist: float = 78.0,
) -> dict[str, Any]:
    """Verify frame pixels stay within an acceptable mean RGB distance of declared style palette colors."""
    import numpy as np

    if not palette:
        return {"gate": "palette_drift", "status": "SKIP", "detail": "no palette provided"}
    arr = np.asarray(frame)
    rgb = arr[:, :, :3].reshape(-1, 3).astype(np.float32)
    # Downsample deterministically for fast CPU checking
    stride = max(1, len(rgb) // 4096)
    sample = rgb[::stride]
    pal = np.array([_hex_to_rgb(c) for c in palette], dtype=np.float32)
    # Distance from each sampled pixel to nearest palette color
    dists = np.sqrt(((sample[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2))
    mean_nearest = float(np.mean(np.min(dists, axis=1)))
    ok = mean_nearest <= max_mean_dist
    return {
        "gate": "palette_drift",
        "status": "PASS" if ok else "FAIL",
        "mean_nearest_rgb_dist": round(mean_nearest, 2),
        "limit": max_mean_dist,
        "detail": f"mean_nearest_dist={mean_nearest:.1f} (limit {max_mean_dist:.1f})",
    }


def _find_ffprobe() -> str:
    return shutil.which("ffprobe") or "ffprobe"


def _find_ffmpeg(exe: str | None = None) -> str:
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg") or "ffmpeg"


def ffprobe_assert(
    media_path: str,
    expected_dur: float | None = None,
    dur_tol_sec: float = 0.25,
    expected_w: int | None = None,
    expected_h: int | None = None,
    expect_audio: bool = True,
    expect_pix_fmt: str | None = "yuv420p",
    ffprobe_exe: str | None = None,
) -> dict[str, Any]:
    """Run ffprobe on a muxed output file and assert streams, geometry, pix_fmt, and duration."""
    if not os.path.isfile(media_path):
        return {
            "gate": "ffprobe_streams",
            "status": "FAIL",
            "detail": f"file not found: {media_path}",
            "duration_check": {"gate": "duration", "status": "FAIL", "detail": "file missing"},
        }
    probe = ffprobe_exe or _find_ffprobe()
    cmd = [
        probe,
        "-v",
        "error",
        "-show_format",
        "-show_streams",
        "-of",
        "json",
        media_path,
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    except FileNotFoundError:
        return {
            "gate": "ffprobe_streams",
            "status": "SKIP",
            "detail": "ffprobe binary not available",
            "duration_check": {"gate": "duration", "status": "SKIP", "detail": "ffprobe binary not available"},
        }
    except Exception as exc:
        return {
            "gate": "ffprobe_streams",
            "status": "FAIL",
            "detail": f"ffprobe failed: {exc}",
            "duration_check": {"gate": "duration", "status": "FAIL", "detail": "ffprobe failed"},
        }

    if res.returncode != 0:
        err = (res.stderr or "ffprobe error").strip()[:240]
        return {
            "gate": "ffprobe_streams",
            "status": "FAIL",
            "detail": err,
            "duration_check": {"gate": "duration", "status": "FAIL", "detail": err},
        }

    try:
        info = json.loads(res.stdout)
    except Exception as exc:
        return {
            "gate": "ffprobe_streams",
            "status": "FAIL",
            "detail": f"invalid ffprobe JSON: {exc}",
            "duration_check": {"gate": "duration", "status": "FAIL", "detail": "invalid ffprobe JSON"},
        }

    streams = info.get("streams") or []
    fmt = info.get("format") or {}
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    issues: list[str] = []

    if len(v_streams) < 1:
        issues.append("missing video stream")
    else:
        vs = v_streams[0]
        if expected_w is not None and int(vs.get("width") or 0) != int(expected_w):
            issues.append(f"width={vs.get('width')} != {expected_w}")
        if expected_h is not None and int(vs.get("height") or 0) != int(expected_h):
            issues.append(f"height={vs.get('height')} != {expected_h}")
        if expect_pix_fmt and str(vs.get("pix_fmt") or "") != expect_pix_fmt:
            issues.append(f"pix_fmt={vs.get('pix_fmt')} != {expect_pix_fmt}")

    if expect_audio and len(a_streams) < 1:
        issues.append("missing audio stream")

    try:
        actual_dur = float(fmt.get("duration"))
    except (TypeError, ValueError):
        actual_dur = -1.0

    dur_ok = actual_dur > 0.0
    dur_detail = f"duration={actual_dur:.3f}s"
    if not dur_ok:
        dur_detail = "invalid or missing duration"
    elif expected_dur is not None:
        diff = abs(actual_dur - float(expected_dur))
        dur_ok = diff <= dur_tol_sec
        dur_detail = f"duration={actual_dur:.3f}s expected={float(expected_dur):.3f}s (diff={diff:.3f}s tol={dur_tol_sec:.2f}s)"

    return {
        "gate": "ffprobe_streams",
        "status": "PASS" if not issues else "FAIL",
        "video_streams": len(v_streams),
        "audio_streams": len(a_streams),
        "codec_video": v_streams[0].get("codec_name") if v_streams else None,
        "codec_audio": a_streams[0].get("codec_name") if a_streams else None,
        "pix_fmt": v_streams[0].get("pix_fmt") if v_streams else None,
        "width": v_streams[0].get("width") if v_streams else None,
        "height": v_streams[0].get("height") if v_streams else None,
        "duration_sec": round(actual_dur, 4) if actual_dur >= 0 else None,
        "detail": "ok" if not issues else "; ".join(issues),
        "duration_check": {
            "gate": "duration",
            "status": "PASS" if dur_ok else "FAIL",
            "actual_sec": round(actual_dur, 4) if actual_dur >= 0 else None,
            "expected_sec": expected_dur,
            "detail": dur_detail,
        },
    }


def verify_loudness(
    media_path: str,
    target_lufs: float = -14.0,
    lufs_tol: float = 2.0,
    max_tp_db: float = -0.3,
    ffmpeg_exe: str | None = None,
) -> dict[str, Any]:
    """Verify final muxed integrated loudness (LUFS) and true peak (dBTP) via ffmpeg loudnorm."""
    if not os.path.isfile(media_path):
        return {"gate": "loudness_lufs", "status": "FAIL", "detail": f"file not found: {media_path}"}
    exe = _find_ffmpeg(ffmpeg_exe)
    cmd = [
        exe,
        "-hide_banner",
        "-nostats",
        "-i",
        media_path,
        "-vn",
        "-af",
        f"loudnorm=I={target_lufs}:TP=-1.2:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except Exception as exc:
        return {"gate": "loudness_lufs", "status": "FAIL", "detail": f"loudness probe failed: {exc}"}

    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.S)
    if not m:
        return {"gate": "loudness_lufs", "status": "SKIP", "detail": "no loudnorm JSON emitted (silent or no audio)"}
    try:
        j = json.loads(m.group(0))
        input_i_s = str(j.get("input_i", ""))
        input_tp_s = str(j.get("input_tp", ""))
        if any(tok in input_i_s.lower() for tok in ("inf", "nan")):
            return {"gate": "loudness_lufs", "status": "FAIL", "detail": f"silent/non-finite loudness input_i={input_i_s}"}
        input_i = float(input_i_s)
        input_tp = float(input_tp_s)
    except Exception as exc:
        return {"gate": "loudness_lufs", "status": "FAIL", "detail": f"failed parsing loudnorm output: {exc}"}

    ok_i = abs(input_i - target_lufs) <= lufs_tol
    ok_tp = input_tp <= max_tp_db
    ok = ok_i and ok_tp
    return {
        "gate": "loudness_lufs",
        "status": "PASS" if ok else "FAIL",
        "input_i": round(input_i, 2),
        "input_tp": round(input_tp, 2),
        "target_lufs": target_lufs,
        "detail": f"I={input_i:.2f} LUFS (target {target_lufs:.1f}±{lufs_tol:.1f}), TP={input_tp:.2f} dBTP (max {max_tp_db:.1f})",
    }


def summarize_qc(gates: Sequence[dict[str, Any]], slug: str = "", media_path: str = "") -> dict[str, Any]:
    """Aggregate individual gate results into a single serializable QC report."""
    statuses = [str(g.get("status", "SKIP")) for g in gates]
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "PASS" in statuses and all(s in ("PASS", "SKIP") for s in statuses):
        overall = "PASS"
    else:
        overall = "SKIP"
    return {
        "slug": slug,
        "media_path": media_path,
        "status": overall,
        "gates": list(gates),
        "failed_gates": [g.get("gate") for g in gates if g.get("status") == "FAIL"],
    }


def write_qc_report(report: dict[str, Any], out_path: str | Path) -> Path:
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def run_media_qc(
    media_path: str,
    slug: str = "",
    expected_dur: float | None = None,
    expected_w: int | None = None,
    expected_h: int | None = None,
    expect_audio: bool = True,
    expect_pix_fmt: str | None = "yuv420p",
    fg_hex: str | None = None,
    bg_hex: str | None = None,
    extra_gates: Sequence[dict[str, Any]] = (),
    ffmpeg_exe: str | None = None,
) -> dict[str, Any]:
    """Run stdlib ffmpeg/ffprobe QC checks plus any caller-provided frame/readcheck gates."""
    fp = ffprobe_assert(
        media_path,
        expected_dur=expected_dur,
        expected_w=expected_w,
        expected_h=expected_h,
        expect_audio=expect_audio,
        expect_pix_fmt=expect_pix_fmt,
    )
    dur_gate = fp.pop("duration_check", {"gate": "duration", "status": "SKIP", "detail": "missing"})
    gates: list[dict[str, Any]] = [fp, dur_gate]
    if expect_audio:
        gates.append(verify_loudness(media_path, ffmpeg_exe=ffmpeg_exe))
    if fg_hex and bg_hex:
        gates.append(check_text_contrast(fg_hex, bg_hex))
    gates.extend(extra_gates)
    return summarize_qc(gates, slug=slug, media_path=media_path)
