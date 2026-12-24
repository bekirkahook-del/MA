# Lesson videos

Makes the mini-lesson videos on Learn (720x1280, about 90 seconds each) on your own computer. No paid voice or video service.

```
cd tools/lesson-video
npm install                     # once
node build.mjs rx --sheet       # fast check: a picture of every slide, in out/
node build.mjs rx               # all videos of the track, into video/rx/
node build.mjs rx 3 done        # just these
```

The first run downloads the free Kokoro voice (326 MB, Apache-2.0). It needs `ffmpeg`: on PATH, in `FFMPEG=...`, or the copy inside CapCut.

| File | What it does |
|---|---|
| `scripts/<track>.mjs` | The words and slides. The only file you edit for a new track. |
| `build.mjs` | Timing, sound, captions, checks, export |
| `draw.mjs` | How each slide type looks, and the track's background (`LOOK`) |
| `hosts.mjs` | Jake and Bella |
| `say.mjs` | Turns $, %, 3.0x, WACC, Ctrl + D and so on into words the voice reads right. New term? Add it here. |
| `voice.mjs` | The voice. Lines are saved in `.cache`, so a small edit only re-records that line. |

## Adding a track
1. Copy `scripts/rx.mjs`. Facts and numbers come from the level itself. Mark made-up examples "Illustrative".
2. Odd levels are hosted by Jake, even levels by Bella.
3. `["line", 1]` makes item 2 appear with that line. `{$5M|five million}` shows the first part and says the second. A bare number in `say` is a pause in seconds ("answer it yourself").
4. Add a background to `LOOK` in `draw.mjs`.
5. Run `--sheet`, fix anything it lists, then build.
6. Add the files to `data/lesson-videos.json` and the track to `TRACKS` in `js/vlesson.js`.

Slide types: `two` `list` `time` `term` `chat` `calc` `water` (who gets paid) `bars` `keys` (keyboard shortcuts) `sheet` (small spreadsheet with formulas) `field` (football field chart). Goals, quiz, recap and payoff are added for you.
