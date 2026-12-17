# Memphis Diorama — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *Four Seasons in Pomelo Town* (उदाहरण, 45 s) · `memphis-diorama.mp4` · source in [`demo/`](demo/)

## Story & structure

One fictional river bend (a river, a bridge, a lane of ten houses, a plaza with one big tree, a lotus pond, fields) goes through spring, summer, autumn and winter in one take, ten seconds each, then holds on the lit winter village for the end card. There is no protagonist: the place is the subject, and the seasons are told only by colour and by small motions.

Every change of season is the same gesture, so the film reads as one piece: **the big tree on the plaza squats down for half a second, springs back, and a wave spreads from it**. Inside the ring the ground, crowns, roofs and water take the next season's colours; as the ring passes, objects act (rows of rape flowers sink, umbrellas open or fold, haystacks pop up, snow starts).

| Season | Time | What changes | Small motions |
|---|---|---|---|
| Spring | 0–10 s | rape fields yellow, paddies flooded sky blue, pink and white blossom with flower dots | petals drift east, kites, swallows, ducks, a boat |
| Summer | 10–20 s | rice green, crowns deep green, three parasols open | a grey-lilac cloud crosses with rain and ripples, then eight lotus flowers open one by one |
| Autumn | 20–30 s | rice gold, grass yellow-green, crowns red, orange and yellow | haystacks pop up field by field, leaves fall, a V of geese flies south-west, swallows leave, lotus wilts |
| Winter | 30–39 s | snow ground, white roofs and haystack caps, pastel crowns with white dots, lilac field ridges | snow, chimney smoke, a snowman appears; from 34 s dusk turns the picture pink-violet and every window and door lamp lights up at its own moment |

![Spring](demo/stills/frame_spring.jpg) ![Summer](demo/stills/frame_summer.jpg)
![The tree squatting before autumn](demo/stills/frame_squat.jpg) ![Winter dusk](demo/stills/frame_winter.jpg)

## Shots

One take. The camera orbits the plaza at fov 30°, high and slowly closing in; after 18 s it eases down to 0.3× speed so the pond and the village stay in frame through autumn, winter and the end card.

| # | Time | Shot | Camera | Native move / note |
|---|---|---|---|---|
| 1 | 0–1.2 s | the frame grows open on spring | orbit starts, 92 m out, 70 m up | Grow the frame |
| 2 | 1.2–9.3 s | spring: petals, kites, swallows, ducks | slow orbit | Living loop |
| 3 | 8.8–11.9 s | the tree squats (8.8–9.3), springs back, the summer wave spreads | — | Squash and spring → Wave |
| 4 | 11.2–19.2 s | the rain cloud crosses west to east; rain 12.2–17.8 s; lotus 16.6–17.8 s | — | |
| 5 | 18.8–21.9 s | the squat again; the autumn wave | the camera eases to 0.3× speed | Squash and spring → Wave |
| 6 | 21.2–30.6 s | geese cross; haystacks pop 22–27.5 s; leaves fall | slow orbit | |
| 7 | 28.8–31.9 s | the squat again; the winter wave, snow starts behind it | — | Squash and spring → Wave |
| 8 | 32.6 s | a snowman bounces in on the plaza | — | |
| 9 | 33.8–38.3 s | dusk; windows and door lamps light one by one, warm pools on the lane | — | |
| 10 | 39.3–44 s | end card: lines 2 and 3 of the bottom type change to the sign-off and the style name, over the lit dusk village | slow orbit | |
| 11 | 44–45 s | the frame draws back in | — | Grow the frame (closing) |

Lines 2 and 3 of the bottom type change at 10.45, 20.45 and 30.45 s, halfway through each wave, and at 39.3 s for the end card.

## Score structure

One continuous piece, F major, 96 BPM, a bar = 2.5 s, downbeat of bar 0 at 1.8 s so the three squats land on the downbeats of bars 3, 7 and 11 (9.3, 19.3, 29.3 s). The chords loop Bbmaj7 – C – Am7 – Dm7 (IV–V–iii–vi) once per season and resolve to Fmaj7 at 36.8 s, which rings on under the end card.

- Piano broken chords (left hand root and fifth, right hand eighth notes) run from 0.5 s to the end; the melody is always piano. Phrase A in spring and autumn, a higher phrase B in summer, A again in winter ending on a rising A–C–F.
- Only the thickness of the accompaniment follows the season: spring adds celesta an octave above the melody and a light shaker; summer adds a soft bass line, kick and brushes (kick lowered under the rain); autumn keeps them lighter and doubles the melody on marimba; winter drops the drums, doubles the melody on a music box and holds long bass notes.
- Every squat sounds the same: a soft low thump at the squat (T − 0.42 s), a springy rising "boing" at T, a ten-note harp run up from D, a quiet whoosh.
- Foley, all under the music: swallows and ducks; cicadas, a distant thunder at 11.9 s, rain and drips, celesta for the lotus; leaves, haystack pops, six goose calls panned east to west; wind, a pop for the snowman, twelve celesta *tings* on F-pentatonic notes as the windows light; at the end card (39.3 s, the next downbeat) a low piano F and a music box rising F–A–C–F.
- Synthesised in `demo/music.py` (additive piano with two detuned strings and a hammer click, detuned-saw pad, noise reverb); mastered by `movipy.film` to −14 LUFS.

## Palette & props

- Paper `#FFFCF6`; ink `#25214A`; shadow tint (0.70, 0.58, 0.90); window light `#FFD36E`.
- Seasonal materials, as [spring, summer, autumn, winter]: grass `#9DE8A6 #6FD889 #D6E68E #FBFCFF`; paddy `#A6E3FB #A4E35F #F2C14E #FBFCFF` (striped); rape field `#FFD234` in spring; water `#8ED8F7 #72C9F3 #7BBFE8 #9FD0F4` with a deeper channel; field ridges turn lilac `#DCD0F2` in winter.
- Crowns (five sets): pink `#FFB8D9 → #3CBE7E → #FF6F61 → #E6DCFF`, white `#FFF1F7 → #2FCB7A → #FFD21F → #D6EAFF`, ginkgo, teal and the big tree; each has a lighter lobe set on the sun side, which turns white in winter (snow on the sunny side).
- Houses: wall colours yellow, pink, mint, lilac, peach, white, sky; roofs coral, cobalt, teal, yellow, plum, all white in winter; striped shutters, flower boxes, awnings, door lamps; two-storey houses get a balcony.
- Five crown shapes (cloud, round, egg, three-tier cone, column), reeds with cattails along the banks, a three-arch bridge with red railings, a boat with a striped sail and a rower, three ducks, distant walkers in the lane, two kite flyers.

## End card

No separate card: the film's own three lines under the frame carry it. At 39.3 s, over the lit dusk village, line 1 keeps the title and lines 2 and 3 change (the usual fade) to `Eian ×`, drawn in the title's ink at weight 600 so it is not missed (`strong2` in `drawText`), and उदाहरण · MEMPHIS DIORAMA in the data line; they hold until the frame draws back in at 44 s and fade out with it. Eian made this style and its demo. Thesign-off belongs to this library's demo only; a user's film carries no Movipy credit and no copy of this card.

## Build notes

- Declarative pure-Python script: `styles/memphis-diorama/demo/film.py` (`from movipy import Film, cam, ui, fx`).
- Validate reading time and `.srt` cues: `python styles/memphis-diorama/demo/film.py --check`
- Preview draft (`854×480 @ 15fps`): `movipy preview memphis-diorama --mode draft`
- Render HD (`1920×1080 @ 24fps`): `python styles/memphis-diorama/demo/film.py --hd --out out/memphis-diorama.mp4`
