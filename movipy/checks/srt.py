"""Bilingual Hindi (top) + English (bottom) SRT subtitle writer."""
from __future__ import annotations

from typing import Sequence


def fmt_ts(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    return f"{ms // 3600000:02d}:{(ms // 60000) % 60:02d}:{(ms // 1000) % 60:02d},{ms % 1000:03d}"


def build_srt(cues: Sequence[dict]) -> str:
    ordered = sorted((dict(c) for c in cues), key=lambda c: float(c["t0"]))
    for k in range(len(ordered) - 1):
        ordered[k]["t1"] = min(float(ordered[k]["t1"]), float(ordered[k + 1]["t0"]))
    blocks = []
    for idx, c in enumerate(ordered, start=1):
        hi = str(c.get("hi", "")).strip()
        en = str(c.get("en", "")).strip()
        if hi and en:
            body = f"{hi}\n{en}"
        else:
            body = hi or en or str(c.get("text", "")).strip()
        blocks.append(f"{idx}\n{fmt_ts(float(c['t0']))} --> {fmt_ts(float(c['t1']))}\n{body}\n")
    return "\n".join(blocks)


def write_srt(cues: Sequence[dict], path: str) -> int:
    text = build_srt(cues)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return len(cues)
