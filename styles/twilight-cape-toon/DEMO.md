# Twilight Cape Toon — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *Flight of the Pen / कलम की उड़ान* (15.0 s) · `twilight-cape-toon.mp4` · source in [`demo/`](demo/)

## Story & structure

- **Shot 1 (0.0–4.5s):** Slow multi-plane parallax sweep over a terracotta and ochre South Asian bazaar rooftop adorned with warm glowing hanging lanterns beneath an indigo-to-gold twilight gradient; *"कलम की उड़ान / Flight of the Pen"* unfolds in marigold gold.
- **Shot 2 (4.5–9.5s):** The hooded jet-black caped silhouette glides across the purple moonlit sky with smooth 24 fps cape physics, launching three spinning books and fountain pens along glowing cyan-and-gold arcs that knock a quirky brass truck-art mechanical eye drone off balance.
- **Shot 3 (9.5–15.0s):** Heroic rooftop landing as the billowing cape settles, highlighted by a crisp cyan/gold moonlight rim-light sweep and closing bilingual Hindi/English caption plate.

## Build notes

- Validate timing & `.srt`: `python styles/twilight-cape-toon/demo/film.py --check`
- Draft render (`854×480 @ 15fps`): `movipy preview twilight-cape-toon --mode draft`
- Still check (`1920×1080`, Shot 2): `python styles/twilight-cape-toon/demo/film.py --hd --still 6.8 --out out/twilight_cape.mp4`
