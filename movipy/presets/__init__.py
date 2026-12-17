"""Parameterized style presets across 4 visual families covering all 101 Movipy styles."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Family classification by category_en
_CATEGORY_FAMILY = {
    "Graphic & Type": "vector_print",
    "Print & Printmaking": "vector_print",
    "Edit & Documentary": "vector_print",
    "Cartoons": "vector_print",
    "Screens & Interfaces": "vector_print",
    "Games": "vector_print",
    "Sketch & Board": "sketch_ink",
    "Painting & Illustration": "sketch_ink",
    "Traditional Crafts": "sketch_ink",
    "Light & Lines": "sketch_ink",
    "Line Diagrams": "sketch_ink",
    "3D & Miniature": "three_d",
    "Data & Maps": "three_d",
    "Instruments & Evidence": "instruments",
    "Film & Tape": "instruments",
}

# Authentic per-slug visual configuration: (bg, fg, accent, alt, post_mode, motif, sound_role, grain)
_SLUG_OVERRIDES: dict[str, tuple[str, str, str, str, str, str, str, float]] = {
    "art-deco": ("#0d0b09", "#fff4d2", "#c9a24b", "#8a232b", "none", "deco_arch", "brass", 2.0),
    "swiss-motion": ("#f2efe8", "#111111", "#e1251b", "#1c4e80", "none", "swiss_grid", "piano", 0.0),
    "bauhaus-shapes": ("#f4efe4", "#151515", "#d92b2b", "#2255a4", "none", "bauhaus", "brass", 0.0),
    "spy-titles": ("#0b0d12", "#f5f5f5", "#e03e2d", "#f0b429", "none", "spy_band", "brass", 1.5),
    "pictogram-motion": ("#15181e", "#f7f8fa", "#4cc9f0", "#f72585", "none", "pictograms", "marimba", 0.0),
    "flat-space-explainer": ("#0f1c2e", "#f2f6fa", "#ff9f1c", "#2ec4b6", "none", "scale_rings", "pad", 0.0),
    "text-flash-cuts": ("#0d0d0f", "#ffffff", "#ff2e63", "#08d9d6", "none", "flash_type", "bass", 0.0),
    "silhouette-rhythm": ("#f5a623", "#111014", "#ffffff", "#d0021b", "none", "silhouette", "brass", 1.0),
    "risograph": ("#f6f1e7", "#1e2f6e", "#f04e42", "#22a699", "halftone", "riso_print", "acoustic_guitar", 1.5),
    "halftone-dossier": ("#ede6d6", "#1d1b18", "#c23b22", "#3a5a78", "halftone", "dossier", "upright_bass", 2.0),
    "woodcut": ("#efe6d2", "#171412", "#8b2f23", "#4c463d", "paper", "woodcut", "guqin", 2.0),
    "engraving": ("#f4efdf", "#1c2124", "#7a4b2a", "#4a5d68", "paper", "engraving", "harp", 1.2),
    "silkscreen-poster": ("#f2e9d8", "#1d3557", "#e63946", "#f4a261", "paper", "poster_strata", "acoustic_guitar", 1.2),
    "printed-long-take": ("#111113", "#f4efe2", "#d9822b", "#6e8898", "paper", "scratchboard", "pipa", 1.8),
    "pop-art": ("#ffe600", "#111111", "#ef233c", "#0096c7", "halftone", "pop_dots", "electric", 0.0),
    "vintage-collage": ("#e9decb", "#221e1a", "#b5422d", "#3d6b66", "paper", "collage", "piano", 2.2),
    "caption-news": ("#10141c", "#f8f9fa", "#f4b400", "#3a86ff", "none", "news_cards", "piano", 0.0),
    "newsreel": ("#1a1816", "#ebe4d2", "#c8b896", "#8c7d63", "none", "film_gate", "brass", 3.5),
    "countdown": ("#0a0f18", "#f1f5f9", "#ff4d4f", "#38bdf8", "none", "split_grid", "sub", 0.0),
    "city-symphony": ("#0c1220", "#f8fafc", "#f59e0b", "#38bdf8", "none", "light_trails", "strings", 0.8),
    "visual-investigation": ("#121417", "#f1f3f5", "#ef4444", "#60a5fa", "none", "timeline_pins", "piano", 0.5),
    "kino-montage": ("#e8dfd1", "#121212", "#c81d25", "#2b2d42", "paper", "constructivist", "brass", 1.5),
    "telestrator": ("#132a1d", "#f4f7f5", "#fde047", "#38bdf8", "none", "telestrator", "brass", 0.0),
    "news-package": ("#0b162a", "#ffffff", "#dc2626", "#38bdf8", "none", "broadcast", "brass", 0.0),
    "blueprint": ("#0d2b45", "#eef7ff", "#7dd3fc", "#fbbf24", "none", "blueprint", "woodwind", 0.5),
    "iso-infographic": ("#f3f5f8", "#1f2937", "#ef4444", "#3b82f6", "none", "iso_chart", "marimba", 0.0),
    "teardown": ("#161a21", "#f3f4f6", "#38bdf8", "#f97316", "none", "exploded", "bell", 0.0),
    "hardcore-info": ("#f8f7f3", "#18181b", "#dc2626", "#0284c7", "none", "cutaway", "clarinet", 0.0),
    "precise-mechanism": ("#f4f1ea", "#1c1917", "#d97706", "#2563eb", "none", "gears", "music_box", 0.0),
    "instruction-manual": ("#ffffff", "#18181b", "#ef4444", "#71717a", "none", "manual", "piano", 0.0),
    "pen-plotter": ("#f9f6ee", "#18212b", "#d9483b", "#28587b", "paper", "plotter", "nylon_guitar", 0.8),
    "assembly-line-diagram": ("#f2f4f7", "#1e293b", "#f59e0b", "#10b981", "none", "conveyor", "marimba", 0.0),
    "one-line": ("#faf7f0", "#1c1917", "#d97706", "#78716c", "paper", "continuous_line", "harp", 0.8),
    "whiteboard": ("#f8fafc", "#1e293b", "#e11d48", "#2563eb", "none", "whiteboard", "acoustic_guitar", 0.0),
    "chalkboard": ("#1d3126", "#f3f2ea", "#fde047", "#7dd3fc", "paper", "chalkboard", "nylon_guitar", 1.2),
    "sketchnote": ("#fdfbf5", "#242424", "#e76f51", "#2a9d8f", "paper", "sketchnote", "kalimba", 0.8),
    "stick-explainer": ("#f7f8fa", "#18181b", "#2563eb", "#f97316", "none", "stick_rig", "banjo", 0.0),
    "ipad-sketch": ("#1e2128", "#f1f5f9", "#38bdf8", "#f472b6", "none", "tablet_sketch", "piano", 0.0),
    "marker-paper": ("#fbf9f3", "#18181b", "#ef4444", "#0ea5e9", "paper", "marker", "acoustic_guitar", 0.6),
    "crayon-book": ("#fdf6e3", "#2d2a26", "#e76f51", "#2a9d8f", "paper", "crayon", "music_box", 1.5),
    "watercolor": ("#f7f3ea", "#22303c", "#3b82f6", "#e76f51", "paper", "watercolor", "bansuri", 1.0),
    "impasto": ("#1c1816", "#f5eedc", "#e07a5f", "#f2cc8f", "paper", "impasto", "strings", 1.8),
    "urban-sketch": ("#f5efe4", "#211d1a", "#c8553d", "#457b9d", "paper", "pen_wash", "nylon_guitar", 1.0),
    "colored-pencil": ("#fbf8f1", "#262320", "#2d8a68", "#d95f43", "paper", "botanical", "harp", 1.2),
    "ink-wash": ("#f2ede0", "#171717", "#b52b27", "#4f5d66", "paper", "ink_mountain", "guqin", 1.2),
    "shadow-puppet": ("#f4d8a8", "#180d07", "#b91c1c", "#d97706", "paper", "shadow_stage", "pipa", 1.8),
    "ukiyoe": ("#f2e5cb", "#18273e", "#c94333", "#3a6ea5", "paper", "ukiyoe_wave", "koto", 1.4),
    "papercut-red": ("#fcf5ea", "#9b111e", "#d62828", "#f77f00", "paper", "papercut", "santoor", 1.0),
    "paper-lantern": ("#160f16", "#fff4dc", "#f59e0b", "#ef4444", "paper", "lightbox", "sitar", 1.2),
    "stained-glass": ("#11131a", "#fef3c7", "#38bdf8", "#f43f5e", "none", "stained_glass", "pad", 0.5),
    "gilded-illumination": ("#171e30", "#fdf3d7", "#e5b84b", "#b91c1c", "paper", "illumination", "harp", 1.0),
    "circuit-board": ("#0b221a", "#d9f99d", "#fbbf24", "#34d399", "none", "pcb", "pulse", 0.0),
    "firefly-pointillism": ("#060b14", "#f8f6e8", "#f5e076", "#5adbb5", "none", "fireflies", "santoor", 0.8),
    "flow-field": ("#091420", "#eef7ff", "#7ee0c6", "#f4a261", "none", "flow_field", "bansuri", 0.5),
    "oscilloscope-math": ("#05120a", "#c8ffd4", "#4af79b", "#22d3ee", "crt", "lissajous", "chip", 0.5),
    "neon-tubes": ("#090712", "#ffffff", "#ff2a85", "#00f0ff", "none", "neon", "pad", 0.5),
    "ascii-crt": ("#071009", "#8effa6", "#33ff77", "#ffb000", "crt", "crt_term", "chip", 0.5),
    "silent-film": ("#12100e", "#efe6d0", "#c2b280", "#8b7d6b", "none", "silent_card", "piano", 4.0),
    "backrooms": ("#1c1a10", "#efe8b4", "#d6c86e", "#736b3e", "crt", "tape_hum", "drone", 3.5),
    "scratch-film": ("#09090a", "#f5f5f5", "#ff3b30", "#fde047", "none", "scratch_film", "tabla", 2.5),
    "double-exposure": ("#11151d", "#f4efe6", "#f4a261", "#60a5fa", "none", "double_exp", "strings", 1.5),
    "dark-keynote": ("#090b10", "#f8fafc", "#38bdf8", "#a855f7", "none", "keynote", "pad", 0.0),
    "living-screencast": ("#151822", "#f3f4f6", "#34d399", "#fbbf24", "none", "screencast", "chip", 0.0),
    "hologram-hud": ("#05101b", "#dcfce7", "#22d3ee", "#38bdf8", "crt", "hud", "pad", 0.0),
    "desktop-flythrough": ("#0f172a", "#f8fafc", "#60a5fa", "#f472b6", "none", "cards_3d", "piano", 0.0),
    "spreadsheet": ("#f8fafc", "#0f172a", "#16a34a", "#2563eb", "none", "spreadsheet", "marimba", 0.0),
    "one-bit-dither": ("#121614", "#e8ece0", "#e8ece0", "#8e9688", "dither", "dither", "chip", 0.0),
    "rubber-hose": ("#f3ead3", "#181411", "#d94e34", "#2a6f97", "paper", "rubber_hose", "brass", 2.2),
    "cel-anime-80s": ("#182038", "#fff8eb", "#ff5e5b", "#38bdf8", "none", "cel_anime", "brass", 1.5),
    "scifi-toon": ("#10192b", "#f1f5f9", "#4ade80", "#f43f5e", "none", "scifi_toon", "chip", 0.0),
    "midcentury-toon": ("#f6efe2", "#1e1e1e", "#e76f51", "#2a9d8f", "paper", "midcentury", "upright_bass", 0.8),
    "comic-history": ("#f7f1e1", "#1d1a16", "#d62828", "#003049", "halftone", "comic_panels", "trumpet", 1.0),
    "manga-panels": ("#f8f8f8", "#111111", "#111111", "#666666", "halftone", "manga", "tabla", 0.5),
    "angular-ninja-toon": ("#1A1D26", "#F7F9FC", "#E62038", "#7CFF3A", "none", "angular_ninja", "bass", 0.0),
    "twilight-cape-toon": ("#191538", "#FFF8EB", "#FFB703", "#48E5FF", "paper", "twilight_cape", "sitar", 0.85),
    "pixel-rpg": ("#14182e", "#f4f4f8", "#ffd166", "#06d6a0", "none", "pixel_rpg", "chip", 0.0),
    "hd-2d": ("#111521", "#fef3c7", "#f59e0b", "#38bdf8", "none", "hd2d", "harp", 0.8),
    "microgame": ("#facc15", "#111827", "#ef4444", "#2563eb", "none", "microgame", "chip", 0.0),
    "game-show": ("#1e0b36", "#ffffff", "#fbbf24", "#ec4899", "none", "rhythm_bars", "brass", 0.0),
    "brick-toy": ("#dceefb", "#1f2937", "#ef4444", "#facc15", "none", "bricks_3d", "marimba", 0.0),
    "paper-popup": ("#f4efe6", "#231f20", "#d95f43", "#3d7a80", "paper", "popup_3d", "kalimba", 0.8),
    "tilt-shift": ("#1a2b3c", "#fffbeb", "#f97316", "#22c55e", "none", "miniature", "marimba", 0.5),
    "lowpoly-island": ("#0c2238", "#f8fafc", "#38bdf8", "#34d399", "none", "lowpoly", "kalimba", 0.0),
    "glass-product": ("#0b0e14", "#f8fafc", "#93c5fd", "#e2e8f0", "none", "glass_3d", "bell", 0.0),
    "memphis-diorama": ("#fdf0d5", "#1d1d1f", "#ff477e", "#00bbf9", "none", "memphis", "marimba", 0.0),
    "isometric-picture-book": ("#f6f0e4", "#26221e", "#e07a5f", "#81b29a", "paper", "iso_story", "acoustic_guitar", 0.8),
    "crayon-world": ("#f9f3e3", "#2b2520", "#e76f51", "#2a9d8f", "paper", "crayon_3d", "music_box", 1.2),
    "satellite-briefing": ("#08131d", "#e2f1ff", "#38bdf8", "#f59e0b", "none", "sat_brief", "pad", 0.0),
    "briefing-board": ("#12161d", "#f3f4f6", "#f59e0b", "#38bdf8", "none", "tactical", "piano", 0.0),
    "lidar-survey": ("#050a10", "#e2f8ff", "#2dd4bf", "#a855f7", "none", "lidar", "sub", 0.0),
    "microscope": ("#09181b", "#ecfeff", "#22d3ee", "#a3e635", "none", "microscope", "bell", 0.4),
    "archive-lighttable": ("#171512", "#f6f1e4", "#d99b43", "#7fa8b8", "paper", "lighttable", "piano", 1.5),
    "security-xray": ("#060b12", "#e0f2fe", "#38bdf8", "#fb923c", "xray", "xray_scan", "sub", 0.0),
    "dark-documentary": ("#07140d", "#d9ffe8", "#3ff28e", "#fbbf24", "none", "radar", "sub", 0.5),
    "thermal-camera": ("#0c0618", "#fef08a", "#fb7185", "#f97316", "thermal", "thermal", "drone", 0.5),
    "dataviz": ("#f8fafc", "#0f172a", "#2563eb", "#f97316", "none", "dataviz", "marimba", 0.0),
    "white-model": ("#e5e7eb", "#18181b", "#ef4444", "#3b82f6", "none", "white_model", "strings", 0.5),
    "data-physical": ("#f3ede2", "#1e1b18", "#c2410c", "#0f766e", "paper", "data_phys", "kalimba", 0.8),
    "transit-map": ("#f6f7f9", "#111827", "#dc2626", "#2563eb", "none", "transit", "bell", 0.0),
    "map-explainer": ("#0f2030", "#f8fafc", "#f59e0b", "#38bdf8", "none", "map_3d", "sitar", 0.0),
    "pip-simulation": ("#faf8f5", "#1f2937", "#3b82f6", "#ef4444", "none", "blobs", "marimba", 0.0),
}


@dataclass(frozen=True)
class StylePreset:
    slug: str
    num: str
    en: str
    hi: str
    category_en: str
    category_hi: str
    family: str
    dur: float
    fps: int
    bg: str
    fg: str
    accent: str
    alt: str
    post_mode: str
    motif: str
    sound_role: str
    grain: float
    uses: tuple[str, ...]
    needs_image: bool = False


_CACHE: dict[str, StylePreset] | None = None


def _hi_for_style(slug: str, raw: dict) -> tuple[str, str]:
    hi = str(raw.get("hi") or raw.get("en") or slug)
    cat_hi = str(raw.get("category_hi") or raw.get("category_en") or "General")
    return hi, cat_hi


def load_all_presets() -> dict[str, StylePreset]:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    out: dict[str, StylePreset] = {}
    styles_dir = os.path.join(_REPO_ROOT, "styles")
    if os.path.isdir(styles_dir):
        for slug in sorted(os.listdir(styles_dir)):
            if slug == "_template":
                continue
            sj = os.path.join(styles_dir, slug, "style.json")
            if not os.path.isfile(sj):
                continue
            raw = json.load(open(sj, encoding="utf-8"))
            cat_en = raw.get("category_en", "Graphic & Type")
            family = _CATEGORY_FAMILY.get(cat_en, "vector_print")
            ov = _SLUG_OVERRIDES.get(slug, ("#111318", "#f4f4f6", "#f59e0b", "#38bdf8", "none", "generic", "piano", 0.5))
            hi, cat_hi = _hi_for_style(slug, raw)
            needs = raw.get("needs") or []
            out[slug] = StylePreset(
                slug=slug,
                num=str(raw.get("num", "")),
                en=str(raw.get("en", slug)),
                hi=hi,
                category_en=cat_en,
                category_hi=cat_hi,
                family=family,
                dur=float(raw.get("dur", 36.0)),
                fps=int(raw.get("fps", 24)),
                bg=ov[0],
                fg=ov[1],
                accent=ov[2],
                alt=ov[3],
                post_mode=ov[4],
                motif=ov[5],
                sound_role=ov[6],
                grain=ov[7],
                uses=tuple(raw.get("uses") or ()),
                needs_image=("image-generation" in needs),
            )
    _CACHE = out
    return out


def get_preset(slug: str) -> StylePreset:
    presets = load_all_presets()
    if slug not in presets:
        raise KeyError(f"Unknown style {slug!r}. Run `movipy list` (or `python -m movipy styles`) to list all styles.")
    return presets[slug]
