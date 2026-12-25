"""Pure-Python zero-JS HTTP server on port 3000 for inspecting Movipy styles and renders."""
from __future__ import annotations

import ast
import html
import json
import mimetypes
import os
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
STYLES_DIR = ROOT / "styles"
OUT_DIR = ROOT / "out"
DOCS_CARDS_DIR = ROOT / "docs" / "readme" / "cards"
PRESETS_FILE = ROOT / "movipy" / "presets" / "__init__.py"
README_INDEX_FILE = STYLES_DIR / "README.md"


def _load_preset_overrides() -> tuple[dict[str, str], dict[str, tuple]]:
    cat_family: dict[str, str] = {}
    slug_overrides: dict[str, tuple] = {}
    if not PRESETS_FILE.is_file():
        return cat_family, slug_overrides
    try:
        tree = ast.parse(PRESETS_FILE.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "_CATEGORY_FAMILY":
                        cat_family = ast.literal_eval(node.value)
                    elif isinstance(target, ast.Name) and target.id == "_SLUG_OVERRIDES":
                        slug_overrides = ast.literal_eval(node.value)
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
                if node.target.id == "_CATEGORY_FAMILY":
                    cat_family = ast.literal_eval(node.value)
                elif node.target.id == "_SLUG_OVERRIDES":
                    slug_overrides = ast.literal_eval(node.value)
    except Exception:
        pass
    return cat_family, slug_overrides


def _load_readme_index() -> dict[str, dict]:
    indexed: dict[str, dict] = {}
    if not README_INDEX_FILE.is_file():
        return indexed
    cur_cat_en = ""
    cur_cat_hi = ""
    for raw_line in README_INDEX_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            heading = line[3:].strip()
            if " · " in heading:
                cur_cat_en, cur_cat_hi = (part.strip() for part in heading.split(" · ", 1))
            else:
                cur_cat_en, cur_cat_hi = heading, ""
            continue
        m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*\[`([a-z0-9-]+)`\]", line)
        if not m:
            continue
        num, en_name, hi_name, slug = m.groups()
        needs_image = "✦" in en_name
        indexed[slug] = {
            "slug": slug,
            "num": num,
            "en": en_name.replace("✦", "").strip(),
            "hi": hi_name.strip(),
            "category_en": cur_cat_en,
            "category_hi": cur_cat_hi,
            "needs_image": needs_image,
        }
    return indexed


def _find_poster_url(slug: str) -> str | None:
    if (STYLES_DIR / slug / "poster.jpg").is_file():
        return f"/styles/{slug}/poster.jpg"
    if (DOCS_CARDS_DIR / f"{slug}-poster.webp").is_file():
        return f"/docs/readme/cards/{slug}-poster.webp"
    return None


def _load_styles() -> list[dict]:
    by_slug: dict[str, dict] = _load_readme_index()
    cat_family, slug_overrides = _load_preset_overrides()

    if STYLES_DIR.exists():
        for sjson in sorted(STYLES_DIR.glob("*/style.json")):
            if sjson.parent.name == "_template":
                continue
            try:
                data = json.loads(sjson.read_text(encoding="utf-8"))
                slug = str(data.get("slug", sjson.parent.name))
                merged = dict(by_slug.get(slug, {}))
                merged.update(data)
                merged["slug"] = slug
                by_slug[slug] = merged
            except Exception:
                continue

    items: list[dict] = []
    for slug, data in by_slug.items():
        cat_en = str(data.get("category_en", ""))
        fam = data.get("family") or cat_family.get(cat_en, "")
        if fam:
            data["family"] = fam
        if "palette" not in data and slug in slug_overrides:
            ov = slug_overrides[slug]
            data["palette"] = {"bg": ov[0], "fg": ov[1], "accent": ov[2], "alt": ov[3]}
        poster = _find_poster_url(slug)
        if poster:
            data["poster_url"] = poster
        items.append(data)

    def _sort_key(d: dict) -> tuple[int, str]:
        raw = str(d.get("num", "999"))
        return (int(raw) if raw.isdigit() else 999, str(d.get("slug", "")))

    items.sort(key=_sort_key)
    return items


def _find_renders() -> dict[str, dict[str, str]]:
    renders: dict[str, dict[str, str]] = {}
    if not OUT_DIR.exists():
        return renders
    for base, prefix in ((OUT_DIR, "/out"), (OUT_DIR / "demos", "/out/demos")):
        if not base.is_dir():
            continue
        for p in sorted(base.iterdir()):
            if not p.is_file():
                continue
            m = re.match(r"^([a-z0-9-]+)_(hd|draft)(?:_still)?\.(mp4|png|srt)$", p.name)
            if m:
                slug, quality, ext = m.groups()
                key = f"{quality}_{'still' if '_still' in p.name else ext}"
            else:
                m2 = re.match(r"^([a-z0-9-]+?)(_still)?\.(mp4|png|srt)$", p.name)
                if not m2:
                    continue
                slug, is_still, ext = m2.groups()
                key = f"draft_{'still' if is_still else ext}"
            entry = renders.setdefault(slug, {})
            entry.setdefault(key, f"{prefix}/{p.name}")
    return renders


def _is_light_hex(hex_col: str) -> bool:
    s = hex_col.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) < 6:
        return False
    try:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return (0.299 * r + 0.587 * g + 0.114 * b) > 150
    except ValueError:
        return False


def _load_contract_report() -> dict:
    report_path = OUT_DIR / "motif_contract.json"
    if report_path.is_file():
        try:
            return json.loads(report_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    contracts_file = ROOT / "movipy" / "checks" / "contracts.py"
    if contracts_file.is_file():
        try:
            import importlib.util

            spec = importlib.util.spec_from_file_location("movipy_contracts_srv", contracts_file)
            if spec is not None and spec.loader is not None:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                audit = mod.audit_coverage()
                audit["pixel_contract_status"] = "pending_runtime"
                return audit
        except Exception:
            pass
    return {
        "total_styles": 0,
        "motif_summary": {"dedicated": 0, "shared": 0, "generic_fallback": 0},
        "voice_summary": {"dedicated": 0, "fallback": 0},
        "pixel_contract_status": "pending_runtime",
        "styles": {},
    }


def _load_qc_reports() -> dict[str, dict]:
    out: dict[str, dict] = {}
    qc_dir = OUT_DIR / "qc"
    if not qc_dir.is_dir():
        return out
    for p in sorted(qc_dir.glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            out[str(data.get("slug") or p.stem)] = data
        except Exception:
            continue
    return out


def _render_home_html() -> bytes:
    styles = _load_styles()
    renders = _find_renders()
    contract = _load_contract_report()
    contract_styles = contract.get("styles") or {}
    qc_reports = _load_qc_reports()
    motif_sum = contract.get("motif_summary") or {}
    voice_sum = contract.get("voice_summary") or {}
    total_contract = int(contract.get("total_styles") or len(styles))
    pixel_status = str(contract.get("pixel_contract_status") or "pending_runtime")
    qc_pass = sum(1 for r in qc_reports.values() if r.get("status") == "PASS")
    qc_fail = sum(1 for r in qc_reports.values() if r.get("status") == "FAIL")
    rendered_count = sum(1 for s in styles if ("hd_mp4" in renders.get(str(s.get("slug", "")), {}) or "draft_mp4" in renders.get(str(s.get("slug", "")), {})))

    cards_html: list[str] = []
    for s in styles:
        slug = str(s.get("slug", ""))
        num = str(s.get("num", ""))
        en = str(s.get("en", slug))
        hi = str(s.get("hi", ""))
        cat = str(s.get("category_en", ""))
        fam = str(s.get("family", ""))
        pal = s.get("palette") or {}
        bg = str(pal.get("bg", "#141414"))
        accent = str(pal.get("accent", "#e11d48"))
        swatch_fg = "#14161a" if _is_light_hex(bg) else "#ffffff"
        line = str(s.get("line", ""))
        r = renders.get(slug, {})

        vid = r.get("hd_mp4") or r.get("draft_mp4")
        still = r.get("hd_still") or r.get("draft_still")
        poster_url = s.get("poster_url")
        if vid:
            poster = f' poster="{html.escape(still)}"' if still else ""
            preview_html = (
                f'<div class="card-media"><video controls preload="metadata" playsinline{poster}>'
                f'<source src="{html.escape(vid)}" type="video/mp4"></video></div>'
            )
        elif still:
            preview_html = f'<div class="card-media"><img src="{html.escape(still)}" alt="{html.escape(en)}" loading="lazy"></div>'
        elif poster_url:
            preview_html = f'<div class="card-media"><img src="{html.escape(str(poster_url))}" alt="{html.escape(en)}" loading="lazy"></div>'
        else:
            preview_html = ""

        media_parts = []
        if "hd_mp4" in r:
            media_parts.append(f'<a href="{html.escape(r["hd_mp4"])}">HD MP4</a>')
        if "draft_mp4" in r:
            media_parts.append(f'<a href="{html.escape(r["draft_mp4"])}">Draft MP4</a>')
        if still:
            media_parts.append(f'<a href="{html.escape(still)}">Still PNG</a>')
        if "hd_srt" in r or "draft_srt" in r:
            srt = r.get("hd_srt") or r.get("draft_srt", "")
            media_parts.append(f'<a href="{html.escape(srt)}">SRT</a>')

        c_entry = contract_styles.get(slug) or {}
        m_status = str(c_entry.get("motif_status", "generic_fallback"))
        routine_group = str(c_entry.get("routine_group", "family_generic"))
        v_status = str(c_entry.get("voice_status", "fallback"))
        s_role = str(c_entry.get("sound_role", ""))
        if m_status == "dedicated":
            motif_tag = '<span class="tag tag-ok">Dedicated</span>'
        elif m_status == "shared":
            motif_tag = f'<span class="tag tag-warn" title="Shared routine: {html.escape(routine_group)}">Shared: {html.escape(routine_group)}</span>'
        else:
            motif_tag = '<span class="tag tag-bad">Generic Fallback</span>'

        voice_tag = (
            f'<span class="tag tag-ok">Voice: {html.escape(s_role)}</span>'
            if (v_status == "dedicated" and s_role)
            else f'<span class="tag tag-bad">Voice Fallback</span>'
        )
        qc_rep = qc_reports.get(slug)
        if qc_rep is None:
            qc_tag = '<span class="tag tag-muted">QC: Not Run</span>'
        elif qc_rep.get("status") == "PASS":
            qc_tag = '<span class="tag tag-ok">QC: PASS</span>'
        elif qc_rep.get("status") == "FAIL":
            failed = ", ".join(str(x) for x in (qc_rep.get("failed_gates") or []))
            qc_tag = f'<span class="tag tag-bad" title="{html.escape(failed)}">QC: FAIL</span>'
        else:
            qc_tag = '<span class="tag tag-muted">QC: Skip</span>'

        media_html = (
            f'<div class="links">{" · ".join(media_parts)}</div>'
            if media_parts
            else f'<div class="cmd">movipy preview {html.escape(slug)} --mode draft</div>'
        )
        cards_html.append(
            f"""<article class="card">
  <div class="swatch" style="background:{html.escape(bg)};color:{swatch_fg};border-bottom:4px solid {html.escape(accent)};">
    <span class="num">#{html.escape(num)}</span>
    <span class="fam">{html.escape(fam)}</span>
  </div>
  {preview_html}
  <div class="body">
    <div class="hi">{html.escape(hi)}</div>
    <h2>{html.escape(en)}</h2>
    <div class="meta">{html.escape(cat)} · <code>{html.escape(slug)}</code></div>
    <div class="tags">{motif_tag}{voice_tag}{qc_tag}</div>
    <p>{html.escape(line)}</p>
    {media_html}
  </div>
</article>"""
        )

    featured_videos = []
    for slug in (
        "impasto",
        "watercolor",
        "twilight-cape-toon",
        "angular-ninja-toon",
        "swiss-motion",
        "firefly-pointillism",
        "lowpoly-island",
        "security-xray",
        "ink-wash",
    ):
        r = renders.get(slug, {})
        vid = r.get("hd_mp4") or r.get("draft_mp4")
        still = r.get("hd_still") or r.get("draft_still")
        if vid:
            poster = f' poster="{html.escape(still)}"' if still else ""
            featured_videos.append(
                f"""<div class="vid-card">
  <video controls preload="metadata" playsinline{poster}>
    <source src="{html.escape(vid)}" type="video/mp4">
  </video>
  <div class="vid-cap"><code>{html.escape(slug)}</code> — <a href="{html.escape(vid)}">{html.escape(vid)}</a></div>
</div>"""
            )

    featured_section = (
        f'<section class="showcase"><h2>Featured Pure-Python Previews</h2><div class="vid-grid">{"".join(featured_videos)}</div></section>'
        if featured_videos
        else ""
    )

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Movipy · Pure-Python Film Engine (Hindi + English)</title>
<style>
  :root {{ color-scheme: dark; --bg:#0d0f12; --card:#161920; --line:#272c36; --fg:#f2f4f8; --muted:#9aa3b2; --accent:#e63946; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family: system-ui, -apple-system, 'Noto Sans Devanagari', sans-serif; background:var(--bg); color:var(--fg); line-height:1.45; }}
  header {{ padding:32px 24px 20px; border-bottom:1px solid var(--line); max-width:1360px; margin:0 auto; }}
  h1 {{ margin:0 0 8px; font-size:28px; letter-spacing:-0.02em; }}
  .sub {{ color:var(--muted); margin:0 0 14px; font-size:15px; }}
  .cli {{ display:flex; flex-wrap:wrap; gap:10px; }}
  code {{ background:#1d222c; padding:3px 8px; border-radius:4px; font-size:13px; color:#ffd166; }}
  main {{ max-width:1360px; margin:0 auto; padding:24px; }}
  .showcase {{ margin-bottom:32px; }}
  .showcase h2, .catalog-hd {{ font-size:18px; margin:0 0 14px; }}
  .vid-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:16px; }}
  .vid-card {{ background:var(--card); border:1px solid var(--line); border-radius:8px; overflow:hidden; padding:10px; }}
  .vid-card video {{ width:100%; aspect-ratio:16/9; border-radius:4px; background:#000; display:block; }}
  .vid-cap {{ margin-top:8px; font-size:13px; color:var(--muted); }}
  .vid-cap a {{ color:#8ecae6; text-decoration:none; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(290px,1fr)); gap:16px; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:8px; overflow:hidden; display:flex; flex-direction:column; }}
  .swatch {{ height:44px; padding:8px 14px; display:flex; justify-content:space-between; align-items:center; font-size:12px; font-weight:700; }}
  .card-media {{ background:#07090d; border-bottom:1px solid var(--line); }}
  .card-media video, .card-media img {{ width:100%; aspect-ratio:16/9; object-fit:cover; display:block; background:#000; }}
  .body {{ padding:14px; display:flex; flex-direction:column; gap:6px; flex:1; }}
  .hi {{ font-size:15px; font-weight:600; color:#ffd166; }}
  .card h2 {{ margin:0; font-size:17px; }}
  .meta {{ font-size:12px; color:var(--muted); }}
  .card p {{ margin:4px 0 8px; font-size:13px; color:#cdd4df; flex:1; }}
  .cmd {{ font-family:monospace; font-size:11px; color:#9aa3b2; background:#101318; padding:6px 8px; border-radius:4px; }}
  .links {{ font-size:13px; }}
  .links a {{ color:#8ecae6; text-decoration:none; font-weight:600; }}
  .audit-strip {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; margin:16px 0 14px; }}
  .stat {{ background:var(--card); border:1px solid var(--line); border-radius:6px; padding:10px 12px; }}
  .stat .k {{ font-size:11px; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); }}
  .stat .v {{ font-size:19px; font-weight:700; margin-top:2px; font-variant-numeric:tabular-nums; }}
  .v-ok {{ color:#4ade80; }}
  .v-warn {{ color:#fbbf24; }}
  .v-bad {{ color:#f87171; }}
  .tags {{ display:flex; flex-wrap:wrap; gap:5px; margin:2px 0 4px; }}
  .tag {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:10px; letter-spacing:0.02em; padding:2px 6px; border-radius:3px; border:1px solid var(--line); white-space:nowrap; }}
  .tag-ok {{ color:#86efac; border-color:#166534; background:#052e16; }}
  .tag-warn {{ color:#fde68a; border-color:#92400e; background:#271a05; }}
  .tag-bad {{ color:#fca5a5; border-color:#991b1b; background:#2b0d0d; }}
  .tag-muted {{ color:#9aa3b2; border-color:#2d3340; background:#11141a; }}
</style>
</head>
<body>
<header>
  <h1>Movipy · Pure-Python Film Engine</h1>
  <p class="sub">{len(styles)} styles ({rendered_count}/{len(styles)} rendered) · Zero JavaScript · HarfBuzz Hindi (Devanagari) + English · Single-buffer CPU/SIMD + FFmpeg pipe</p>
  <div class="audit-strip">
    <div class="stat"><div class="k">Dedicated Motifs</div><div class="v v-ok">{int(motif_sum.get("dedicated", 0))} / {total_contract}</div></div>
    <div class="stat"><div class="k">Shared Routines</div><div class="v v-warn">{int(motif_sum.get("shared", 0))} / {total_contract}</div></div>
    <div class="stat"><div class="k">Generic Fallback</div><div class="v v-bad">{int(motif_sum.get("generic_fallback", 0))} / {total_contract}</div></div>
    <div class="stat"><div class="k">Audio Voices</div><div class="v v-ok">{int(voice_sum.get("dedicated", 0))} / {total_contract}</div></div>
    <div class="stat"><div class="k">Pixel Contract</div><div class="v {'v-ok' if pixel_status == 'PASS' else ('v-bad' if pixel_status == 'FAIL' else 'v-warn')}">{html.escape(pixel_status.replace('_', ' ').upper())}</div></div>
    <div class="stat"><div class="k">QC Reports</div><div class="v">{qc_pass} pass · {qc_fail} fail · {max(0, len(styles) - qc_pass - qc_fail)} unrun</div></div>
  </div>
  <div class="cli">
    <code>movipy list</code>
    <code>movipy contract --strict</code>
    <code>movipy preview swiss-motion --mode draft</code>
    <code><a href="/contract.json" style="color:#8ecae6;text-decoration:none;">/contract.json</a></code>
  </div>
</header>
<main>
  {featured_section}
  <h2 class="catalog-hd">All {len(styles)} Styles ({rendered_count} Playable Demos)</h2>
  <section class="grid">
    {"".join(cards_html)}
  </section>
</main>
</body>
</html>
"""
    return doc.encode("utf-8")


class _MovipyHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


class MovipyPreviewHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args) -> None:
        pass

    def _send_file(self, path: Path) -> None:
        if not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not Found")
            return
        size = path.stat().st_size
        ctype, _ = mimetypes.guess_type(str(path))
        if path.suffix == ".srt":
            ctype = "text/plain; charset=utf-8"
        ctype = ctype or "application/octet-stream"

        range_hdr = self.headers.get("Range")
        if range_hdr and range_hdr.startswith("bytes="):
            spec = range_hdr[6:].split(",")[0].strip()
            start_s, _, end_s = spec.partition("-")
            start = int(start_s) if start_s else 0
            end = int(end_s) if end_s else size - 1
            end = min(end, size - 1)
            # Keep single HTTP/1.1 206 responses well below Cloud Run's 32 MiB ceiling.
            max_chunk = 4 * 1024 * 1024
            if (end - start + 1) > max_chunk:
                end = start + max_chunk - 1
            if start > end or start < 0:
                self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                return
            length = end - start + 1
            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(length))
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            if self.command != "HEAD":
                try:
                    with path.open("rb") as f:
                        f.seek(start)
                        rem = length
                        while rem > 0:
                            chunk = f.read(min(65536, rem))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            rem -= len(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(size))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        if self.command != "HEAD":
            try:
                with path.open("rb") as f:
                    while True:
                        chunk = f.read(65536)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                return

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        req_path = unquote(self.path.split("?", 1)[0])
        if req_path in ("/", "/index.html"):
            body = _render_home_html()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                try:
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    return
            return

        if req_path == "/favicon.ico":
            self.send_response(HTTPStatus.NO_CONTENT)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        if req_path == "/contract.json":
            payload = json.dumps(_load_contract_report(), ensure_ascii=False).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            if self.command != "HEAD":
                try:
                    self.wfile.write(payload)
                except (BrokenPipeError, ConnectionResetError):
                    return
            return

        if req_path.startswith("/out/"):
            rel = Path(req_path.lstrip("/"))
            target = (ROOT / rel).resolve()
            if target.parent == OUT_DIR.resolve() or OUT_DIR.resolve() in target.parents:
                self._send_file(target)
                return

        if req_path.startswith("/docs/readme/cards/"):
            rel = Path(req_path.lstrip("/"))
            target = (ROOT / rel).resolve()
            cards_root = DOCS_CARDS_DIR.resolve()
            if target.parent == cards_root and target.suffix.lower() in (".webp", ".jpg", ".jpeg", ".png"):
                self._send_file(target)
                return

        m_poster = re.match(r"^/styles/([a-z0-9-]+)/poster\.jpg$", req_path)
        if m_poster:
            target = (STYLES_DIR / m_poster.group(1) / "poster.jpg").resolve()
            if STYLES_DIR.resolve() in target.parents:
                self._send_file(target)
                return

        self.send_error(HTTPStatus.NOT_FOUND, "Not Found")


def main(host: str | None = None, port: int | None = None) -> None:
    bind_host = host if host is not None else os.environ.get("HOST", "0.0.0.0")
    bind_port = int(port if port is not None else os.environ.get("PORT", "3000"))
    srv = _MovipyHTTPServer((bind_host, bind_port), MovipyPreviewHandler)
    print(f"Movipy pure-Python preview server listening on http://{bind_host}:{bind_port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()

