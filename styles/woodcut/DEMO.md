# Woodcut Print — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *The Bell Founder* (58.5 s) · `woodcut.mp4` · source in [`demo/`](demo/)

A 40–60 second film in the Woodcut Print style.

## Story & structure

A village with an empty belfry; a founder casts its first bell, fails, sacrifices something of his own, and succeeds. How the native powers serve this story:

| Native power | Story use |
|---|---|
| **Light is carved** | Stories about fire, dawn, discovery, a lamp being lit: the moment of light can literally *be* a burst of radial cuts. |
| **Carving = time** | The picture growing cut by cut is patient work on screen. It suits craft, labour, perseverance, and first times. |
| **The mirrored block → the true print** | A reveal or a change of heart: the audience reads a backwards word, the sheet is pulled, and it reads true. |
| **Snow = stab cuts** | White dots are wounds in the wood. They can freeze mid-air, or be "inked back in" until the sky is clean. That makes an ending no other medium has. |
| **One colour plate** | Save it for the one thing that matters (molten metal, a heart, a flame). Let it spread at the climax and shrink to a single highlight afterwards. |
| **Wordless-novel sequencing** | Four or five spoken lines at most. Plates carry the story; the gap after a failure can be completely silent. |

**Story shape of this film:** first knife stroke in the dark (the horizon) → the world carved → the first print pulled (mirror → true) → a long close-up of hands → a quick montage of small offerings → a first attempt that **fails in close-up** → a silent plate → a personal sacrifice → a second attempt where the colour plate floods the frame → the longest silence → the payoff sound → the colour withdraws to one highlight → the white marks are inked back in → the last cut is the horizon again.

Adapting the topic: find the one thing that should *glow* (the colour plate: molten copper), the one thing that is *made by hand* (the long close-up: the founder's hands), and the one thing that should *disappear* at the end (the stab-cut texture: snow). That is one reading of this story; other topics find other answers or none.

## Shots

"The knife is the camera": the knife tip, or later the brightest cut, is always the focus.

| Beat | Camera |
|---|---|
| Hook (0–3 s) | Extreme close-up on a black block; tracking with the knife as it cuts one white line (the horizon). |
| World | Pull back 3.5× → 1× as mountains, roofs and the empty tower are carved: a line becomes a world. |
| First print | Locked off for the ink / paper / baren / peel; then tilt down and push in to the empty belfry. |
| Breath | 4 s near-static macro on the founder's hands (slow push 1.0 → 1.13). |
| Montage | Hard cuts on every beat, speeding up (1 / 1 / 1 / .5 / .5 / .25 / .25 s), each landing with a jolt. |
| First colour | Push in on the crucible as the copper turns orange, so the first colour lands in close-up. |
| Failure | Snap zoom (0.2 s) to the bell wall and hold 1.3 s while the crack climbs. |
| Silence | Frame in a frame: the workshop door, villagers outside, the founder's back, the hammer slowly lowering. Nothing moves but snow. |
| Climax | Start on the stream only (z 2.4), radial cuts burst from the mould, then crane up and out to show both faces lit. |
| Signature | 8× → 1× continuous pull-back from the bell wall to the whole valley as the bell rings: the sound travels as far as the camera does. |

Why this route, for this story: the knife-drawn horizon was both the first and the last cut, so the film closed a circle; the ringing bell and the pull-back had to travel the same distance. Each of these is one choice from STYLE.md §6, not the style's default opening or ending.

Demo action timings: hammer lean-back 4 frames → strike 2 frames → settle + 3-frame camera shake; bellows push with the whole body; the throw is clutch → release → hand holding in the air. Impression jolt: [5,−3] then [−2,1] px.

## Score structure

- **Grid first**: 60 BPM, switching to 90 BPM through a 3:2 metric modulation (60's triplet eighth = 90's eighth) for the forge. `demo/film.py` is the single source of truth. `tools/cuecheck.py` checks score cues against picture events and both silences (demo: 25 cues, max offset 0 ms).
- **Score**: low strings only (contrabass, cellos, spiccato, pizz; violas only after the bell) + wood and skin (log drum, woodblock, frame drum) + gran cassa / timpani + one tam-tam + a **synthesised anvil** (modal numpy: 3–5 inharmonic partials + hammer transient). **No bell timbre anywhere before the bell rings**: the village "has no voice", so the first bell is the climax. D minor, turning to D major in the bell's decay.
- **Foley of this film**, all synthesised: knife into wood, chips, brayer tack, paper air, baren rasp, the wet peel; brass by size (pot = low, wide; keys and ring = high, pure); clay scrape and smash; bellows leather + air; molten bubbles, pour roar, hiss into the mould; the bell as a modal model (hum 0.5, prime 1, tierce 1.2, quint 1.5, nominal 2, 2.5, 3, 4 with their own decays and beating) + two valley echoes.
- **Two real silences**: 29.7–32.3 s (−40 dB distant wind only; the first sound after it is the compass lid's *click*) and 44.3–47.3 s (**digital silence**, measured −91 dB; the first sound after it is the bell, the loudest moment of the film).
- **J/L cuts**: fire crackle enters before the hands shot; outdoor wind carries into the workshop muffled; wind leads the peel into the belfry; the bell's tail runs under the end card.
- **Mix**: music ducks ~8 dB under voice (6 dB after the bell) and 4 dB under key foley. **Foley ducks too** (−5 dB, −9 dB under a line that shares its beats with metal hits). Narrator: Kokoro `am_onyx` at 0.88, 4 lines.

## Palette & props

- **Palette**: ink `#111111` · paper `#EFE8D8` · the wood block itself `#D8C29C` (only in shots that show the block) · one colour plate "copper" `#C8502A`.
- **Print frame**: 1920×1080, printed image area `36, 36, 1848×912`. The bottom paper margin (132 px) holds captions. Fixed 3 px colour-plate misregistration.
- **Props and cast**: the founder and his apprentice (parts rig, poses, expressions), the valley (mountains, village, empty tower, snow), the workshop, crucible, pour, sparks and mould, the bell, bellows, the villagers' brass gifts, the compass, sound rings. The demo's hands, the compass and the filter still were made with height-field sculpts + `woodcutFilter`.
- Captions: IM Fell English 42 px, ink `#111`.

## End card

Title carved *mirrored* into the block (IM Fell English SC), readable only once the first print is pulled. End card: a fresh print: title carved out of a black panel, a small bell keeping the film's last copper highlight, then *A Woodcut Print*, Movipy,and credits in letterpress. The final knife cut under the title echoes the first sound of the film. Thesign-off belongs to this library's demo only; a user's film carries no Movipy credit and no copy of this card.

## Build notes

- Declarative pure-Python script: `styles/woodcut/demo/film.py` (`from movipy import Film, cam, ui, fx`).
- Validate reading time and `.srt` cues: `python styles/woodcut/demo/film.py --check`
- Preview draft (`854×480 @ 15fps`): `movipy preview woodcut --mode draft`
- Render HD (`1920×1080 @ 24fps`): `python styles/woodcut/demo/film.py --hd --out out/woodcut.mp4`
