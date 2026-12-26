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


def _extract_film_pure_helpers():
    import ast
    import math

    src = (ROOT / "movipy" / "film.py").read_text(encoding="utf-8")
    tree = ast.parse(src, filename="movipy/film.py")
    wanted_funcs = {"resolve_subs_mode", "equal_power_gains"}
    wanted_assigns = {"SUBS_MODES"}
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in wanted_funcs:
            body.append(node)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in wanted_assigns:
            body.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in wanted_assigns for t in node.targets):
            body.append(node)
    mod = ast.Module(body=body, type_ignores=[])
    ns = {"math": math}
    exec(compile(mod, "movipy/film.py", "exec"), ns)
    return ns


sheet = _load_module("movipy_sheet_testmod", "movipy/checks/sheet.py")


class NarrativeContractTests(unittest.TestCase):
    def test_legacy_scenes_remain_backward_compatible(self) -> None:
        legacy = [
            {"name": "open", "dur": 3.0, "hi": "नमस्ते", "en": "Hello"},
            {"name": "close", "dur": 4.0, "hi": "अलविदा", "en": "Goodbye"},
        ]
        rep_soft = contracts.audit_narrative_scenes(legacy, strict=False)
        rep_strict = contracts.audit_narrative_scenes(legacy, strict=True)
        self.assertEqual(rep_soft["status"], "PASS")
        self.assertEqual(rep_strict["status"], "PASS")
        self.assertFalse(rep_soft["has_narrative_fields"])

    def test_valid_therefore_but_chain_and_hindi_connectives(self) -> None:
        scenes = [
            {
                "shot_id": "s01",
                "name": "hook",
                "dur": 3.0,
                "incoming_state": "quiet station",
                "visual_turn": "But the red signal suddenly drops.",
                "outgoing_state": "alarm active",
            },
            {
                "shot_id": "s02",
                "name": "response",
                "dur": 4.0,
                "incoming_state": "alarm active",
                "visual_turn": "इसलिए चालक आपात ब्रेक लगाता है।",
                "outgoing_state": "train halted",
            },
        ]
        sg = {"shots": [{"shot_id": "s01"}, {"shot_id": "s02"}]}
        rep = contracts.audit_narrative_scenes(scenes, shot_graph=sg, strict=True)
        self.assertEqual(rep["status"], "PASS", rep)
        self.assertEqual(rep["missing_shot_ids"], [])

    def test_broken_causality_warns_normally_and_fails_strict(self) -> None:
        bad = [
            {
                "shot_id": "s01",
                "name": "a",
                "dur": 3.0,
                "incoming_state": "calm",
                "visual_turn": "Camera zooms in slowly",  # missing Therefore/But
                "outgoing_state": "storm",
            },
            {
                "shot_id": "s02",
                "name": "b",
                "dur": 3.0,
                "incoming_state": "sunny",  # continuity break vs 'storm'
                "visual_turn": "Therefore the crew smiles",
                "outgoing_state": "safe",
            },
        ]
        sg = {"shots": [{"shot_id": "s01"}, {"shot_id": "s02"}, {"shot_id": "s03"}]}
        soft = contracts.audit_narrative_scenes(bad, shot_graph=sg, strict=False)
        strict = contracts.audit_narrative_scenes(bad, shot_graph=sg, strict=True)
        self.assertEqual(soft["status"], "WARN")
        self.assertEqual(soft["errors"], [])
        self.assertTrue(len(soft["warnings"]) >= 3)
        self.assertEqual(strict["status"], "FAIL")
        self.assertIn("s03", strict["missing_shot_ids"])

    def test_cli_narrative_film_and_shot_graph_parity(self) -> None:
        import json
        import sys

        with tempfile.TemporaryDirectory() as td:
            film_py = Path(td) / "film.py"
            sg_json = Path(td) / "shot_graph.json"
            film_py.write_text(
                'film.scene("a", 3.0, shot_id="s01", incoming_state="dark", '
                'visual_turn="But a lamp ignites", outgoing_state="lit")\n'
                'film.scene("b", 4.0, shot_id="s02", incoming_state="lit", '
                'visual_turn="Therefore the map appears", outgoing_state="revealed")\n',
                encoding="utf-8",
            )
            sg_json.write_text(json.dumps({"shots": [{"shot_id": "s01"}, {"shot_id": "s02"}]}), encoding="utf-8")
            r_ok = subprocess.run(
                [sys.executable, str(ROOT / "movipy/checks/contracts.py"), "--film", str(film_py), "--shot-graph", str(sg_json), "--strict"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_ok.returncode, 0, r_ok.stderr or r_ok.stdout)

            # Missing shot_id must exit non-zero under --strict
            sg_json.write_text(json.dumps({"shots": [{"shot_id": "s01"}, {"shot_id": "s02"}, {"shot_id": "s99"}]}), encoding="utf-8")
            r_bad = subprocess.run(
                [sys.executable, str(ROOT / "movipy/checks/contracts.py"), "--film", str(film_py), "--shot-graph", str(sg_json), "--strict"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(r_bad.returncode, 0)


class StoryboardSliceTests(unittest.TestCase):
    def test_compute_slice_boxes_excludes_footer_and_stays_16_9(self) -> None:
        boxes = sheet.compute_slice_boxes(count=5, cols=3, cell_w=640, cell_h=360, footer_h=118, gutter=8)
        self.assertEqual(len(boxes), 5)
        self.assertEqual(boxes[0], (8, 8, 648, 368))
        self.assertEqual(boxes[1], (656, 8, 1296, 368))
        # Row 2 starts after cell_h (360) + footer_h (118) + gutter (8)
        self.assertEqual(boxes[3], (8, 8 + 360 + 118 + 8, 648, 8 + 360 + 118 + 8 + 360))
        for x0, y0, x1, y1 in boxes:
            self.assertEqual(x1 - x0, 640)
            self.assertEqual(y1 - y0, 360)


class AudioAndSubsGuardrailTests(unittest.TestCase):
    def test_resolve_subs_mode_and_clean_plate_override(self) -> None:
        ns = _extract_film_pure_helpers()
        resolve = ns["resolve_subs_mode"]
        self.assertEqual(resolve(), "burn")
        self.assertEqual(resolve("srt"), "srt")
        self.assertEqual(resolve("both"), "both")
        self.assertEqual(resolve("burn", passes="depth,normal"), "srt")
        self.assertEqual(resolve("both", force_clean=True), "srt")
        with self.assertRaises(ValueError):
            resolve("invalid")

    def test_equal_power_gains_have_no_3db_dip(self) -> None:
        ns = _extract_film_pure_helpers()
        fade_in, fade_out = ns["equal_power_gains"](65)
        self.assertEqual(len(fade_in), 65)
        self.assertEqual(len(fade_out), 65)
        self.assertAlmostEqual(fade_in[0], 0.0, places=6)
        self.assertAlmostEqual(fade_out[0], 1.0, places=6)
        self.assertAlmostEqual(fade_in[-1], 1.0, places=6)
        self.assertAlmostEqual(fade_out[-1], 0.0, places=6)
        for a, b in zip(fade_in, fade_out):
            self.assertAlmostEqual(a * a + b * b, 1.0, places=6)

    def test_scene_zero_j_cut_clamped_in_source(self) -> None:
        src = (ROOT / "movipy" / "film.py").read_text(encoding="utf-8")
        self.assertIn("max(0.0, vis_start - lead)", src)


class SkiaFallbackTests(unittest.TestCase):
    def test_fonts_exposes_skia_textlayout_paragraph_builder_fallback(self) -> None:
        import ast

        src = (ROOT / "movipy" / "fonts.py").read_text(encoding="utf-8")
        tree = ast.parse(src, filename="movipy/fonts.py")
        funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        self.assertTrue({"_has_raqm", "_try_skia_textlayout", "shaping_backend", "_render_skia_paragraph_rgba"} <= funcs)
        self.assertIn("ParagraphBuilder.make", src)
        self.assertIn("TypefaceFontProvider", src)
        self.assertIn("RuntimeWarning", src)


def _extract_gl3d_pure_helpers():
    import ast
    import hashlib

    src = (ROOT / "movipy" / "gl3d.py").read_text(encoding="utf-8")
    tree = ast.parse(src, filename="movipy/gl3d.py")
    wanted_funcs = {"parse_passes", "shot_seed_value"}
    wanted_assigns = {"PASS_NAMES"}
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in wanted_funcs:
            body.append(node)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in wanted_assigns:
            body.append(node)
    mod = ast.Module(body=body, type_ignores=[])
    ns = {"hashlib": hashlib}
    exec(compile(mod, "movipy/gl3d.py", "exec"), ns)
    return ns


class BenchmarkAndGl3dTests(unittest.TestCase):
    def test_benchmark_short_passes_strict_contract_and_uses_dedicated_style(self) -> None:
        import json

        film_py = ROOT / "films" / "benchmark_lamp" / "film.py"
        sg_json = ROOT / "films" / "benchmark_lamp" / "shot_graph.json"
        self.assertTrue(film_py.is_file())
        self.assertTrue(sg_json.is_file())
        sg = json.loads(sg_json.read_text(encoding="utf-8"))
        self.assertEqual(sg["style"], "blueprint")
        self.assertEqual(sg["dur"], 36.0)
        cov = contracts.audit_coverage()
        self.assertEqual(cov["styles"]["blueprint"]["motif_status"], "dedicated")
        nrep = contracts.audit_narrative_film(film_py, shot_graph_path=sg_json, strict=True)
        self.assertEqual(nrep["status"], "PASS", nrep)
        self.assertEqual(nrep["missing_shot_ids"], [])

    def test_gl3d_passes_and_deterministic_shot_seed(self) -> None:
        ns = _extract_gl3d_pure_helpers()
        parse_passes = ns["parse_passes"]
        shot_seed = ns["shot_seed_value"]
        self.assertEqual(parse_passes("rgb,depth,edge"), ["rgb", "depth", "edge"])
        self.assertEqual(parse_passes("depth, depth, edge"), ["depth", "edge"])
        self.assertEqual(parse_passes(None), [])
        with self.assertRaises(ValueError):
            parse_passes("rgb,bogus")
        s1 = shot_seed(42, "s01_silence")
        s1_again = shot_seed(42, "s01_silence")
        s2 = shot_seed(42, "s02_fracture")
        self.assertEqual(s1, s1_again)
        self.assertNotEqual(s1, s2)
        self.assertGreaterEqual(s1, 0)

    def test_gl3d_has_zbuffer_and_moderngl_fbo_and_48k_rounding(self) -> None:
        import ast

        gl_src = (ROOT / "movipy" / "gl3d.py").read_text(encoding="utf-8")
        tree = ast.parse(gl_src, filename="movipy/gl3d.py")
        classes = {n.name for n in tree.body if isinstance(n, ast.ClassDef)}
        funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        self.assertTrue({"DepthBuffer", "ModernGLDepthRenderer"} <= classes)
        self.assertTrue({"depth_backend", "sobel_edges", "estimate_depth_from_rgb", "render_passes_for_frame"} <= funcs)
        film_src = (ROOT / "movipy" / "film.py").read_text(encoding="utf-8")
        self.assertIn("int(round(self.dur * sfx.SR))", film_src)
        self.assertIn("passes_manifest", film_src)

    def test_smoke_script_parses_cleanly(self) -> None:
        import ast

        src = (ROOT / "scripts" / "smoke_p0.py").read_text(encoding="utf-8")
        ast.parse(src, filename="scripts/smoke_p0.py")


if __name__ == "__main__":
    unittest.main()
