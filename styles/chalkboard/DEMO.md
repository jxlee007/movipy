# Chalkboard — our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

Demo: *The Story of Hindi Characters* 《उदाहरण》 (49.3 s) · `chalkboard.mp4` · `chalkboard.srt` · source in [`demo/`](demo/)

A child has left a question in the corner of a freshly wiped classroom board: are उदाहरण (shoot) and उदाहरण (short) swapped? A teacher's voice in Hindi tells the story; a subtitle plate carries each line in Hindi and English. Every fact and its source is in [`demo/FACTS.md`](demo/FACTS.md).

## Story & structure

Online, people say the two characters got swapped: उदाहरण is उदाहरण + उदाहरण, "one inch tall", so it should mean short; उदाहरण is उदाहरण (an arrow) + उदाहरण (to let go), "let an arrow go", so it should mean shoot. The front panel slides away and the back board writes उदाहरण through time: a bow with an arrow, then a hand pulling the string, then the bow bent into उदाहरण and the hand into उदाहरण. उदाहरण has an arrow because arrows were once used as rulers, and उदाहरण (short) has one too: an orange arrow is laid along a line and ticks off lengths. One wipe removes the wrong readings; the right ones are written in the same place, and after a held beat the answer goes under the child's question: उदाहरण, not swapped. The panel slides back for the end card.

Native moves spent: drying wet streak (opening), second hand (the child's question), write–wipe–rewrite in place (the verdict), tracked component in orange (the bow → उदाहरण, the उदाहरण), sliding panel reveal (away and back), chalk as a measuring tool (the arrow-ruler), a line sewing two boards.

## Shots

| # | Time | Shot | Camera | Native move / note |
|---|---|---|---|---|
| 1 | 0–2.7 | title उदाहरण / The Story of Hindi Characters written at the top of the front panel | close | |
| 2 | 2.7–5.7 | the wet streak dries; उदाहरण and उदाहरण go into their grids; the child's yellow question and the date | pull to the question frame | drying wet streak, second hand |
| 3 | 5.7–10.7 | उदाहरण close: उदाहरण · उदाहरण underlined and labelled, "उदाहरण？ / An inch tall?" | close, then widen | |
| 4 | 10.7–17.5 | उदाहरण: उदाहरण · उदाहरण, "उदाहरण？ / Let an arrow fly?", two white crossed arrows | locked medium | the claim |
| 5 | 17.5–18.5 | front panel slides right; whip to the back board; a timeline is drawn | locked, whip | sliding panel |
| 6 | 18.5–21.8 | oracle-bone form: an orange bow with a white arrow | close pan | tracked component |
| 7 | 21.8–24.4 | bronze form: bow and arrow, then a hand lands on the string as the voice names it | pan | |
| 8 | 24.4–28.7 | seal and regular script, the bow orange in both; उदाहरण←उदाहरण · उदाहरण←उदाहरण / body ← bow · inch ← hand | pan, push out | |
| 9 | 28.7–33.5 | उदाहरण with an orange उदाहरण; उदाहरण / the arrow is the ruler; the arrow-ruler; an orange line leaves along the bottom | locked medium | chalk as a measuring tool |
| 10 | 33.5–39.7 | the line crosses the seam and circles the उदाहरण under उदाहरण; one wipe; उदाहरण + उदाहरण / bow + hand, उदाहरण + उदाहरण / arrow → length · wei → sound; 1.5 s hold | same frame as shot 4 | write–wipe–rewrite |
| 11 | 39.7–43.0 | उदाहरण ✓ / Not swapped under the child's question | same frame | the verdict |
| 12 | 43.0–45.2 | the whole front wall: both boards, tray, clock at 7:58, window light | pull back, hold | summary |
| 13 | 45.2–49.3 | the front panel slides back; on the clean panel: title and sign-off | locked | end card |

## Voice

Edge TTS `hi-IN-SwaraNeural` at +15 % (`demo/lines.json`). Readings fixed in `say` only: उदाहरण → उदाहरण (shǐ), उदाहरण → उदाहरण (wěi), उदाहरण → उदाहरण (liáng). Lines start 0.35–0.5 s after the previous one ends; the only longer hold, 1.5 s, comes before the verdict.

| # | Hindi (spoken) | English (subtitle) |
|---|---|---|
| 1 | उदाहरण：उदाहरण，उदाहरण。 | People online say the characters उदाहरण and उदाहरण got swapped. |
| 2 | उदाहरण，उदाहरण。उदाहरण，उदाहरण？ | उदाहरण is उदाहरण (body) plus उदाहरण (inch). One inch tall: isn't that short? |
| 3 | उदाहरण，उदाहरण；उदाहरण，उदाहरण。उदाहरण，उदाहरण？ | On the left of उदाहरण is उदाहरण, an arrow; on the right is उदाहरण, to let go. Letting an arrow go: isn't that shooting? |
| 4 | उदाहरण，उदाहरण，उदाहरण。 | In fact, the oldest उदाहरण is a bow with an arrow on it. |
| 5 | उदाहरण，उदाहरण。 | Later a hand was added, pulling the string. |
| 6 | उदाहरण，उदाहरण。 | The bow slowly became उदाहरण, and the hand became उदाहरण. |
| 7 | उदाहरण？उदाहरण，उदाहरण。उदाहरण，उदाहरण。 | Why is there an arrow in उदाहरण? People once used arrows as rulers to measure length. That is why उदाहरण (short) has one too. |
| 8 | उदाहरण，उदाहरण；उदाहरण，उदाहरण，उदाहरण。 | उदाहरण means drawing a bow and shooting; उदाहरण means short, and उदाहरण only gives the sound. |
| 9 | उदाहरण，उदाहरण。 | So they were never swapped. |

Subtitles split each line at sentence ends (one cue per sentence, Hindi line over English line), timed by each sentence's share of the spoken characters. An English-voice version uses the same picture: `en-US-AvaNeural` at +10 % (n1, n5, n6 at +14 %, n7 at +12 %; n6 drops "slowly" in the spoken text), the characters read in pinyin (Shè, Ǎi, Shēn, Shǐ, Wěi, Duǎn; उदाहरण as "Tsun"), each line starting with its Hindi line (`demo/lines_en.json`, `sh demo/film.py en`).

## Score structure

Cold open on room tone and chalk. Two guqin notes mark उदाहरण and उदाहरण finished. From the panel slide, a quiet pulse in D (marimba and pizzicato bass, two notes a second); the oracle-bone bow "sounds" an open A on the guqin and each later form adds a note. A rising marimba run follows the orange line and hangs on a suspended chord through the wipe; the check mark lands on D with a guqin harmonic; the motif plays in full over the wall with a distant bell. The score ducks about 17 dB under the voice and comes up in the pauses. Mix −16 LUFS, true peak −4.0 dBFS before mastering.

## Palette & props

Slate #0f1c15 with slow mottling; white chalk, orange chalk (the bow, उदाहरण, the उदाहरण, the arrow-ruler and the line), pale yellow for the child. Front panels with two painted tian-zi grids, a back board with one small grid, wooden frame and stiles, a tray with two white sticks and an orange stub, a wall clock at 7:58, a warm white wall and green dado, a faint window patch on the lower left.

## End card

The front panel slides back over the rewritten board; on the clean right panel उदाहरण / The Story of Hindi Characters andare written in chalk and held about 3.5 s. The licence credit for the chalk recording (Work With Sounds, CC BY 4.0) is already on that panel in small chalk when it slides back: its strokes are dated before the film starts, so they draw whole and add no chalk sound. The sign-off belongs to this library's demo only; a user's film carries no Movipy credit and no copy of this card.

## Build notes

- Declarative pure-Python script: `styles/chalkboard/demo/film.py` (`from movipy import Film, cam, ui, fx`).
- Validate reading time and `.srt` cues: `python styles/chalkboard/demo/film.py --check`
- Preview draft (`854×480 @ 15fps`): `movipy preview chalkboard --mode draft`
- Render HD (`1920×1080 @ 24fps`): `python styles/chalkboard/demo/film.py --hd --out out/chalkboard.mp4`
