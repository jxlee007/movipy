"""Unified CLI for Movipy: styles catalog, preview, batch demo runner, and Hindi shaping verification."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import runpy
import subprocess
import sys
from PIL import Image

from . import fonts
from .presets import get_preset, load_all_presets


def _cmd_styles(cat: str | None = None, search: str | None = None) -> int:
    presets = load_all_presets()
    rows = list(presets.values())
    if cat:
        rows = [p for p in rows if cat.lower() in p.category_en.lower() or cat.lower() in p.category_hi.lower()]
    if search:
        q = search.lower()
        rows = [p for p in rows if q in p.slug.lower() or q in p.en.lower() or q in p.hi.lower()]
    try:
        for p in sorted(rows, key=lambda x: (int(x.num) if x.num.isdigit() else 999, x.slug)):
            tag = " [img]" if p.needs_image else ""
            print(f"{p.num:>3s}  {p.slug:<24s}  {p.hi} / {p.en}  ({p.category_en}, {p.family}){tag}")
        print(f"\nTotal shown: {len(rows)} / {len(presets)}")
    except BrokenPipeError:
        pass
    return 0


def _run_film_script(script_path: str, extra_argv: list[str]) -> int:
    old_argv = sys.argv
    sys.argv = [script_path, *extra_argv]
    try:
        runpy.run_path(script_path, run_name="__main__")
        return 0
    finally:
        sys.argv = old_argv


def _cmd_preview(slug: str, mode: str = "draft", still: float | None = None, tts: str = "none") -> int:
    get_preset(slug)
    script = os.path.join("styles", slug, "demo", "film.py")
    if not os.path.isfile(script):
        raise SystemExit(f"Demo script not found: {script}")
    out = os.path.join("out", f"{slug}_{mode}.mp4")
    argv = ["--draft" if mode == "draft" else "--hd", "--tts", tts, "--out", out]
    if still is not None:
        argv += ["--still", str(still)]
    return _run_film_script(script, argv)


def _render_one_demo(args: tuple[str, str, str, bool, bool, float]) -> tuple[str, bool, str]:
    slug, script, out_mp4, mode, check_only, frame_sec = args
    flag = "--draft" if mode == "draft" else "--hd"
    env = dict(os.environ)
    env["MOVIPY_PARALLEL"] = "1"
    cmd = [sys.executable, script, flag, "--out", out_mp4]
    if check_only:
        cmd.append("--check")
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        return slug, False, (r.stderr or r.stdout or "failed").strip()[-300:]
    if not check_only:
        r2 = subprocess.run([sys.executable, script, flag, "--still", "auto", "--out", out_mp4], capture_output=True, text=True, env=env)
        if r2.returncode != 0:
            return slug, False, (r2.stderr or r2.stdout or "still failed").strip()[-300:]
    return slug, True, ""


def _cmd_render_demos(
    mode: str = "draft",
    styles_arg: str = "all",
    check_only: bool = False,
    workers: int | None = None,
    out_dir: str = "out",
) -> int:
    presets = load_all_presets()
    if styles_arg == "all":
        slugs = sorted(presets.keys())
    else:
        slugs = [s.strip() for s in styles_arg.split(",") if s.strip()]

    tasks: list[tuple[str, str, str, bool, bool, float]] = []
    for slug in slugs:
        script = os.path.join("styles", slug, "demo", "film.py")
        if not os.path.isfile(script):
            print(f"SKIP {slug}: missing {script}")
            continue
        sj_path = os.path.join("styles", slug, "style.json")
        frame_sec = 4.5
        if os.path.isfile(sj_path):
            try:
                raw = json.loads(open(sj_path, encoding="utf-8").read())
                frame_sec = float(raw.get("frame_sec") or (float(raw.get("dur", 14.0)) * 0.45))
            except Exception:
                frame_sec = 4.5
        out_mp4 = os.path.join(out_dir, f"{slug}_{mode}.mp4")
        tasks.append((slug, script, out_mp4, mode, check_only, frame_sec))

    n_workers = max(1, workers if workers is not None else min(6, os.cpu_count() or 2))
    ok_count = 0
    failed: list[str] = []
    if n_workers == 1 or len(tasks) <= 1:
        for task in tasks:
            slug, ok, err = _render_one_demo(task)
            if ok:
                ok_count += 1
            else:
                failed.append(slug)
                print(f"FAIL {slug}: {err}")
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as pool:
            for slug, ok, err in pool.map(_render_one_demo, tasks):
                if ok:
                    ok_count += 1
                    print(f"[{ok_count}/{len(tasks)}] OK {slug}", flush=True)
                else:
                    failed.append(slug)
                    print(f"FAIL {slug}: {err}", flush=True)

    print(f"Completed {ok_count}/{len(tasks)} demos ({mode}), failed={len(failed)}")
    if failed:
        print("Failed slugs:", ", ".join(failed))
        return 1
    return 0


def _cmd_verify_hindi(out_png: str = "out/hindi_verify.png") -> int:
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    sentences = [
        "प्रक्षेपण प्रारंभ: अंतरिक्ष यात्रियों की धड़कन और स्वर्णिम किरणें।",
        "कृत्रिम बुद्धिमत्ता, ज्ञान-विज्ञान और भारतीय शिल्प का अद्भुत संगम।",
        "Launch sequence initiated: precision typography in Hindi & English.",
    ]
    w, h = 1280, 360
    im = Image.new("RGBA", (w, h), (13, 11, 9, 255))
    arr = fonts.np.array(im, dtype=fonts.np.uint8)
    for i, text in enumerate(sentences):
        role = "hi_sans" if fonts.has_devanagari(text) else "en_sans"
        bmp = fonts.render_shaped_rgba(text, size=34, color=(248, 240, 215, 255), role=role, bold=(i == 0))
        fonts.blit_rgba(arr, bmp, 48, 42 + i * 96)
    Image.fromarray(arr, mode="RGBA").convert("RGB").save(out_png)
    print(f"Verified Devanagari shaping (backend={fonts.shaping_backend()}) -> {out_png}")
    return 0


def _load_film_from_script(script_path: str):
    """Execute a declarative film.py script without triggering CLI render side effects."""
    from .film import Film

    old_argv = sys.argv
    sys.argv = [script_path, "--check"]
    try:
        ns = runpy.run_path(script_path, run_name="movipy_storyboard_import")
    except SystemExit:
        ns = {}
    finally:
        sys.argv = old_argv
    for key in ("film", "FILM"):
        val = ns.get(key)
        if isinstance(val, Film):
            return val
    for val in ns.values():
        if isinstance(val, Film):
            return val
    raise SystemExit(f"Could not find a Film instance in {script_path}; expose it as top-level `film`.")


def _cmd_storyboard(
    script_path: str,
    out_path: str = "out/storyboard.png",
    cols: int = 3,
    cell_w: int = 640,
    footer_h: int = 118,
    gutter: int = 8,
    slice_dir: str | None = None,
    strict: bool = False,
) -> int:
    from .checks import sheet

    film = _load_film_from_script(script_path)
    rep = sheet.render_storyboard(
        film,
        out_path=out_path,
        cols=cols,
        cell_w=cell_w,
        footer_h=footer_h,
        gutter=gutter,
        strict=strict,
        slice_dir=slice_dir,
    )
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    return 0


def _cmd_slice_grid(
    sheet_path: str,
    out_dir: str = "out/keyframes",
    cols: int | None = None,
    rows: int | None = None,
    cell_w: int | None = None,
    cell_h: int | None = None,
    footer_h: int = 118,
    gutter: int = 0,
) -> int:
    from .checks import sheet

    saved = sheet.slice_grid(
        sheet_path,
        out_dir=out_dir,
        cols=cols,
        rows=rows,
        cell_w=cell_w,
        cell_h=cell_h,
        footer_h=footer_h,
        gutter=gutter,
    )
    print(json.dumps({"sheet": sheet_path, "out_dir": out_dir, "count": len(saved), "files": saved}, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="movipy", description="Movipy Pure-Python Filmmaking CLI")
    sub = ap.add_subparsers(dest="cmd")

    p_st = sub.add_parser("styles", aliases=["list"], help="Browse all 101 styles")
    p_st.add_argument("--cat", default=None)
    p_st.add_argument("--search", default=None)

    p_pv = sub.add_parser("preview", help="Render or inspect a style demo")
    p_pv.add_argument("slug")
    p_pv.add_argument("--mode", default="draft", choices=("draft", "hd"))
    p_pv.add_argument("--still", type=float, default=None)
    p_pv.add_argument("--tts", default="none", choices=("none", "edge", "kokoro"))

    p_rd = sub.add_parser("render-demos", help="Batch render style demos")
    p_rd.add_argument("--mode", default="draft", choices=("draft", "hd"))
    p_rd.add_argument("--styles", default="all")
    p_rd.add_argument("--workers", type=int, default=None)
    p_rd.add_argument("--out-dir", default="out")
    p_rd.add_argument("--check", action="store_true")

    p_run = sub.add_parser("run", help="Run any declarative movipy film script")
    p_run.add_argument("script")
    p_run.add_argument("args", nargs=argparse.REMAINDER)

    p_vh = sub.add_parser("verify-hindi", help="Verify Devanagari HarfBuzz shaping")
    p_vh.add_argument("out", nargs="?", default="out/hindi_verify.png")

    p_sv = sub.add_parser("serve", help="Start local pure-Python gallery and render inspector")
    p_sv.add_argument("--host", default="127.0.0.1")
    p_sv.add_argument("--port", type=int, default=3000)

    p_ct = sub.add_parser("contract", help="Run motif, instrument, and narrative contract audits")
    p_ct.add_argument("--out", default="out/motif_contract.json")
    p_ct.add_argument("--golden", default=None)
    p_ct.add_argument("--film", default=None, help="Optional film.py path for narrative causality check")
    p_ct.add_argument("--shot-graph", default=None, help="Optional shot_graph.json / TREATMENT.json to cross-check shot_ids")
    p_ct.add_argument("--strict", action="store_true")

    p_sb = sub.add_parser("storyboard", help="Render clean-plate storyboard contact sheet with footer metadata")
    p_sb.add_argument("script")
    p_sb.add_argument("--out", default="out/storyboard.png")
    p_sb.add_argument("--cols", type=int, default=3)
    p_sb.add_argument("--cell-w", type=int, default=640)
    p_sb.add_argument("--footer-h", type=int, default=118)
    p_sb.add_argument("--gutter", type=int, default=8)
    p_sb.add_argument("--slice-dir", default=None)
    p_sb.add_argument("--strict", action="store_true")

    p_sg = sub.add_parser("slice-grid", help="Slice a storyboard contact sheet into clean 16:9 keyframes")
    p_sg.add_argument("sheet")
    p_sg.add_argument("--out-dir", default="out/keyframes")
    p_sg.add_argument("--cols", type=int, default=None)
    p_sg.add_argument("--rows", type=int, default=None)
    p_sg.add_argument("--cell-w", type=int, default=None)
    p_sg.add_argument("--cell-h", type=int, default=None)
    p_sg.add_argument("--footer-h", type=int, default=118)
    p_sg.add_argument("--gutter", type=int, default=0)

    p_qc = sub.add_parser("qc", help="Run ffprobe, duration, and loudness QC checks on an MP4")
    p_qc.add_argument("media")
    p_qc.add_argument("--slug", default="")
    p_qc.add_argument("--dur", type=float, default=None)
    p_qc.add_argument("--out", default=None)
    p_qc.add_argument("--strict", action="store_true")

    p_bc = sub.add_parser("bench-canvas", help="Measure 1080p Canvas frame time and PIL buffer aliasing")
    p_bc.add_argument("--iters", type=int, default=20)

    args = ap.parse_args(argv)
    if args.cmd in ("styles", "list"):
        return _cmd_styles(cat=args.cat, search=args.search)
    if args.cmd == "preview":
        return _cmd_preview(args.slug, mode=args.mode, still=args.still, tts=args.tts)
    if args.cmd == "render-demos":
        return _cmd_render_demos(mode=args.mode, styles_arg=args.styles, check_only=args.check, workers=args.workers, out_dir=args.out_dir)
    if args.cmd == "run":
        return _run_film_script(args.script, args.args)
    if args.cmd == "verify-hindi":
        return _cmd_verify_hindi(args.out)
    if args.cmd == "serve":
        from . import server

        server.main(host=args.host, port=args.port)
        return 0
    if args.cmd == "storyboard":
        return _cmd_storyboard(
            args.script,
            out_path=args.out,
            cols=args.cols,
            cell_w=args.cell_w,
            footer_h=args.footer_h,
            gutter=args.gutter,
            slice_dir=args.slice_dir,
            strict=args.strict,
        )
    if args.cmd == "slice-grid":
        return _cmd_slice_grid(
            args.sheet,
            out_dir=args.out_dir,
            cols=args.cols,
            rows=args.rows,
            cell_w=args.cell_w,
            cell_h=args.cell_h,
            footer_h=args.footer_h,
            gutter=args.gutter,
        )
    if args.cmd == "contract":
        from .checks import contracts

        if args.film:
            nrep = contracts.audit_narrative_film(args.film, shot_graph_path=args.shot_graph, strict=args.strict)
            print(json.dumps(nrep, indent=2, ensure_ascii=False))
            return 1 if (args.strict and nrep["status"] == "FAIL") else 0
        rep = contracts.run_motif_contract_test(out_json=args.out, golden_path=args.golden, strict=args.strict)
        print(
            f"Contract audit: {rep['total_styles']} styles "
            f"(dedicated={rep['motif_summary']['dedicated']}, "
            f"shared={rep['motif_summary']['shared']}, "
            f"generic_fallback={rep['motif_summary']['generic_fallback']}), "
            f"voices={rep['voice_summary']['dedicated']}/{rep['total_styles']}, "
            f"pixel_contract={rep['pixel_contract_status']}"
        )
        return 0
    if args.cmd == "qc":
        from .checks import qc

        rep = qc.run_media_qc(args.media, slug=args.slug, expected_dur=args.dur)
        if args.out:
            qc.write_qc_report(rep, args.out)
        print(json.dumps(rep, indent=2))
        return 1 if (args.strict and rep["status"] == "FAIL") else 0
    if args.cmd == "bench-canvas":
        from .canvas import benchmark_canvas

        print(json.dumps(benchmark_canvas(iters=args.iters), indent=2))
        return 0
    ap.print_help()
    return 0
