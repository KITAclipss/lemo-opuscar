# Nusantara Archive Collage — our test film

One example among many. Don't reuse its story, arc, shots, props or timings.

Test film: *Sebutir Pala* (22.0 s, 1080×1920) · `test.mp4` · source in [`demo/`](demo/). Music and foley, no voice, no subtitles.

In the 17th century the Banda Islands were the only place on earth where nutmeg grew. The Dutch East India Company (VOC, founded 1602) shipped it to Europe. The film tells it with three archive prints: a c. 1623 manuscript map of Banda, the nutmeg plate of 1599, and Wenceslaus Hollar's 1647 Indiaman.

## Story & shots

| # | Time | Shot | Camera / transition | Native move / change shown |
|---|---|---|---|---|
| 1 | 0.0–2.3 | Empty table; a typewriter slip types KEPULAUAN BANDA · ABAD KE-17 | still | typewriter (opening); keroncong enters thin |
| 2 | 1.55–3.15 | Sogan band, indigo sea and cream strip tear in; the Banda map fragment slides up onto the sea | still | assemble; sogan + indigo; saron on the map |
| 3 | 3.75–4.85 | The open nutmeg drops onto Banda with a thud; two more nuts drop | slow push begins | drop |
| 4 | 5.0–5.94 | P A L A slapped in ransom letters, brick red leading, one per eighth | push | ransom; brick red = meaning; one saron note per letter |
| 5 | 6.48–10.6 | Typed: satu-satunya asal pala di dunia; held | push to 1.1× | typewriter; vertical stacking (slip / subject / hero word / slip) |
| 6 | 9.9–10.6 | Near-silence | hold | paper only |
| 7 | 10.6–11.0 | Gong; whip pan left, a paper seam | whip pan | **gong on the turn** |
| 8 | 11.0–14.25 | Indigo wave tears in; the Indiaman slides in from the right and bobs on twos; typed: Dibawa kapal VOC ke Eropa | still | cut-out; full keroncong groove |
| 9 | 14.6–16.65 | The 1599 plate slides in as cargo; slip "gravir pala, 1599" | pull back to 0.93× | assemble |
| 10 | 18.0 | A brick-red VOC · 1602 seal is pressed onto the plate | small shake | seal (ending); small gong + saron cadence |
| 11 | 19.0–22.0 | Title slip *Sebutir Pala*; hold | still | final G chord rings out |

## Palette & props

- Palette: paper #E9DCC0, card #F5ECD8, ink #231A14, sogan #8A5A2B, brick red #B5432F, indigo #2E4A6B; newsprint #E4DCCB, cut edge #B39A74, paper back #E6DAC2.
- Printed matter: the Banda map (stains flattened by dividing by a median-filtered background, then re-inked half sogan, half ink); three nuts cut from the 1599 plate with ellipse masks; the plate itself inside its plate mark; Hollar's right-hand ship cut with a hand-traced polygon (its right edge is the scan's edge: keep it moving left so the straight cut trails).
- Paper props: typed slips (Courier Prime Bold, 44–50 px), ransom letters (IM FELL / Courier Prime on brick red, cream, ink and newsprint), the VOC · 1602 seal (brick-red ink with speckle, multiplied onto the collage), the title on a black slip (IM FELL English italic, 104 px).

## Score

96 bpm (beat 0.625 s, bar 2.5 s), G major. Keroncong bar: cello pizzicato on 16ths 0, 3, 6, 8, 11, 14 (root, octave, fifth); cuk (ukulele) chords on the "and" and "a" of each beat; cak (pluck `banjo`, an octave up) on the "e" and "a"; nylon guitar rising arpeggio from the half bar; flute line over it. Saron (synthesised: partials 1, 2.76, 5.4, 8.9 with a 0.4 % detuned twin for the gamelan beating, a quarter-tone sharp) on the map, the four PALA letters and the seal cadence. Big gong at 10.6 (the turn), small gong at 18.0 (the seal). A: G G C D7 (0–9.9); near-silence; B: G Em C D7 (11.0–19.0); G on the title.

Mix: foley from the page's events; score with a light room; compressed and peak-limited before the master (−14 LUFS).

## Build notes

```
demo/
  build.sh        one command: prints (Wikimedia thumbnails) → fonts → parts → events → picture → mix → master → readcheck → poster, style frame
  index.html      render(t): scene A (Banda) and scene B (the sea) with their own cameras, the whip pan, the seal, EV, TEXTS
  src/bake.py     palette, paper, torn papers, map / nut / plate / ship cut-outs, slips, ransom letters, seal, title
  src/collage_lib.py   noise, paper texture, torn edges, masks, cut-out with margin, engrave() (from Vintage Engraving Collage)
  mix.py          foley + keroncong score from events.json → $OUT/mix.wav
  make_fonts.py   IM FELL and Courier Prime (OFL)
  SOURCES.jsonl   the archive prints: Commons file name, page, licence, credit
  CREDITS
```

- `OUT=/some/folder sh demo/build.sh`: everything is written to `$OUT` (a work copy of the page in `$OUT/page`), `demo/` is left as it is. `LIB` at the top of `build.sh` points at the library.
- Wikimedia rate-limits original files: `build.sh` fetches the 1920-px thumbnails, with retries.
- The master is `core/render/mux.sh`, which needs ffmpeg 7. Where only ffmpeg 6 is available, the test film here was mastered with ffmpeg's two-pass `loudnorm` to −14 LUFS and light grain (`noise=c0s=3`), x264 CRF 23 `-tune grain`.
- Readcheck: every on-screen text passes.
