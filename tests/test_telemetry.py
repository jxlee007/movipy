"""Stdlib unittest suite for movipy/telemetry.py."""
from __future__ import annotations

import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent


def _load_telemetry():
    spec = importlib.util.spec_from_file_location("movipy_telemetry_testmod", ROOT / "movipy" / "telemetry.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


telemetry = _load_telemetry()


class TelemetryTests(unittest.TestCase):
    def test_scalar_only_and_redacted_locals(self) -> None:
        class HugeBuffer:
            def __repr__(self) -> str:  # pragma: no cover - must never be called
                raise AssertionError("repr() must never be called on non-scalar locals!")

        raw = {
            "__builtins__": {},
            "frame_idx": 184,
            "t": 7.6666667,
            "shot_id": "s02_fracture",
            "coords": (12, 34.5),
            "long_str": "x" * 120,
            "api_key": "sk-super-secret",
            "auth_token": "bearer-xyz",
            "db_password": "pw",
            "secret_val": "s",
            "canvas": HugeBuffer(),
            "nested_bad": (1, HugeBuffer()),
        }
        cleaned = telemetry.filter_locals(raw)
        self.assertNotIn("__builtins__", cleaned)
        self.assertNotIn("canvas", cleaned)
        self.assertNotIn("nested_bad", cleaned)
        self.assertEqual(cleaned["frame_idx"], 184)
        self.assertEqual(cleaned["shot_id"], "s02_fracture")
        self.assertEqual(cleaned["coords"], [12, 34.5])
        self.assertLessEqual(len(cleaned["long_str"]), 80)
        for k in ("api_key", "auth_token", "db_password", "secret_val"):
            self.assertEqual(cleaned[k], "<REDACTED>")

    def test_frame_loop_deduplication_864_frames_to_one_record(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_mp4 = Path(td) / "demo_hd.mp4"
            run = telemetry.TelemetryRun(out_mp4, style="blueprint", mode="hd", quiet=True)
            with run.phase("render_loop", total_frames=864):
                for i in range(864):
                    run.frame_stats.record(frame_idx=i, t=i / 24.0, dt_ms=12.5 + (i % 5), luma=42.0 + (i % 10))
            sp, tp = run.finish(status="ok")
            records = [json.loads(ln) for ln in tp.read_text(encoding="utf-8").splitlines() if ln.strip()]
            loop_recs = [r for r in records if r["kind"] == "render_loop_summary"]
            self.assertEqual(len(loop_recs), 1)
            self.assertEqual(loop_recs[0]["frames"], 864)
            self.assertEqual(loop_recs[0]["anomalies"], 0)
            self.assertEqual(loop_recs[0]["min_luma"], 42.0)
            self.assertTrue(sp.is_file())
            self.assertIn("Frames: `864`", sp.read_text(encoding="utf-8"))

    def test_crash_card_coordinates_and_flushed_summary(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_mp4 = Path(td) / "crash_test.mp4"
            run = telemetry.TelemetryRun(out_mp4, style="blueprint", mode="draft", quiet=True)
            try:
                with run.phase("render_loop"):
                    telemetry.set_context(frame=184, t=7.67, shot_id="s02_fracture", seed=1002)
                    api_key = "do-not-leak"  # noqa: F841
                    raise ZeroDivisionError("boom at gear tooth")
            except ZeroDivisionError as exc:
                card = run.capture_exception(exc)
            sp, tp = run.finish(status="fail")
            self.assertEqual(card["exc_type"], "ZeroDivisionError")
            self.assertEqual(card["context"]["frame"], 184)
            self.assertEqual(card["context"]["shot_id"], "s02_fracture")
            self.assertEqual(card["local_vars"]["api_key"], "<REDACTED>")
            md = sp.read_text(encoding="utf-8")
            self.assertIn("Crash Card", md)
            self.assertIn("boom at gear tooth", md)
            self.assertIn("frame=`184`", md)
            self.assertNotIn("do-not-leak", md)
            self.assertTrue(tp.is_file())

    def test_ffmpeg_stderr_ring_buffer_truncates_to_25_lines(self) -> None:
        blob = "\n".join(f"ffmpeg line {i}" for i in range(60)).encode("utf-8") + b"\n"
        ring = telemetry.TailRingBuffer(maxlen=25)
        ring.start_reader(io.BytesIO(blob))
        ring.join(timeout=2.0)
        lines = ring.lines()
        self.assertEqual(len(lines), 25)
        self.assertEqual(lines[0], "ffmpeg line 35")
        self.assertEqual(lines[-1], "ffmpeg line 59")

        blob_str = "\n".join(f"mux err {i}" for i in range(40))
        t_lines = telemetry.tail_lines(blob_str, maxlen=25)
        self.assertEqual(len(t_lines), 25)
        self.assertEqual(t_lines[0], "mux err 15")
        self.assertEqual(t_lines[-1], "mux err 39")

    def test_per_output_paths_parallel_no_mirror_and_qc_link(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.dict(os.environ, {"MOVIPY_PARALLEL": "1"}):
                run_a = telemetry.TelemetryRun(Path(td) / "alpha.mp4", style="blueprint", quiet=True)
                run_b = telemetry.TelemetryRun(Path(td) / "beta.mp4", style="lidar-survey", quiet=True)
                run_a.set_qc_link(r"C:\out\qc\blueprint.json", "PASS", [])
                sp_a, tp_a = run_a.finish("ok")
                sp_b, tp_b = run_b.finish("ok")
                self.assertNotEqual(sp_a, sp_b)
                self.assertNotEqual(tp_a, tp_b)
                self.assertFalse((Path(td) / "run_summary.md").exists())
                md_a = sp_a.read_text(encoding="utf-8")
                self.assertIn("C:/out/qc/blueprint.json", md_a)
                self.assertNotIn("\\", md_a.split("Trace: `", 1)[1].split("`", 1)[0])
                ctx = telemetry.set_context(frame=12, t=0.5)
                self.assertTrue(hasattr(ctx, "__slots__"))
                self.assertEqual(telemetry.current_context()["frame"], 12)

            with mock.patch.dict(os.environ, {"MOVIPY_PARALLEL": "0"}):
                run_single = telemetry.TelemetryRun(Path(td) / "single.mp4", style="blueprint", quiet=True)
                run_single.finish("ok")
                self.assertTrue((Path(td) / "run_summary.md").is_file())


if __name__ == "__main__":
    unittest.main()
