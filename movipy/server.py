"""Pure-Python zero-JS HTTP server on port 3000 for inspecting Movipy styles and renders."""
from __future__ import annotations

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


def _load_styles() -> list[dict]:
    items = []
    if not STYLES_DIR.exists():
        return items
    for sjson in sorted(STYLES_DIR.glob("*/style.json")):
        try:
            data = json.loads(sjson.read_text(encoding="utf-8"))
            items.append(data)
        except Exception:
            continue
    def _sort_key(d: dict) -> tuple[int, str]:
        raw = str(d.get("num", "999"))
        return (int(raw) if raw.isdigit() else 999, str(d.get("slug", "")))

    items.sort(key=_sort_key)
    return items


def _find_renders() -> dict[str, dict[str, str]]:
    renders: dict[str, dict[str, str]] = {}
    if not OUT_DIR.exists():
        return renders
    for p in sorted(OUT_DIR.iterdir()):
        if not p.is_file():
            continue
        m = re.match(r"^([a-z0-9-]+)_(hd|draft)(?:_still)?\.(mp4|png|srt)$", p.name)
        if not m:
            continue
        slug, quality, ext = m.groups()
        entry = renders.setdefault(slug, {})
        key = f"{quality}_{'still' if '_still' in p.name else ext}"
        entry[key] = f"/out/{p.name}"
    return renders


def _render_home_html() -> bytes:
    styles = _load_styles()
    renders = _find_renders()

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
        line = str(s.get("line", ""))
        r = renders.get(slug, {})

        media_parts = []
        if "hd_mp4" in r:
            media_parts.append(f'<a href="{html.escape(r["hd_mp4"])}">HD MP4</a>')
        if "draft_mp4" in r:
            media_parts.append(f'<a href="{html.escape(r["draft_mp4"])}">Draft MP4</a>')
        if "hd_still" in r:
            media_parts.append(f'<a href="{html.escape(r["hd_still"])}">Still PNG</a>')
        if "hd_srt" in r or "draft_srt" in r:
            srt = r.get("hd_srt") or r.get("draft_srt", "")
            media_parts.append(f'<a href="{html.escape(srt)}">SRT</a>')

        media_html = (
            f'<div class="links">{" · ".join(media_parts)}</div>'
            if media_parts
            else f'<div class="cmd">movipy preview {html.escape(slug)} --mode draft</div>'
        )
        cards_html.append(
            f"""<article class="card">
  <div class="swatch" style="background:{html.escape(bg)};border-bottom:4px solid {html.escape(accent)};">
    <span class="num">{html.escape(num)}</span>
    <span class="fam">{html.escape(fam)}</span>
  </div>
  <div class="body">
    <div class="hi">{html.escape(hi)}</div>
    <h2>{html.escape(en)}</h2>
    <div class="meta">{html.escape(cat)} · <code>{html.escape(slug)}</code></div>
    <p>{html.escape(line)}</p>
    {media_html}
  </div>
</article>"""
        )

    featured_videos = []
    for slug in (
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
        if vid:
            poster = f' poster="{html.escape(r["hd_still"])}"' if "hd_still" in r else ""
            featured_videos.append(
                f"""<div class="vid-card">
  <video controls preload="metadata" playsinline{poster}>
    <source src="{html.escape(vid)}" type="video/mp4">
  </video>
  <div class="vid-cap"><code>{html.escape(slug)}</code> — <a href="{html.escape(vid)}">{html.escape(vid)}</a></div>
</div>"""
            )

    featured_section = (
        f'<section class="showcase"><h2>Rendered Pure-Python Previews</h2><div class="vid-grid">{"".join(featured_videos)}</div></section>'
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
  header {{ padding:32px 24px 20px; border-bottom:1px solid var(--line); max-width:1280px; margin:0 auto; }}
  h1 {{ margin:0 0 8px; font-size:28px; letter-spacing:-0.02em; }}
  .sub {{ color:var(--muted); margin:0 0 14px; font-size:15px; }}
  .cli {{ display:flex; flex-wrap:wrap; gap:10px; }}
  code {{ background:#1d222c; padding:3px 8px; border-radius:4px; font-size:13px; color:#ffd166; }}
  main {{ max-width:1280px; margin:0 auto; padding:24px; }}
  .showcase {{ margin-bottom:32px; }}
  .showcase h2 {{ font-size:18px; margin:0 0 14px; }}
  .vid-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:16px; }}
  .vid-card {{ background:var(--card); border:1px solid var(--line); border-radius:8px; overflow:hidden; padding:10px; }}
  .vid-card video {{ width:100%; border-radius:4px; background:#000; display:block; }}
  .vid-cap {{ margin-top:8px; font-size:13px; color:var(--muted); }}
  .vid-cap a {{ color:#8ecae6; text-decoration:none; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(270px,1fr)); gap:16px; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:8px; overflow:hidden; display:flex; flex-direction:column; }}
  .swatch {{ height:56px; padding:10px 14px; display:flex; justify-content:space-between; align-items:center; font-size:12px; font-weight:700; color:#fff; text-shadow:0 1px 3px rgba(0,0,0,.75); }}
  .body {{ padding:14px; display:flex; flex-direction:column; gap:6px; flex:1; }}
  .hi {{ font-size:15px; font-weight:600; color:#ffd166; }}
  .card h2 {{ margin:0; font-size:17px; }}
  .meta {{ font-size:12px; color:var(--muted); }}
  .card p {{ margin:4px 0 8px; font-size:13px; color:#cdd4df; flex:1; }}
  .cmd {{ font-family:monospace; font-size:11px; color:#9aa3b2; background:#101318; padding:6px 8px; border-radius:4px; }}
  .links {{ font-size:13px; }}
  .links a {{ color:#8ecae6; text-decoration:none; font-weight:600; }}
</style>
</head>
<body>
<header>
  <h1>Movipy · Pure-Python Film Engine</h1>
  <p class="sub">{len(styles)} styles · Zero JavaScript · HarfBuzz Hindi (Devanagari) + English · Single-buffer CPU/SIMD + FFmpeg pipe</p>
  <div class="cli">
    <code>movipy list</code>
    <code>movipy preview swiss-motion --mode draft</code>
    <code>python styles/swiss-motion/demo/film.py --hd</code>
  </div>
</header>
<main>
  {featured_section}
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

        if req_path.startswith("/out/"):
            rel = Path(req_path.lstrip("/"))
            target = (ROOT / rel).resolve()
            if target.parent == OUT_DIR.resolve() or OUT_DIR.resolve() in target.parents:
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

