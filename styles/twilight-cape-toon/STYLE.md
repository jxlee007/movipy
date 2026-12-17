# Twilight Cape Toon — Style Prompt

> 2.5D layered painterly cartoon animation blending warm South Asian twilight bazaar skylines in multi-plane parallax with a fluid jet-black hooded cape silhouette, crisp moonlight rim-lighting, smooth 24 fps cloth physics, and luminous spinning projectile arcs. Original IP and procedural rendering only.

## 1. Essence, and what it is not

- **Painterly depth, crisp foreground:** Multi-plane bazaar domes, cusped arches, and hanging lanterns sit over soft indigo-to-gold twilight gradients with subtle paper grain (`grain = 0.85`), while the hero silhouette stays razor-crisp in jet-black (`#0D0E14`) edged with cool moonlight (`#8CE8FF`) and warm horizon gold (`#FFD166`).
- **Fluid 24 fps cloth & parallax:** Unlike stepped 12 fps comic cuts, capes, lantern sway, camera sweeps, and projectile curves animate smoothly on every frame (24 fps).
- **Cultural warmth meets kinetic fantasy:** Terracotta and ochre rooftops, brass truck-art accents (`#E63976` / `#FFB703`), and glowing literary projectiles (books and fountain pens) create an original stylized fantasy tone.

## 2. Materials & rendering

- Rendered on `movipy.Canvas` (`skia-python` / Pillow RAQM compositing) with multi-stop vertical sky gradients, translucent lantern glow pools, multi-plane parallax planes, and `fx.post_pass(..., mode="paper", grain=0.85)` applied prior to typography overlays.

## 3. Colour logic

| Role | Hex | Usage |
|---|---|---|
| Sky Top | `#191538` | Upper twilight sky & caption plate fill |
| Sky Mid | `#3E246B` | Royal purple mid-sky & twilight cloud ribbons |
| Horizon Gold | `#F4A261` | Warm sunset horizon wash & lantern outer bloom |
| Terracotta / Ochre | `#B5533C` / `#D98A4E` | Layered bazaar rooftops, domes, arches, brass drone body |
| Deep Shadow | `#1F1830` | Mid-ground skyline & foreground rooftop base |
| Hero Cloak | `#0D0E14` | Hooded traveler silhouette & billowing cape |
| Moonlight Rim | `#8CE8FF` / `#FFD166` | Crisp silhouette rim highlights & landing light sweep |
| FX & Truck-Art | `#48E5FF` / `#FFB703` / `#E63976` | Glowing projectile trails, marigold accents, truck-art petals |

## 4. Type & subtitles

- Bilingual **Hindi (Devanagari on top) + English (below)** shaped cleanly via HarfBuzz RAQM (`movipy.fonts`).
- Titles appear inside a warm twilight-indigo decorative plate (`ui.twilight_title_card`) edged in marigold gold (`#FFB703`) with corner diamond finials.
- Subtitles sit inside dark indigo caption plates (`#191538`) anchored by a solid marigold left accent bar (`ui.twilight_subtitle_plate`).

## 5. Motion & native moves

- **Multi-plane Parallax (`fx.twilight_bazaar_sky`):** Moon/clouds, bazaar domes, and lantern-draped foreground parapets scroll at staggered depth ratios.
- **24 fps Sine Cape & Rim Sweep (`fx.twilight_cape_hero`):** Flowing multi-node cape ribbon animated with continuous traveling sine waves and crisp cyan/gold rim strokes.
- **Projectile Arcs (`fx.pen_book_projectiles`) & Truck-Art Drone (`fx.truck_art_drone`):** Spinning fountain pens and open books trailing cyan-gold arcs that knock a brass truck-art eye drone off balance.

## 6. Sound palette

- Procedural `tabla` (`ge`/`na`) groove + `sitar` plucked motif + twilight `pad` chords, accented by `whoosh`, `pop`, and `thump` + `ding` foley (`--tts none` default).

## 7. Engine

Built on pure-Python `movipy` (`movipy.Film`, `movipy.fx.twilight_bazaar_sky`, `movipy.fx.twilight_cape_hero`, `movipy.fx.pen_book_projectiles`, `movipy.fx.truck_art_drone`, `movipy.ui.twilight_title_card`). See [`DEMO.md`](DEMO.md) and [`demo/film.py`](demo/film.py).
