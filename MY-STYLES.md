# Make a style your own

A user can customize any library style or create a new style from scratch while keeping all pure-Python `movipy/` invariants and Hindi (`hi`) + English (`en`) bilingual standards.

## Where it lives

Confirmed custom styles live in `~/movipy-styles/<slug>/` (outside `styles/`), indexed in `~/movipy-styles/README.md`:

| File | What it holds |
|---|---|
| `style.json` | `slug`, `en`, `hi`, `based_on`, `family` (`vector_print`, `sketch_ink`, `three_d`, `instruments`), `palette`, `size`, `line`, `line_hi` |
| `STYLE.md` | The style's invariants (look, materials, color logic, typography, motion, camera grammar, sound palette, pitfalls) |
| `CHANGES.md` | Decisions made vs. the base style |
| `DEMO.md` | Example story, shot list, score, and code notes |
| `demo/film.py` | Compact pure-Python `movipy` film script |
| `styleframe.jpg` | Approved 1920x1080 style frame |

## Workflow

1. **Choose a base or family:** Start from an existing library style (`movipy list`) or one of the four `movipy.presets.families` engines.
2. **Prove the look:** Render a single frame via `python demo/film.py --hd --still 2.0` and verify Devanagari + English legibility and palette contrast.
3. **Render a 15–20s demo:** Validate reading times (`--check`), render `--draft` (`854x480 @ 15fps`), then `--hd` (`1920x1080 @ 24fps`).
4. **Keep it:** Save under `~/movipy-styles/<slug>/` and document it in `~/movipy-styles/README.md`.
