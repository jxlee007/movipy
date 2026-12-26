"""Zero-dependency motif & instrument contract audit plus optional 3-timestamp pixel hash test."""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PRESETS_FILE = REPO_ROOT / "movipy" / "presets" / "__init__.py"
FAMILIES_FILE = REPO_ROOT / "movipy" / "presets" / "families.py"
SYNTH_FILE = REPO_ROOT / "movipy" / "audio" / "synth.py"

DEFAULT_TIMESTAMPS: tuple[float, float, float] = (0.15, 0.50, 0.85)


def _extract_assignments(py_path: Path, names: set[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if not py_path.is_file():
        return out
    tree = ast.parse(py_path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in names:
                    try:
                        out[target.id] = ast.literal_eval(node.value)
                    except Exception:
                        pass
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in names:
            if node.value is not None:
                try:
                    out[node.target.id] = ast.literal_eval(node.value)
                except Exception:
                    pass
    return out


def audit_coverage(
    presets_file: Path = PRESETS_FILE,
    families_file: Path = FAMILIES_FILE,
    synth_file: Path = SYNTH_FILE,
) -> dict[str, Any]:
    """Audit all declared styles, motif routine uniqueness, and audio instrument coverage via AST."""
    p_vals = _extract_assignments(presets_file, {"_CATEGORY_FAMILY", "_SLUG_OVERRIDES"})
    f_vals = _extract_assignments(families_file, {"MOTIF_ROUTINES"})
    s_vals = _extract_assignments(synth_file, {"PLUCK_INSTRUMENTS", "OSCILLATOR_INSTRUMENTS"})

    slug_overrides: dict[str, tuple] = p_vals.get("_SLUG_OVERRIDES") or {}
    motif_routines: dict[str, str] = f_vals.get("MOTIF_ROUTINES") or {}
    pluck_insts = set(s_vals.get("PLUCK_INSTRUMENTS") or ())
    osc_insts = set(s_vals.get("OSCILLATOR_INSTRUMENTS") or ())
    known_insts = pluck_insts | osc_insts | {"tabla"}

    routine_counts: dict[str, int] = {}
    for routine in motif_routines.values():
        routine_counts[routine] = routine_counts.get(routine, 0) + 1

    styles: dict[str, dict[str, Any]] = {}
    motif_counts = {"dedicated": 0, "shared": 0, "generic_fallback": 0}
    voice_counts = {"dedicated": 0, "fallback": 0}
    missing_voices: set[str] = set()

    for slug in sorted(slug_overrides.keys()):
        ov = slug_overrides[slug]
        bg, fg, accent, alt, post_mode, motif, sound_role, grain = ov
        routine = motif_routines.get(motif)
        if routine is None:
            motif_status = "generic_fallback"
            routine_group = "family_generic"
        elif routine_counts.get(routine, 0) == 1:
            motif_status = "dedicated"
            routine_group = routine
        else:
            motif_status = "shared"
            routine_group = routine

        voice_status = "dedicated" if sound_role in known_insts else "fallback"
        if voice_status == "fallback":
            missing_voices.add(str(sound_role))

        motif_counts[motif_status] += 1
        voice_counts[voice_status] += 1
        styles[slug] = {
            "slug": slug,
            "motif": motif,
            "motif_status": motif_status,
            "routine_group": routine_group,
            "sound_role": sound_role,
            "voice_status": voice_status,
            "post_mode": post_mode,
            "palette": {"bg": bg, "fg": fg, "accent": accent, "alt": alt},
            "strict_ok": motif_status != "generic_fallback" and voice_status == "dedicated",
        }

    return {
        "total_styles": len(styles),
        "motif_summary": motif_counts,
        "voice_summary": voice_counts,
        "known_instrument_count": len(known_insts),
        "missing_sound_roles": sorted(missing_voices),
        "routine_groups": dict(sorted(routine_counts.items())),
        "styles": styles,
    }


def check_duplicate_hashes(slug_hashes: dict[str, list[str]]) -> list[dict[str, Any]]:
    """Return clusters of distinct slugs whose 3-timestamp hash tuples are identical."""
    by_sig: dict[tuple[str, ...], list[str]] = {}
    for slug, hashes in sorted(slug_hashes.items()):
        sig = tuple(hashes)
        by_sig.setdefault(sig, []).append(slug)
    return [
        {"hashes": list(sig), "slugs": slugs}
        for sig, slugs in by_sig.items()
        if len(slugs) > 1
    ]


def run_motif_contract_test(
    out_json: str | Path | None = None,
    golden_path: str | Path | None = None,
    timestamps: tuple[float, ...] = DEFAULT_TIMESTAMPS,
    w: int = 320,
    h: int = 180,
    strict: bool = False,
) -> dict[str, Any]:
    """Run static coverage audit and (when NumPy/Pillow exist) 3-timestamp pixel hash contract test."""
    audit = audit_coverage()
    result: dict[str, Any] = {
        **audit,
        "timestamps": list(timestamps),
        "resolution": f"{w}x{h}",
        "pixel_contract_status": "pending_runtime",
        "hashes": {},
        "duplicates": [],
        "golden_mismatches": [],
    }

    try:
        import numpy as np
        from ..canvas import Canvas
        from ..presets import load_all_presets
        from ..presets.families import render_style_frame

        runtime_ok = True
    except Exception as exc:
        runtime_ok = False
        result["runtime_skip_reason"] = str(exc)

    if runtime_ok:
        presets = load_all_presets()
        slug_hashes: dict[str, list[str]] = {}
        buf = np.zeros((h, w, 4), dtype=np.uint8)
        canvas = Canvas(w, h, buf=buf)
        for slug, preset in sorted(presets.items()):
            frame_hashes: list[str] = []
            for idx, frac in enumerate(timestamps):
                canvas.render_flags = set()
                render_style_frame(
                    canvas,
                    preset,
                    t=float(frac) * max(1.0, float(preset.dur)),
                    dur=max(1.0, float(preset.dur)),
                    frame_idx=idx,
                    strict=False,
                )
                canvas.sync_to_buf()
                frame_hashes.append(hashlib.sha256(buf.tobytes()).hexdigest()[:16])
            slug_hashes[slug] = frame_hashes

        duplicates = check_duplicate_hashes(slug_hashes)
        result["hashes"] = slug_hashes
        result["duplicates"] = duplicates

        mismatches: list[dict[str, Any]] = []
        if golden_path and Path(golden_path).is_file():
            golden = json.loads(Path(golden_path).read_text(encoding="utf-8")).get("hashes", {})
            for slug, cur_h in slug_hashes.items():
                exp_h = golden.get(slug)
                if exp_h is not None and exp_h != cur_h:
                    mismatches.append({"slug": slug, "expected": exp_h, "actual": cur_h})
        result["golden_mismatches"] = mismatches
        has_runtime_fail = bool(duplicates or mismatches)
        result["pixel_contract_status"] = "FAIL" if has_runtime_fail else "PASS"

    if out_json is not None:
        p = Path(out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if strict:
        failures: list[str] = []
        if audit["motif_summary"]["generic_fallback"] > 0:
            failures.append(f"{audit['motif_summary']['generic_fallback']} styles use generic_fallback motifs")
        if audit["missing_sound_roles"]:
            failures.append(f"missing sound_roles: {audit['missing_sound_roles']}")
        if result["duplicates"]:
            failures.append(f"{len(result['duplicates'])} duplicate hash clusters")
        if result["golden_mismatches"]:
            failures.append(f"{len(result['golden_mismatches'])} golden hash mismatches")
        if failures:
            raise SystemExit("Contract check failed: " + "; ".join(failures))
    return result


def _literal_value(node: ast.AST) -> Any:
    try:
        return ast.literal_eval(node)
    except Exception:
        return None


def extract_scenes_ast(film_path: str | Path) -> list[dict[str, Any]]:
    """Extract Scene(...) / .scene(...) declarations and optional narrative fields from a film script via AST."""
    p = Path(film_path)
    if not p.is_file():
        return []
    tree = ast.parse(p.read_text(encoding="utf-8"))
    found: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        is_scene_ctor = isinstance(node.func, ast.Name) and node.func.id == "Scene"
        is_scene_method = isinstance(node.func, ast.Attribute) and node.func.attr == "scene"
        if not (is_scene_ctor or is_scene_method):
            continue
        entry: dict[str, Any] = {
            "name": None,
            "dur": None,
            "hi": "",
            "en": "",
            "shot_id": None,
            "shot_size": None,
            "incoming_state": None,
            "visual_turn": None,
            "outgoing_state": None,
            "motifs": None,
            "audio_lead_sec": 0.0,
        }
        if len(node.args) >= 1:
            entry["name"] = _literal_value(node.args[0])
        if len(node.args) >= 2:
            entry["dur"] = _literal_value(node.args[1])
        for kw in node.keywords:
            if kw.arg in entry:
                entry[kw.arg] = _literal_value(kw.value)
        found.append(entry)
    return found


def _norm_state(val: Any) -> str:
    return " ".join(str(val or "").strip().lower().split())


def _is_causal_turn(turn: str) -> bool:
    t = _norm_state(turn)
    return any(tok in t for tok in ("therefore", "but", "इसलिए", "लेकिन", "परंतु", "किंतु", "तो "))


def audit_narrative_scenes(
    scenes: list[dict[str, Any]],
    shot_graph: dict[str, Any] | list[dict[str, Any]] | None = None,
    strict: bool = False,
) -> dict[str, Any]:
    """Validate optional Therefore/But causality, state continuity, and shot_graph.json parity."""
    warnings_out: list[str] = []
    errors_out: list[str] = []

    def _flag(msg: str) -> None:
        if strict:
            errors_out.append(msg)
        else:
            warnings_out.append(msg)

    has_any_narrative = any(
        sc.get("incoming_state") or sc.get("visual_turn") or sc.get("outgoing_state") or sc.get("motifs")
        for sc in scenes
    )

    # Cross-check shot_graph.json / TREATMENT.json shot_id parity
    missing_in_film: list[str] = []
    extra_in_film: list[str] = []
    if shot_graph is not None:
        shots_list = shot_graph.get("shots", []) if isinstance(shot_graph, dict) else list(shot_graph)
        json_ids = [str(s.get("shot_id")).strip() for s in shots_list if s.get("shot_id")]
        film_ids = [str(s.get("shot_id") or s.get("name") or "").strip() for s in scenes if (s.get("shot_id") or s.get("name"))]
        film_id_set = set(film_ids)
        json_id_set = set(json_ids)
        missing_in_film = [sid for sid in json_ids if sid not in film_id_set]
        extra_in_film = [sid for sid in film_ids if sid and sid not in json_id_set]
        if missing_in_film:
            _flag(f"shot_graph shot_id(s) missing in film.py: {missing_in_film}")
        if not scenes and json_ids:
            _flag("shot_graph defines shots but film.py declares no Scene entries")

    # Enforce Therefore/But continuity when narrative fields are populated (or shot_graph + strict)
    if has_any_narrative or (strict and shot_graph is not None):
        prev_out: str | None = None
        for idx, sc in enumerate(scenes):
            label = str(sc.get("shot_id") or sc.get("name") or f"scene_{idx}")
            inc = sc.get("incoming_state")
            turn = sc.get("visual_turn")
            out_s = sc.get("outgoing_state")
            if not inc or not str(inc).strip():
                _flag(f"{label}: missing incoming_state")
            if not turn or not str(turn).strip():
                _flag(f"{label}: missing visual_turn (Therefore/But)")
            elif not _is_causal_turn(str(turn)):
                _flag(f"{label}: visual_turn should express a Therefore/But causal shift ({turn!r})")
            if not out_s or not str(out_s).strip():
                _flag(f"{label}: missing outgoing_state")
            if prev_out is not None and inc and _norm_state(prev_out) != _norm_state(inc):
                _flag(f"{label}: continuity break (incoming_state {inc!r} != previous outgoing_state {prev_out!r})")
            prev_out = str(out_s) if out_s is not None else None

    status = "FAIL" if errors_out else ("WARN" if warnings_out else "PASS")
    return {
        "status": status,
        "scene_count": len(scenes),
        "has_narrative_fields": has_any_narrative,
        "missing_shot_ids": missing_in_film,
        "extra_shot_ids": extra_in_film,
        "warnings": warnings_out,
        "errors": errors_out,
    }


def audit_narrative_film(
    film_path: str | Path,
    shot_graph_path: str | Path | None = None,
    strict: bool = False,
) -> dict[str, Any]:
    """Run AST narrative causality and optional shot_graph.json parity checks on a film.py script."""
    scenes = extract_scenes_ast(film_path)
    sg_data: dict[str, Any] | list[dict[str, Any]] | None = None
    if shot_graph_path is not None:
        sgp = Path(shot_graph_path)
        if not sgp.is_file():
            err = f"shot_graph file not found: {sgp}"
            return {
                "status": "FAIL" if strict else "WARN",
                "film_path": str(film_path),
                "shot_graph_path": str(shot_graph_path),
                "scene_count": len(scenes),
                "warnings": [] if strict else [err],
                "errors": [err] if strict else [],
            }
        sg_data = json.loads(sgp.read_text(encoding="utf-8"))
    rep = audit_narrative_scenes(scenes, shot_graph=sg_data, strict=strict)
    rep["film_path"] = str(film_path)
    rep["shot_graph_path"] = str(shot_graph_path) if shot_graph_path else None
    return rep


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Run Movipy motif, instrument, and narrative contract audits")
    ap.add_argument("--out", default="out/motif_contract.json")
    ap.add_argument("--golden", default=None)
    ap.add_argument("--film", default=None, help="Optional film.py path for narrative causality check")
    ap.add_argument("--shot-graph", default=None, help="Optional shot_graph.json / TREATMENT.json to cross-check shot_ids")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    if a.film:
        nrep = audit_narrative_film(a.film, shot_graph_path=a.shot_graph, strict=a.strict)
        print(json.dumps(nrep, indent=2, ensure_ascii=False))
        if a.strict and nrep["status"] == "FAIL":
            raise SystemExit("Narrative contract failed: " + "; ".join(nrep["errors"]))
    else:
        rep = run_motif_contract_test(out_json=a.out, golden_path=a.golden, strict=a.strict)
        print(
            f"Contract audit: {rep['total_styles']} styles "
            f"(dedicated={rep['motif_summary']['dedicated']}, "
            f"shared={rep['motif_summary']['shared']}, "
            f"generic_fallback={rep['motif_summary']['generic_fallback']}), "
            f"voices={rep['voice_summary']['dedicated']}/{rep['total_styles']}, "
            f"pixel_contract={rep['pixel_contract_status']}"
        )
