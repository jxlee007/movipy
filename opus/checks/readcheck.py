"""Devanagari (Hindi) + English reading-time verification (replaces legacy readcheck.mjs).

Formula: need = max(min_hold, hindi_chars / 6.5 + english_chars / 15.0 + 1.5), default min_hold = 1.8 s.
"""
from __future__ import annotations

import re

DEVANAGARI_CHAR = re.compile(r"[\u0900-\u097F]")


def required_hold(
    text: str,
    hi_cps: float = 6.5,
    en_cps: float = 15.0,
    pad: float = 1.5,
    min_hold: float = 1.8,
) -> float:
    hi = 0
    en = 0
    for ch in text:
        if ch.isspace():
            continue
        if DEVANAGARI_CHAR.match(ch):
            hi += 1
        else:
            en += 1
    return max(min_hold, hi / hi_cps + en / en_cps + pad)


def check_frames(
    samples: list[tuple[float, list[dict]]],
    w: int,
    h: int,
    step: float,
    dur: float,
    min_hold: float = 1.8,
) -> tuple[bool, list[str]]:
    seen: dict[str, dict] = {}
    partial: dict[str, dict] = {}
    lines: list[str] = []

    for t, boxes in samples:
        vis = set()
        for b in boxes:
            bid = str(b["id"])
            txt = b["text"]
            key = f"{bid}\0{txt}"
            if b.get("pass"):
                continue
            if not (b["x0"] >= 0 and b["y0"] >= 0 and b["x1"] <= w and b["y1"] <= h):
                partial.setdefault(key, {"id": bid, "text": txt, "t0": t})
                continue
            vis.add(key)
            s = seen.setdefault(key, {"id": bid, "text": txt, "t0": t, "run": 0.0, "done": False})
            if not s["done"]:
                s["run"] = min(t + step, dur) - s["t0"]
        for k, s in seen.items():
            if k not in vis:
                s["done"] = True

    for k in list(partial):
        if k in seen:
            del partial[k]

    bad = 0
    for s in seen.values():
        need = required_hold(s["text"], min_hold=min_hold)
        ok = s["run"] >= need - 1e-6
        if not ok:
            bad += 1
        lines.append(
            f"{'OK ' if ok else 'BAD'} {s['id']:<18s} t={s['t0']:5.2f}s need={need:4.2f}s got={s['run']:4.2f}s {s['text'][:32]!r}"
        )
    for s in partial.values():
        bad += 1
        lines.append(f"BAD {s['id']:<18s} t={s['t0']:5.2f}s out-of-frame {s['text'][:32]!r}")
    return bad == 0, lines
