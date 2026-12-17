"""Optional low-RAM voice synthesis (--tts none|edge|kokoro) and Hindi/English ASR checks."""
from .engine import synthesize_cues

__all__ = ["synthesize_cues"]
