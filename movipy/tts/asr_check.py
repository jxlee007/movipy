"""Hindi (Devanagari) + English ASR verification helper (lazy faster-whisper)."""
from __future__ import annotations

import argparse
import difflib
import re
import unicodedata

from ..fonts import has_devanagari

_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

_ONES = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
    "seventeen", "eighteen", "nineteen",
)
_TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
_NUM_WORDS = set(_ONES) | {w for w in _TENS if w} | {"hundred", "thousand"}


def load_model(model_size: str = "small", device: str = "cpu", compute_type: str = "int8"):
    """Lazily import faster-whisper only when transcription is requested."""
    from faster_whisper import WhisperModel  # type: ignore

    return WhisperModel(model_size, device=device, compute_type=compute_type)


def num_words(n: int) -> list[str]:
    """Convert non-negative integer into spoken English word tokens."""
    val = int(n)
    if val < 0:
        return ["minus", *num_words(-val)]
    if val < 20:
        return [_ONES[val]]
    if val < 100:
        q, r = divmod(val, 10)
        return [_TENS[q]] if r == 0 else [_TENS[q], _ONES[r]]
    if val < 1000:
        q, r = divmod(val, 100)
        out = [_ONES[q], "hundred"]
        if r:
            out.extend(num_words(r))
        return out
    if val < 1_000_000:
        q, r = divmod(val, 1000)
        out = [*num_words(q), "thousand"]
        if r:
            out.extend(num_words(r))
        return out
    return [str(val)]


def norm_en(text: str) -> list[str]:
    """Basic English tokenization stripping punctuation without expanding formatted numbers."""
    out: list[str] = []
    for raw in text.lower().split():
        tok = re.sub(r"[^a-z0-9]", "", raw)
        if tok:
            out.append(tok)
    return out


def normalize_en(text: str) -> list[str]:
    """Normalize English text for ASR comparison, expanding standalone integers to words."""
    tokens: list[str] = []
    for raw in text.lower().split():
        stripped = raw.strip(".,!?;:\"'()[]{}–—")
        if re.fullmatch(r"\d+", stripped):
            tokens.extend(num_words(int(stripped)))
        else:
            tok = re.sub(r"[^a-z0-9]", "", raw)
            if tok:
                tokens.append(tok)
    # Drop spoken "and" between "hundred" and trailing number word ("100 and 5" -> "one hundred five")
    collapsed: list[str] = []
    n = len(tokens)
    for i, tok in enumerate(tokens):
        if tok == "and" and i > 0 and i + 1 < n and tokens[i - 1] == "hundred" and tokens[i + 1] in _NUM_WORDS:
            continue
        collapsed.append(tok)
    return collapsed


def normalize_hi(text: str) -> str:
    """Normalize Hindi text: NFC, Devanagari digits ०-९ -> 0-9, strip spaces & punctuation."""
    s = unicodedata.normalize("NFC", text).translate(_DEVANAGARI_DIGITS)
    s = re.sub(r"[\s।,.!?;:\"'()\-–—]+", "", s)
    return s


def detect_lang(lines: list[str] | str) -> str:
    """Detect primary language ('hi', 'ja', 'ko', 'zh', or 'en') from sample lines."""
    sample = " ".join(lines) if isinstance(lines, (list, tuple)) else str(lines)
    if re.search(r"[\u0900-\u097F]", sample):
        return "hi"
    if re.search(r"[\u3040-\u30FF]", sample):
        return "ja"
    if re.search(r"[\uAC00-\uD7AF\u1100-\u11FF]", sample):
        return "ko"
    if re.search(r"[\u4E00-\u9FFF]", sample):
        return "zh"
    return "en"


def compare(want: str, got: str, lang: str = "en", threshold: float = 0.88) -> tuple[bool, str]:
    """Compare expected vs transcribed text according to language rules."""
    if lang == "hi":
        a, b = normalize_hi(want), normalize_hi(got)
        r = difflib.SequenceMatcher(None, a, b).ratio() if (a or b) else 1.0
        return r >= threshold, ("" if r >= threshold else f"hi similarity {r:.3f} < {threshold}")
    if lang == "en":
        a, b = normalize_en(want), normalize_en(got)
        return a == b, ("" if a == b else f"en mismatch: {a} != {b}")
    a_s, b_s = normalize_hi(want).lower(), normalize_hi(got).lower()
    r = difflib.SequenceMatcher(None, a_s, b_s).ratio() if (a_s or b_s) else 1.0
    return r >= threshold, ("" if r >= threshold else f"{lang} similarity {r:.3f} < {threshold}")


def compare_line(want: str, got: str, threshold: float = 0.88) -> tuple[bool, str]:
    lang = "hi" if has_devanagari(want) else "en"
    return compare(want, got, lang=lang, threshold=threshold)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="asr_check", description="Verify Hindi/English audio narration via lazy faster-whisper")
    ap.add_argument("media", nargs="?", help="Audio or video file to verify")
    ap.add_argument("--srt", default=None, help="Expected subtitle .srt file")
    ap.add_argument("--lang", default="auto", choices=("auto", "hi", "en", "zh", "ja", "ko"))
    ap.add_argument("--model", default="small", help="faster-whisper model size")
    ap.add_argument("--threshold", type=float, default=0.88)
    args = ap.parse_args(argv)
    if not args.media:
        ap.print_help()
        return 0
    model = load_model(model_size=args.model)
    lang_arg = None if args.lang == "auto" else args.lang
    segments, info = model.transcribe(args.media, language=lang_arg)
    transcript = " ".join(seg.text.strip() for seg in segments).strip()
    detected = args.lang if args.lang != "auto" else (getattr(info, "language", None) or detect_lang(transcript))
    print(f"Detected={detected} Transcript={transcript}")
    if args.srt:
        with open(args.srt, encoding="utf-8") as fh:
            raw_lines = [ln.strip() for ln in fh if ln.strip() and "-->" not in ln and not ln.strip().isdigit()]
        expected = " ".join(raw_lines)
        ok, reason = compare(expected, transcript, lang=detected, threshold=args.threshold)
        if not ok:
            print(f"FAIL {reason}")
            return 1
        print("OK transcript matches SRT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
