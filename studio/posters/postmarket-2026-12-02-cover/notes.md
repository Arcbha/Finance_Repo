# postmarket-2026-12-02-cover — notes

Brief: cover + slides 2–3 (three options, stills) for the 2 Dec post-market carousel. News: Sensex −1.0%, Nifty −0.9%, second
day down after November's best month in six years; IT −2.2%; three outside pushes (US 10-yr 5.06%, Brent ~$95, RBI Friday).

## Facts (both sources; full table in studio/carousels/postmarket-2026-12-02/notes.md)
| Figure | Source 1 | Source 2 |
|---|---|---|
| Sensex −1.0% (−1.01%, 83,630.69) | Kotak Neo close report | Mint (fall past 1%, 2nd day) |
| Nifty −0.9% (−0.86%) | Kotak Neo | Mint |
| Nifty IT −2.2% (−2.24%) | Kotak Neo | Mint (~2%) |
| Midcap 100 −1.0%, Smallcap 100 −0.4% | Kotak Neo | single source — shown rounded (open doubt) |
| US 10-yr 5.06% | Mint (Geojit) | ET (US 2-yr 4.84%, hawkish bets) |
| Brent ~$95 | Mint ($95) | Kotak Neo ($96.31) |
| RBI Friday, 0.50 priced vs 0.25 polled | ET (Reuters poll) | Mint (MPC, hike expected) |

## Pictures
- Cover base: the editor's bookmark 20261128-191440-shots-04 (note "Bad day and looking for a reason"), 514×396 → x4
  Real-ESRGAN 2056×1584 (`assets/art-x4.png`); checked at 100 %: no signature, watermark or text in the picture.
- Option c: Commons — Oil_drum_55_gallon.jpg (maker's red lettering inpainted out, `drum-clean.png`),
  Obverse_of_the_series_2013_$100_Federal_Reserve_Note.jpg, Tower_and_building_of_Reserve_Bank_of_India,_Mumbai_01.jpg.
- Recipes: `recipes/prep.py` (upscale use, rotation, fur swatch, option-b gradient map, cut-outs + ink duotone), `recipes/pages.py`
  (a and b pages from one template, colours read from color.json).

## Artwork decision
offered 86 · looked -04, -47 (mummy scare), -50 (fight) · chose -04: its note and picture are this day (a worried search for a
reason), and a 1% orderly fall is too quiet for -47's scream or -50's knockout. 60/40 share with this post: 60 % (engine check ✓).

## Concepts
- a · same art (keep): the creature itself, crown sunk into black, claim above; slide 2 numerals cut from its fur, sized by the
  fall; slide 3 the creature turned on its side peeking from the right edge, its beam sweeping the three pushes. Chosen (studio).
- b · same pixels gradient-mapped into options.b (plum/crimson/apricot).
- c · wild: a police line-up of three real photos (Brent drum, US $100 note, RBI tower) on a height wall; slide 2 index cards hung
  from the 0 % line by cords as long as their fall; slide 3 the suspects' profile shots beside their charges.

## Loops
1. c: first headline line overflowed → both lines fit to 936 px; suspects enlarged; a-3 footer widened; c-3 crops re-aimed.
2. Date label was marked chrome (gate "Carousel chrome zones") → `data-t="copy"`; audit PASS.

New move: `numerals-cut-from-the-characters-fur` (data made from the cover character's own material).

## Open doubts
- Midcap/Smallcap have one source (Kotak Neo); confirm on NSE before publishing (notes.md says the same).
- c-3's drum and RBI crops read pale on the booking board; tighten if the editor picks c.
- Slide 3 (a) light cone sits under the three items; contrast checked by eye, re-measure in the carousel audit.

## Lessons
- A 3D character still can carry a data slide without a chart: clip the numerals with its own fur, sized by value.
- Rotating the editor's character 90° gives a genuinely new pose (peeking around a corner) from the same pixels, no redraw.
