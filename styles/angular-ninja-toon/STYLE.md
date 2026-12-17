# Angular Ninja Toon — Style Prompt

> Sharp, aggressive 2D action vector animation driven by chiseled polygons, bold jet-black ink outlines, flat hard-edged cel shadows, and dual-cadence timing (characters on twos at 12 fps; camera whips, smoke, and scarf ribbons on ones at 24 fps). Original IP and procedural geometry only.

## 1. Essence, and what it is not

- **Geometry first:** Every form—hoods, hair spikes, tapered limbs, moons, rooftops, and smoke clouds—is built strictly from sharp polygons and trapezoids. Zero soft curves, zero rounded blobs.
- **Hard-edged ink & cel:** Bold `#0B0C10` outlines (5–7 px at 1080p) enclose flat colors and hard angular cel shadow planes. No soft gradients, no Gaussian blur, no drop-shadow haze.
- **Dual cadence:** Character poses and hit stances quantize onto **twos (12 fps)** for punchy comic weight, while diagonal camera whips, crimson scarf waves, smear wedges, and smoke-bomb bursts run smoothly on **ones (24 fps)**.

## 2. Materials & rendering

- Rendered into a single pre-allocated RGBA canvas using `movipy.Canvas` (`skia-python` / Pillow RAQM compositing) with hard polygonal strokes (`width=5..7 * c.scale`).
- Shadow facets are flat offset polygons clipped or layered behind crisp ink borders—never feathered transparency.

## 3. Colour logic

| Role | Hex | Usage |
|---|---|---|
| Night Sky / Slate | `#1A1D26` | Rooftop night ground, skewed title & caption plates |
| Steel Highlight / Architecture | `#2B3040` | Hard cel shadow planes, rooftop slabs, alley walls |
| Jet Black Ink | `#0B0C10` | 5–7 px outlines, hero body silhouette, drop shadow blocks |
| Crimson Red | `#E62038` | Snapping ninja scarf, eye-slit accent, left caption bar, impact flash |
| Acid Green | `#7CFF3A` | Geometric smoke-bomb burst clouds & neon alley slit highlights |
| Crisp White | `#F7F9FC` | Polygonal moon, primary Hindi typography, high-speed smear highlights |

## 4. Type & subtitles

- Bilingual **Hindi (Devanagari on top) + English (below)** rendered via HarfBuzz RAQM (`movipy.fonts`).
- Titles slam inside skewed dark-slate (`#1A1D26`) parallelograms with a `#0B0C10` outline shadow block and `#E62038` crimson left slash bar (`ui.skewed_title_card`).
- Subtitles sit inside matching skewed dark-slate plates with a solid crimson left accent bar (`ui.skewed_subtitle_plate`).

## 5. Motion quality

- Character poses step at `math.floor(t * 12.0) / 12.0` (12 fps).
- Camera shakes, pans, jagged scarf trails, smear arcs, and smoke-bomb clouds animate every frame (24 fps).

## 6. Native moves

- **Smoke-Bomb Wipe (`fx.smoke_bomb_wipe`):** Layered octagonal `#7CFF3A` and `#F7F9FC` flat clouds outlined in `#0B0C10` bursting to transition between locations.
- **Angular Smear Wedges (`fx.smear_wedges`):** Tapered red and white slash wedges streaking along fast dash vectors.
- **2-Frame Impact Flash (`fx.impact_flash`):** Two inverted `#E62038` / `#0B0C10` frames with radial shards on decisive hits.

## 7. Sound palette

- Driving synth-rock bass pulse (`"bass"`), sharp metallic synth/brass stabs, crisp `"whoosh"` streaks, `"pop"` smoke detonation, and heavy `"thump"` + `"ignite"` impacts (`--tts none` default).

## 8. Engine

Built on pure-Python `movipy` (`movipy.Film`, `movipy.fx.angular_ninja_pose`, `movipy.ui.skewed_title_card`, `movipy.ui.skewed_subtitle_plate`). See [`DEMO.md`](DEMO.md) and [`demo/film.py`](demo/film.py).
