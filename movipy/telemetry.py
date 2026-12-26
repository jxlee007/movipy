"""Pure-stdlib, low-overhead render telemetry for Movipy.

Design goals:
- Zero third-party dependencies and zero boilerplate inside film scripts.
- Per-output `<out_dir>/telemetry/<stem>_summary.md` + `<stem>_trace.jsonl`
  so parallel `render-demos` workers never overwrite each other.
- Allocation-free happy-path frame loop (plain scalar stats, 1 aggregate record).
- Daemon-threaded `TailRingBuffer` (deque maxlen=25) to drain FFmpeg stderr without deadlocks.
- Strictly filtered & redacted `f_locals` (scalars only; never repr() frame buffers).
- Human progress goes to stderr so stdout keeps exact `{out_mp4}` / `{still_png}` output.
"""
from __future__ import annotations

import collections
import contextlib
import contextvars
import json
import math
import os
import re
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import Any, Iterator, Mapping

_SENSITIVE_KEY_RE = re.compile(r"(token|key|secret|password|auth)", re.IGNORECASE)
_RELEVANT_PATH_PARTS = ("movipy/", "films/", "styles/")
_MAX_STR_LEN = 80
_MAX_SEQ_LEN = 6
_MAX_LOCALS = 16
_MAX_STDERR_LINES = 25

class _ContextState:
    __slots__ = ("phase", "frame", "t", "shot_id", "seed")

    def __init__(
        self,
        phase: str | None = None,
        frame: int | None = None,
        t: float | None = None,
        shot_id: str | None = None,
        seed: int | None = None,
    ) -> None:
        self.phase = phase
        self.frame = frame
        self.t = t
        self.shot_id = shot_id
        self.seed = seed

    def snapshot(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.phase is not None:
            out["phase"] = self.phase
        if self.frame is not None:
            out["frame"] = self.frame
        if self.t is not None:
            out["t"] = self.t
        if self.shot_id is not None:
            out["shot_id"] = self.shot_id
        if self.seed is not None:
            out["seed"] = self.seed
        return out


_CURRENT_CTX: contextvars.ContextVar[_ContextState | None] = contextvars.ContextVar(
    "movipy_telemetry_ctx",
    default=None,
)


def _ensure_ctx() -> _ContextState:
    st = _CURRENT_CTX.get()
    if st is None:
        st = _ContextState()
        _CURRENT_CTX.set(st)
    return st


def set_context(**fields: Any) -> _ContextState:
    """Update the in-place slotted context struct without per-frame dict copying."""
    st = _ensure_ctx()
    for k, v in fields.items():
        if hasattr(st, k):
            setattr(st, k, v)
    return st


def current_context() -> dict[str, Any]:
    st = _CURRENT_CTX.get()
    return st.snapshot() if st is not None else {}


def _safe_scalar(val: Any, depth: int = 0) -> tuple[bool, Any]:
    if val is None or isinstance(val, (bool, int)):
        return True, val
    if isinstance(val, float):
        if math.isnan(val):
            return True, "NaN"
        if math.isinf(val):
            return True, "Inf" if val > 0 else "-Inf"
        return True, round(val, 4)
    if isinstance(val, str):
        if len(val) > _MAX_STR_LEN:
            return True, val[: _MAX_STR_LEN - 1] + "…"
        return True, val
    if depth == 0 and isinstance(val, (tuple, list)) and len(val) <= _MAX_SEQ_LEN:
        items: list[Any] = []
        for el in val:
            ok, safe_el = _safe_scalar(el, depth=1)
            if not ok:
                return False, None
            items.append(safe_el)
        return True, items
    return False, None


def filter_locals(loc: Mapping[str, Any]) -> dict[str, Any]:
    """Keep only safe scalar locals and redact secret-like keys; never repr() arrays/objects."""
    out: dict[str, Any] = {}
    for k, v in loc.items():
        if len(out) >= _MAX_LOCALS:
            break
        ks = str(k)
        if ks.startswith("__") and ks.endswith("__"):
            continue
        if _SENSITIVE_KEY_RE.search(ks):
            out[ks] = "<REDACTED>"
            continue
        ok, safe_v = _safe_scalar(v)
        if ok:
            out[ks] = safe_v
    return out


def _norm_path(p: str) -> str:
    return p.replace("\\", "/")


def _is_relevant_file(filename: str) -> bool:
    norm = _norm_path(filename)
    return any(part in norm for part in _RELEVANT_PATH_PARTS)


def _short_path(filename: str) -> str:
    norm = _norm_path(filename)
    for part in _RELEVANT_PATH_PARTS:
        idx = norm.rfind(part)
        if idx >= 0:
            return norm[idx:]
    return os.path.basename(norm)


def extract_crash_card(exc: BaseException, tb: Any = None) -> dict[str, Any]:
    """Build a compact crash card trimmed to movipy/*, films/*, and styles/* frames."""
    tb_obj = tb if tb is not None else exc.__traceback__
    all_frames = list(traceback.walk_tb(tb_obj)) if tb_obj is not None else []
    relevant = [(f, lineno) for f, lineno in all_frames if _is_relevant_file(f.f_code.co_filename)]
    chosen = relevant[-5:] if relevant else all_frames[-3:]

    frames_out: list[dict[str, Any]] = []
    for f, lineno in chosen:
        frames_out.append(
            {
                "file": _short_path(f.f_code.co_filename),
                "line": int(lineno),
                "func": f.f_code.co_name,
            }
        )

    loc_out: dict[str, Any] = {}
    if chosen:
        deep_frame, _ = chosen[-1]
        loc_out = filter_locals(deep_frame.f_locals)

    msg = str(exc)
    if len(msg) > 240:
        msg = msg[:239] + "…"

    return {
        "exc_type": type(exc).__name__,
        "message": msg,
        "context": current_context(),
        "frames": frames_out,
        "local_vars": loc_out,
    }


def tail_lines(text: str | None, maxlen: int = _MAX_STDERR_LINES) -> list[str]:
    """Return the last `maxlen` non-empty lines from a stderr blob."""
    if not text:
        return []
    lines = [ln.rstrip() for ln in str(text).splitlines() if ln.strip()]
    return lines[-max(1, int(maxlen)) :]


class TailRingBuffer:
    """Bounded stderr ring buffer with a daemon reader thread to avoid Popen deadlocks."""

    def __init__(self, maxlen: int = _MAX_STDERR_LINES):
        self._buf: collections.deque[str] = collections.deque(maxlen=max(1, int(maxlen)))
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    def append(self, line: str) -> None:
        cleaned = line.rstrip("\r\n")
        if cleaned:
            with self._lock:
                self._buf.append(cleaned)

    def start_reader(self, stream: Any) -> threading.Thread:
        def _drain() -> None:
            try:
                for raw in iter(stream.readline, b""):
                    if isinstance(raw, bytes):
                        text = raw.decode("utf-8", errors="replace")
                    else:
                        text = str(raw)
                    self.append(text)
            except Exception:
                pass
            finally:
                try:
                    stream.close()
                except Exception:
                    pass

        t = threading.Thread(target=_drain, name="movipy-stderr-drain", daemon=True)
        self._thread = t
        t.start()
        return t

    def join(self, timeout: float = 1.0) -> None:
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=timeout)

    def lines(self) -> list[str]:
        with self._lock:
            return list(self._buf)


class FrameLoopStats:
    """Allocation-free scalar accumulator deduplicating happy frames into 1 summary record."""

    __slots__ = (
        "count",
        "anomaly_count",
        "min_luma",
        "max_ms",
        "sum_ms",
        "first_t",
        "last_t",
        "anomalies",
    )

    def __init__(self) -> None:
        self.count: int = 0
        self.anomaly_count: int = 0
        self.min_luma: float = float("inf")
        self.max_ms: float = 0.0
        self.sum_ms: float = 0.0
        self.first_t: float | None = None
        self.last_t: float | None = None
        self.anomalies: list[dict[str, Any]] = []

    def record(
        self,
        frame_idx: int,
        t: float,
        dt_ms: float,
        luma: float | None = None,
        anomaly: str | None = None,
    ) -> None:
        self.count += 1
        if self.first_t is None:
            self.first_t = float(t)
        self.last_t = float(t)
        if dt_ms > self.max_ms:
            self.max_ms = float(dt_ms)
        self.sum_ms += float(dt_ms)

        bad_reason = anomaly
        if luma is not None:
            lv = float(luma)
            if math.isnan(lv) or math.isinf(lv):
                bad_reason = bad_reason or "non_finite_luma"
            elif lv < self.min_luma:
                self.min_luma = lv

        if bad_reason:
            self.anomaly_count += 1
            if len(self.anomalies) < 12:
                self.anomalies.append(
                    {
                        "frame": int(frame_idx),
                        "t": round(float(t), 3),
                        "reason": bad_reason,
                        "ms": round(float(dt_ms), 2),
                    }
                )

    def to_record(self) -> dict[str, Any]:
        avg_ms = (self.sum_ms / self.count) if self.count else 0.0
        return {
            "kind": "render_loop_summary",
            "frames": self.count,
            "anomalies": self.anomaly_count,
            "min_luma": None if math.isinf(self.min_luma) else round(self.min_luma, 2),
            "avg_ms": round(avg_ms, 2),
            "max_ms": round(self.max_ms, 2),
            "t_range": [
                round(self.first_t, 3) if self.first_t is not None else 0.0,
                round(self.last_t, 3) if self.last_t is not None else 0.0,
            ],
        }


class TelemetryRun:
    """Collects phase timings, aggregate frame stats, stderr tail, QC link, and crash cards."""

    def __init__(
        self,
        out_path: str | Path,
        style: str = "",
        mode: str = "hd",
        mirror_latest: bool | None = None,
        quiet: bool = False,
    ) -> None:
        out_p = Path(out_path)
        self.out_dir = out_p.parent if str(out_p.parent) not in ("", ".") else Path("out")
        self.stem = out_p.stem or (style or "run")
        self.telem_dir = self.out_dir / "telemetry"
        self.summary_path = self.telem_dir / f"{self.stem}_summary.md"
        self.trace_path = self.telem_dir / f"{self.stem}_trace.jsonl"
        if mirror_latest is None:
            mirror_latest = os.environ.get("MOVIPY_PARALLEL") != "1"
        self.mirror_latest = bool(mirror_latest)
        self.quiet = bool(quiet)
        self.started_at = time.time()
        self.status = "running"
        self.meta: dict[str, Any] = {"style": style, "mode": mode, "output": str(out_path)}
        self.events: list[dict[str, Any]] = []
        self.phases: list[dict[str, Any]] = []
        self.frame_stats = FrameLoopStats()
        self.qc_ref: dict[str, Any] | None = None
        self.ffmpeg_tail: list[str] = []
        self.crash: dict[str, Any] | None = None
        self._last_crash_ctx: dict[str, Any] | None = None
        self._last_crash_exc_id: int | None = None

    def set_meta(self, **fields: Any) -> None:
        self.meta.update(fields)

    def set_ffmpeg_tail(self, lines: list[str]) -> None:
        self.ffmpeg_tail = list(lines[-_MAX_STDERR_LINES:])

    def set_qc_link(
        self,
        qc_path: str | Path,
        status: str,
        failed_gates: list[str] | None = None,
        summary_metrics: dict[str, Any] | None = None,
    ) -> None:
        self.qc_ref = {
            "path": _norm_path(str(qc_path)),
            "status": str(status),
            "failed_gates": list(failed_gates or []),
            "metrics": dict(summary_metrics or {}),
        }

    def record_event(self, kind: str, **fields: Any) -> None:
        ev = {"ts": round(time.time() - self.started_at, 4), "kind": kind}
        ev.update(fields)
        self.events.append(ev)

    @contextlib.contextmanager
    def phase(self, name: str, **meta: Any) -> Iterator[None]:
        st_ctx = _ensure_ctx()
        prev_phase = st_ctx.phase
        st_ctx.phase = name
        t0 = time.perf_counter()
        err: BaseException | None = None
        try:
            yield
        except BaseException as exc:
            err = exc
            # Preserve exact phase/frame/t/shot_id/seed before restoring previous phase
            if self._last_crash_exc_id != id(exc):
                self._last_crash_ctx = st_ctx.snapshot()
                self._last_crash_exc_id = id(exc)
            raise
        finally:
            dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            st = "fail" if err is not None else "ok"
            entry: dict[str, Any] = {"phase": name, "status": st, "ms": dt_ms}
            if meta:
                entry.update(meta)
            self.phases.append(entry)
            self.record_event("phase", **entry)
            if not self.quiet:
                print(f"[movipy] {name}: {st} ({dt_ms:.0f}ms)", file=sys.stderr, flush=True)
            st_ctx.phase = prev_phase

    def capture_exception(self, exc: BaseException) -> dict[str, Any]:
        self.status = "fail"
        card = extract_crash_card(exc)
        if self._last_crash_exc_id == id(exc) and self._last_crash_ctx:
            card["context"] = dict(self._last_crash_ctx)
        self.crash = card
        self.record_event("crash", **self.crash)
        return self.crash

    def flush_frame_stats(self) -> None:
        if self.frame_stats.count > 0:
            rec = self.frame_stats.to_record()
            self.events.append({"ts": round(time.time() - self.started_at, 4), **rec})
            for anom in self.frame_stats.anomalies:
                self.record_event("frame_anomaly", **anom)

    def _render_markdown(self) -> str:
        total_s = time.time() - self.started_at
        lines = [
            f"# Movipy Run Summary — `{self.meta.get('style') or self.stem}`",
            "",
            f"- **Status:** `{self.status.upper()}` ({total_s:.2f}s) | **Mode:** `{self.meta.get('mode')}` | **Output:** `{self.meta.get('output')}`",
        ]
        if self.meta.get("depth_backend") or self.meta.get("subs_mode") or self.meta.get("passes"):
            lines.append(
                f"- **Subs:** `{self.meta.get('subs_mode', 'burn')}` | "
                f"**Passes:** `{self.meta.get('passes') or 'none'}` | "
                f"**Depth:** `{self.meta.get('depth_backend', 'n/a')}`"
            )
        flags = self.meta.get("render_flags")
        if flags:
            lines.append(f"- **Render Flags:** `{', '.join(flags)}`")

        if self.phases:
            lines.append("")
            lines.append("## Phases")
            for p in self.phases:
                lines.append(f"- `{p['phase']}`: {p['status']} ({p['ms']:.0f}ms)")

        if self.frame_stats.count > 0:
            rec = self.frame_stats.to_record()
            lines.append("")
            lines.append(
                f"## Render Loop\n- Frames: `{rec['frames']}` | Anomalies: `{rec['anomalies']}` | "
                f"Avg/Max: `{rec['avg_ms']}ms / {rec['max_ms']}ms` | Min Luma: `{rec['min_luma']}`"
            )

        if self.qc_ref:
            fg = ", ".join(self.qc_ref["failed_gates"]) or "none"
            lines.append("")
            lines.append(
                f"## QC\n- Status: `{self.qc_ref['status']}` | Failed gates: `{fg}` | Report: `{self.qc_ref['path']}`"
            )

        if self.crash:
            c = self.crash
            ctx = c.get("context") or {}
            lines.append("")
            lines.append(f"## Crash Card\n- **{c['exc_type']}:** `{c['message']}`")
            lines.append(
                f"- **Context:** phase=`{ctx.get('phase')}` frame=`{ctx.get('frame')}` "
                f"t=`{ctx.get('t')}` shot_id=`{ctx.get('shot_id')}` seed=`{ctx.get('seed')}`"
            )
            if c.get("frames"):
                lines.append("- **Trace:** " + " -> ".join(f"`{fr['file']}:{fr['line']} ({fr['func']})`" for fr in c["frames"]))
            if c.get("local_vars"):
                lines.append("- **Locals:** `" + json.dumps(c["local_vars"], ensure_ascii=False) + "`")

        if self.ffmpeg_tail:
            lines.append("")
            lines.append("## FFmpeg stderr (last 25 lines)")
            lines.append("```")
            lines.extend(self.ffmpeg_tail[-_MAX_STDERR_LINES:])
            lines.append("```")

        lines.append("")
        lines.append(f"- Trace: `{self.trace_path.as_posix()}`")
        return "\n".join(lines) + "\n"

    def write(self) -> tuple[Path, Path]:
        self.telem_dir.mkdir(parents=True, exist_ok=True)
        with self.trace_path.open("w", encoding="utf-8") as tf:
            for ev in self.events:
                tf.write(json.dumps(ev, ensure_ascii=False) + "\n")
        md = self._render_markdown()
        self.summary_path.write_text(md, encoding="utf-8")
        if self.mirror_latest:
            (self.out_dir / "run_summary.md").write_text(md, encoding="utf-8")
        return self.summary_path, self.trace_path

    def finish(self, status: str = "ok") -> tuple[Path, Path]:
        if self.crash is None:
            self.status = status
        self.flush_frame_stats()
        if self.ffmpeg_tail:
            self.record_event("ffmpeg_stderr", lines=self.ffmpeg_tail[-_MAX_STDERR_LINES:])
        return self.write()
