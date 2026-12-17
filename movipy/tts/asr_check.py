"""Hindi (Devanagari) + English ASR verification helper (lazy faster-whisper)."""
from __future__ import annotations

import difflib
import re
import unicodedata
from ..fonts import has_devanagari


def normalize_hi(text: str) -> str:
    s = unicodedata.normalize("NFC", text)
    s = re.sub(r"[\s।,.!?;:\"'()\-–—]+", "", s)
    return s


def normalize_en(text: str) -> list[str]:
    return [re.sub(r"[^a-z0-9]", "", w) for w in text.lower().split() if re.sub(r"[^a-z0-9]", "", w)]


def compare_line(want: str, got: str, threshold: float = 0.88) -> tuple[bool, str]:
    if has_devanagari(want):
        a, b = normalize_hi(want), normalize_hi(got)
        r = difflib.SequenceMatcher(None, a, b).ratio() if (a or b) else 1.0
        return r >= threshold, ("" if r >= threshold else f"hi similarity {r:.3f} < {threshold}")
    a, b = normalize_en(want), normalize_en(got)
    return a == b, ("" if a == b else f"en mismatch: {a} != {b}")
