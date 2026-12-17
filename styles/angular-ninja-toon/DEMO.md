# Angular Ninja Toon — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *Speed of Shadow / छाया की रफ़्तार* (15.0 s) · `angular-ninja-toon.mp4` · source in [`demo/`](demo/)

## Story & structure

- **Shot 1 (0.0–4.0s):** Night rooftop silhouette under a sharp polygonal moon (`#F7F9FC`). A jet-black ninja crouches on twos (12 fps) while the crimson scarf snaps in the wind on ones (24 fps); the skewed Hindi/English title plate slams in.
- **Shot 2 (4.0–9.0s):** Fast diagonal dash across the night skyline propelled by crimson and white angular smear wedges (`fx.smear_wedges`), exploding into an acid-green smoke-bomb wipe (`fx.smoke_bomb_wipe`) that clears into a steel-slate neon alley.
- **Shot 3 (9.0–15.0s):** A 2-frame inverted black/crimson impact flash (`fx.impact_flash`) lands with camera recoil shake, settling into a heroic landing crouch with trailing scarf and closing bilingual caption plate.

## Build notes

- Validate timing & `.srt`: `python styles/angular-ninja-toon/demo/film.py --check`
- Draft render (`854×480 @ 15fps`): `movipy preview angular-ninja-toon --mode draft`
- Still check (`1920×1080`): `python styles/angular-ninja-toon/demo/film.py --hd --still 10.5 --out out/angular_ninja.mp4`
