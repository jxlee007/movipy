# Rhythm Game Show — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *AIउदाहरण · Rhythm of AI 1997 → 2026* (148.8 s, 1920×1080, 30 fps) · `game-show.mp4` · source in [`demo/`](demo/) · engine: plain SVG DOM with a pure `render(t)`, screenshotted by Playwright + Chrome Headless Shell; original score synthesized in numpy from the picture's own `events.json`.

**Language note.** All on-screen text in the demo is **Hindi** (level names, year banners, labels, the report card, the credit card). The only audio words are short **English shouts** ("Game over.", "Hey!", "Question!"). There is **no narration**. To make an English version, see "Switching the text to English" below.

## Story & structure

The history of AI from 1997 to 2026 staged as a **game show made of rhythm levels**. The film opens on a title set where the whole cast drops in on the beat and counts "One! Two! Three! Four!". Then comes a run of **levels**. Each level is **one bar of title card** (GAME N + name + years, flying in on a brass jingle) followed by **eight bars of play**: a pattern is set up in the first half, answered or escalated in the second, and the last beat (bar 7, beat 3) is a **slam + "Perfect!"** judgement. A **remix** level near the end piles every recent event onto one set, with a month timeline across the top and shrunken thumbnails of each finished bit parked along the bottom. The ending hatches a new character from an egg, types out a **report card** ("AI उदाहरण · उदाहरण") with an Encore! star, and closes on a **credit card**.

This is an unofficial fan piece about the history of AI. The companies and products named on screen (among them OpenAI, Google, Anthropic, Meta, DeepSeek, xAI, Mistral, IBM, Alibaba's Qwen, Moonshot's Kimi and Midjourney) did not make or endorse it. Every factual claim on screen and in the shouts is listed with its source in `demo/FACTS.md` (checked 2026-11-07); a film about real products needs the same.

How the demo spent the native moves:

| Native power | Demo use |
|---|---|
| **Levels with years** | Chess and Go (1997–2016), quiz show (2011), attention factory (2017–2020), AI art studio (2021–2024), chat chorus (2022–2023), thinking + price war (2024–2025), agent pipeline (2025), then a 2026 remix. |
| **Call-and-response** | Human move / machine move (chess), question / buzzer (quiz), lead "Hey!" / crowd "Hey!" (chorus), task drops / stamp DONE (agents). Go stones on eighth notes after chess on quarter notes. |
| **Judgement words** | "Perfect!", "उदाहरण 37 उदाहरण！", "उदाहरण！", price tags getting hammered, "9.9 ✓" thought bubbles. |
| **Stats as game UI** | Podium dollar scores, a users counter racing to 1,000,000, parameter counts, price tags ($60 → $2.19), a bar chart that grows by beat. |
| **Remix / thumbnails** | One set, a month ribbon, each item gets 2 bars centre stage and then shrinks (×0.27) into a slot at the bottom. In the finale all thumbnails bounce together under a giant year. |
| **Egg → report card → credit** | A "next level" tease (NEXT egg hatches a "???" baby bot), then a typewriter recap of three lines, then the credit card. |

**Demo shape:** cold open on the cast + count-in (4 bars) → 7 levels of 9 bars (card + 8) → 1-bar REMIX card → 16-bar remix (7 items × 2 bars + 2-bar finale) → 9-bar ending (egg 2 bars, "Hi!" 1 bar, report card 3 bars, credit 3 bars incl. 0.8 s fade). Total 93 bars = 148.8 s.

How the topic is adapted: list the phases, give each one *one verb that can repeat on a beat* (place, buzz, pump, splat, sing, hammer, stamp), a year range and a set colour, and pick one "Perfect!" moment per level. The topic has a crowd (many companies and products), so they become bean contestants with name tags dropping in one per beat.

## Shots

No camera travel anywhere in the demo: a frontal, symmetrical proscenium throughout. Tempo `BPM = 150`, `B = 0.4 s`, `BARL = 1.6 s`.

| Section | Bars | Camera / cut | Note |
|---|---|---|---|
| Cold open + title | 0–3 | locked wide, punches on each count | "AI उदाहरण" 200 px, white with a 26 px ink stroke, glyphs popping 0.06 s apart; subtitle "RHYTHM OF AI · 1997 → 2026" in Fredoka; the cast drops in behind it one per half-beat, each with a pitched pip |
| Levels 1–7 | 4–66 | hard cut + 0.08 s white flash on each card bar; punches 0.008 (ticks), 0.02 (hits), 0.03–0.05 (slams) | card bar, then 8 bars of play, slam + "Perfect!" on bar 7 beat 3 |
| REMIX card + remix | 67–83 | locked wide, thumbnails shrink into bottom slots | month ribbon across the top |
| Ending | 84–92 | hard cuts on bar lines; the only fade: last 0.8 s to navy | egg → "Hi!" → report card (typewriter, one character per 1/8 beat, key click per 2 characters) → credit card |

## Score structure

- **Score (`music.py` + `synth_lib.py`)**: 150 BPM, a four-chord loop F–G–Em–Am (the J-pop "royal road", one chord per bar, `CH`), two 8-note melodies `MA` / `MB`. Instruments: tanh-shaped sine kick, band-passed noise snare and clap, hats, slap bass (`slap`, patterns funk/drive/pump/soft), detuned-saw **brass stabs** with a closing filter, square lead with vibrato, pluck (marimba), bell (music box), triangle pad, square arp, cowbell.
- Each bar gets a mode in `PLAN` (`main`, `count`, `funk`, `quiz`, `electro`, `dream`, `film`, `pop`, `popBig`, `think`, `heavy`, `agent`, `agentFast`, `fill`, `future`, `futureBig`, `egg`, `calm`, `fanfare`, `end`), one flavour per level. Level cards get a **jingle** (crash + kick + rising brass arpeggio + snare roll into the level). The 2026 remix transposes up 2 semitones.
- **Event-driven SFX**: `python demo/film.py events` exports every `ev()` from the picture to `events.json` (474 events in the demo). `music.py` maps each event name to a sound: `tock`/`bleep` (chess), `stone` (Go), `ding`/`boop`/`buzz` (quiz), `land` (plop + boing), `pip` (pitched pop, uses `f`), `slam`/`bigslam`, `stamp`, `type`, `crack`/`hatch`, `servo`, `liftoff`, `swish`, `clap`, `drop`, `blip`, `kickhit`, `splat`, `denoise`, `cheer`. Unknown names are silently ignored.
- **Shouts**: `v:<name>` events play `voices/<name>.wav`. The 40 calls are Kokoro voices (`movipy/tts/`, Apache-2.0, offline) listed in `voices/shouts.json` (id, text, Kokoro voice, speed, pitch, fx) and made by `make_voices.py`: each starts after 40 ms of silence and is pitch-shifted ×0.96–1.28 without changing length (`asetrate` + `atempo`); machine lines ("Game over.", "Move thirty seven.", "Attention!") get a light metallic ring (`fx: "robot"`). Hosts are `af_bella` / `am_puck`. The crowd "Hey!" is six different voices stacked 5–6 ms apart and panned −0.6…+0.6 (`v:crowd`, `v:heyAll`, `v:heyBig`); `v:heyVar` picks one voice per contestant. Shouts are placed 20–30 ms *before* the beat. Every call passes Whisper `small.en` (`demo/film.py` step 2).
- **Mix**: voices + SFX go to their own bus; the music is ducked by up to 40 % from a 12 Hz envelope of that bus; last 0.8 s fades; peak-normalize to 1.5 then `tanh` soft-clip ×0.9 → `music.wav` (44.1 kHz). `finish.sh` hands it to `movipy.film`: two-pass loudnorm to **−14 LUFS**, true peak at or under **−1 dBTP**, 48 kHz AAC 256k.

## Palette & props

**Canvas & line:** 1920×1080 SVG. Outline `K.ol = #1B1B1B`, width `OW = 8` px (`SO` spread: stroke, 8 px, round join and cap); 5–7 px on small parts. Hard offset shadow +10 px (banners) or +14 px (level cards).

**Palette (`K` in `demo/film.py`/`demo/film.py`):**
| Role | Colours |
|---|---|
| Ink / paper | `ol #1B1B1B`, `white #FFFFFF`, `cream #FFF6E5` (cards, report card) |
| Candy primaries | `yellow #FFD23F`, `orange #FF8C42`, `red #FF5A5F`, `pink #FF8FB1`, `green #5BD68A`, `lime #C6F16D`, `sky #8ED1FC`, `blue #4D7CFE` |
| Deep sets | `purple #6B4FBB` / `purpleD #46318F`, `teal #3FB8AF` / `tealD #2B8F88`, `navy #26264A` (ending) |
| Props | `wood #C98A52` / `woodD #8E5530`, `gray #C3CAD9`, `chalk #2F5D50`, `skin #FFD1A8` |
| Character hues | `gpt #19B388`, `claude #D97757`, `gem1 #4E7CF6` / `gem2 #9B6CF0`, `llama #F4E9D8`, `seek #5A78E8`, `dblue #2B59C3` |

Sets use `stripes()` (diagonal bands, often slowly scrolling), `dots()` (offset polka dots at 18–25 % white) or `raysEl()` (a rotating sunburst). Floor band at y = 860–900 with an 8 px ink line on top.

**Type:** Hindi = **Noto Sans Devanagari 900** (`F.sans`) everywhere; Latin display = **Fredoka 700** (`F.round`: GAME N, years, "Perfect!", name tags, numbers); **Noto Sans Devanagari** (`F.cute`) only for hand-written props. Big words use `gtext()`; title text uses `chars()`.

**Characters (`bean()` in `demo/film.py`):** a rounded bean body (160 px wide, 172 px tall at scale 1), two stubby arms with white mitten hands, two foot ovals, oval eyes with a white catch-light, pink blush, a small curved mouth that swaps to an open red mouth. Identity = body colour + belly patch + **one** head mark (antenna ball, heart, "?", moon, bolt, cloud, sprout, brush, beret, captain hat, llama wool, magnifier) + an ink name-tag pill under the feet. Gemini is two half-size beans (`twins()`). Humans (`human()`) have a shirt, a round head, hair cap, optional glasses and a sweat drop. Machines of the 1990s–2010s are boxier robots (`robotDB`, `robotAG`, `robotT`, `robotW`).

**Recurring UI:**
- **Level card** (`card()`): full-bleed set colour + scrolling stripes, a cream panel (1240×460, r 50, 10 px outline, 14 px shadow), a pill tag "GAME N", the level name auto-fitted to 720 px, the years in the set colour, an icon hopping on the left.
- **Year banner** (`banner()`): top-left sticker: year in Fredoka + name + one-line subtitle, slides in from the left with a back-ease and lifts out upward.
- **Judgement** (`judge()`): 120 px Fredoka word, pink/yellow with an 18 px ink stroke, pops at −6°.
- **Burst** (`burst()`): 8-point star + expanding white ring + 8 ink speed lines, 0.3 s.

Motion numbers: `hopY(t, h)` h 8–30 px; `hitSq` 30 rad/s for 0.35 s; downbeat squash `1 - 0.1*exp(-frac(t)*16)`; `dropY` falls 500–900 px; `heyAt` 0.24 s.

**Subtitles & titles.** No burned-in subtitles: on-screen words are the telops themselves (≤ 20 CJK characters on a banner subtitle, ≤ 12 on a plate). `game-show.srt` (generated by `make_srt.py` from `events.json` + `voices/shouts.json`) lists only the English shouts, one cue per shout, repeated crowd "Hey!"s merged.

## End card

The demo's last card carries. It is the first line of the credit card that pops in at bar 90 (144.0 s): a cream 1440×360 card (r 40, 8 px ink outline, −1.5° tilt, back-ease pop over 0.3 s) with three centred lines: `` in Fredoka 700 66 px ink (y −80), `उदाहरण Claude Movipy उदाहरण` in Noto Sans Devanagari 900 60 px (y 30), `उदाहरण：उदाहरण……` 50 px in `K.claude` (y 118). It holds 4 s and fades to navy with the film. Code: the `credit` block in the ending scene of `demo/film.py`. This sign-off belongs to this library's demo only; a user's film carries no Movipy credit and no copy of this card (take the `credit` block out when reusing the code).

## Rights & facts

- **Facts are sourced in `demo/FACTS.md`**: every claim on screen and in the shouts, with the source's own words and a verdict (checked 2026-11-07). Where the record is thin, the film says less: the chess shout is "Game over." (Game 6 of 1997 ended in resignation, not mate); the 9.11 desks are generic bots (no record says which models answered 9.11); the price tags are labelled as output prices per 1M tokens; the 2026 bar chart is Gemini 3.1 Pro's ARC-AGI-2 score from Google DeepMind's own model page; the WAIC disc is the fair's own "300+ world premieres".
- **Facts date fast.** The 2026 remix (Sonnet 5 as default, WAIC 2026, DeepSeek V4-Pro, GPT-6 Astra, Gemini versions) states them as current news. Re-check every figure and name before reusing any of it.
- **Real brands:** the contestants stand for real AI products (GPT, Claude, Gemini, DeepSeek, Kimi, Grok, Midjourney…): names only on name tags, original mascots, loose colour nods; never official logos, wordmarks or product UI (DeepSeek is a blue bean with a magnifier, not the company's whale). Real people (Kasparov, Lee Sedol, the KEN / BRAD podiums) appear only as generic cartoon stand-ins in factual banners; the quiz machine is a generic screen-faced bot, not IBM's Watson avatar. Ken Jennings's real 2011 line "I for one welcome our new computer overlords" (itself a *Simpsons* quote) is on his sign, in Hindi.
- **Genre, not a game.** The film borrows the grammar of rhythm-action party games (call-and-response cues, "Perfect!" judgements, a remix level) and names no game: the G7 task note says "उदाहरण" ("make a video in a rhythm-game style"), and the report card's grade is "Encore!".

## Switching the text to English

All strings are literals in `demo/film.py` (and three in `demo/film.py`):
1. Level cards: `card(SECT.gN, 'GAME N', '<name>', '<years>', …)`; the name auto-shrinks to 720 px.
2. Year banners: `banner(g, '<year>', '<name>', '<subtitle>', col)`; widths auto-measure.
3. Remix: `item(i, m0, m1, '<label>', …)`, `plate(p, '<text>')`, the month ribbon `` `${m}उदाहरण` `` and the finale label `'2026 · उदाहरण'`, `'उदाहरण →'`.
4. Props: quiz `QA` pairs, Ken's sign, the "9.11 उदाहरण 9.9" chalkboard, the task note, the users counter label `'उदाहरण'`, report card title + `lines`, the credit text, the title `chars()` strings. In `demo/film.py`: the robot chest label `'उदाहरण'` (`robotT`) and the sentence tokens in G3.
5. Prefer `F.round` (Fredoka) for Latin headings and keep `F.sans` for body; `init()` preloads fonts from the page's own text, so no font list changes are needed. English runs ~1.6× wider than Hindi: check banners and plates with stills.
6. Re-run `make_srt.py` if shouts change; the shouts are already English.

## Build notes

- Declarative pure-Python script: `styles/game-show/demo/film.py` (`from movipy import Film, cam, ui, fx`).
- Validate reading time and `.srt` cues: `python styles/game-show/demo/film.py --check`
- Preview draft (`854×480 @ 15fps`): `movipy preview game-show --mode draft`
- Render HD (`1920×1080 @ 24fps`): `python styles/game-show/demo/film.py --hd --out out/game-show.mp4`
