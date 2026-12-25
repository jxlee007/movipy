"""Stdlib unittest suite verifying Movipy contracts, readcheck, QC gates, and ffmpeg probes."""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


contracts = _load_module("movipy_contracts_testmod", "movipy/checks/contracts.py")
readcheck = _load_module("movipy_readcheck_testmod", "movipy/checks/readcheck.py")
qc = _load_module("movipy_qc_testmod", "movipy/checks/qc.py")


class ContractAuditTests(unittest.TestCase):
    def test_all_101_styles_classified(self) -> None:
        rep = contracts.audit_coverage()
        self.assertEqual(rep["total_styles"], 101)
        ms = rep["motif_summary"]
        self.assertEqual(ms["dedicated"] + ms["shared"] + ms["generic_fallback"], 101)
        self.assertEqual(ms["dedicated"], 6)
        self.assertEqual(ms["shared"], 34)
        self.assertEqual(ms["generic_fallback"], 61)

    def test_all_sound_roles_covered_including_marimba_and_electric(self) -> None:
        rep = contracts.audit_coverage()
        self.assertEqual(rep["missing_sound_roles"], [])
        self.assertEqual(rep["voice_summary"]["fallback"], 0)
        self.assertEqual(rep["voice_summary"]["dedicated"], 101)
        self.assertEqual(rep["styles"]["pop-art"]["sound_role"], "electric")
        self.assertEqual(rep["styles"]["pop-art"]["voice_status"], "dedicated")
        self.assertEqual(rep["styles"]["dataviz"]["sound_role"], "marimba")
        self.assertEqual(rep["styles"]["dataviz"]["voice_status"], "dedicated")

    def test_duplicate_hash_detector(self) -> None:
        dups = contracts.check_duplicate_hashes(
            {
                "a": ["111", "222", "333"],
                "b": ["111", "222", "333"],
                "c": ["444", "555", "666"],
            }
        )
        self.assertEqual(len(dups), 1)
        self.assertEqual(dups[0]["slugs"], ["a", "b"])


class ReadcheckTests(unittest.TestCase):
    def test_transient_clipping_is_never_forgiven(self) -> None:
        in_box = {"id": "cap1", "text": "Hello", "x0": 40, "y0": 40, "x1": 240, "y1": 90}
        clipped_box = {"id": "cap1", "text": "Hello", "x0": -10, "y0": 40, "x1": 200, "y1": 90}
        samples = [(i * 0.1, [in_box]) for i in range(25)]
        samples[12] = (1.2, [clipped_box])
        ok, lines = readcheck.check_frames(samples, w=854, h=480, step=0.1, dur=2.5)
        self.assertFalse(ok)
        self.assertTrue(any("CLIPPED(" in line for line in lines), lines)


class QCGateTests(unittest.TestCase):
    def test_contrast_ratio_checks(self) -> None:
        hi = qc.check_text_contrast("#ffffff", "#0d0f12")
        lo = qc.check_text_contrast("#222222", "#181818")
        self.assertEqual(hi["status"], "PASS")
        self.assertEqual(lo["status"], "FAIL")

    def test_ffprobe_and_loudness_on_synthetic_clip(self) -> None:
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("ffmpeg/ffprobe unavailable")
        with tempfile.TemporaryDirectory() as td:
            good_mp4 = str(Path(td) / "good.mp4")
            silent_mp4 = str(Path(td) / "no_audio.mp4")
            r1 = subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=#1c2430:s=320x180:r=15:d=1.0",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=frequency=440:duration=1.0",
                    "-af",
                    "loudnorm=I=-14:TP=-1.2:LRA=11",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-shortest",
                    good_mp4,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r1.returncode, 0, r1.stderr)
            rep_ok = qc.run_media_qc(
                good_mp4,
                slug="synthetic",
                expected_dur=1.0,
                expected_w=320,
                expected_h=180,
                expect_audio=True,
                fg_hex="#f2f4f8",
                bg_hex="#0d0f12",
            )
            self.assertEqual(rep_ok["status"], "PASS", rep_ok)

            # Duration mismatch must FAIL
            bad_dur = qc.ffprobe_assert(good_mp4, expected_dur=3.0, dur_tol_sec=0.25)
            self.assertEqual(bad_dur["duration_check"]["status"], "FAIL")

            # Missing audio stream must FAIL
            r2 = subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=black:s=320x180:r=15:d=0.5",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    silent_mp4,
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)
            bad_aud = qc.ffprobe_assert(silent_mp4, expect_audio=True)
            self.assertEqual(bad_aud["status"], "FAIL")
            self.assertIn("missing audio stream", bad_aud["detail"])


if __name__ == "__main__":
    unittest.main()
