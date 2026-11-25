# market-rally-nov25-cover · replicate (visual language) · carousel-cover

## Brief
Editor 2026-11-25: "use the last visual language to make a coverart for this news item. Make cover art in a way it drives the context
today's market news." Reference: `reference.png` (LUGA Poster Biennale 2026, Iban Ramón). Replicate the riso cut-out language; our
subject, words, data. No reference text, event name or brand.

## Reference, sampled (PIL, poster area 300 × 420 px of the 317 × 421 screenshot; right 17 px and bottom row are screenshot chrome)
- Format 1 : 1.40 (A-series). Ours 4:5 → rescale vertically; keep horizontal fractions.
- Ground: flat pale sage, rgb(214,224,209), zero variance (unprinted stock).
- Ink: one solid red, rgb(220,37,63) in solids (comb: 99.7 % ink, no speckle).
- Grain: pale speckle inside the ink, density varies by area: comb ~0 %, face 3–15 %, neck/wattle edges up to ~40 %. Grain = a density field, not uniform noise.
- Creature: bbox 15–93 % of width, 15–98 % of height; ink covers 38 % of the frame. Built from flat polygons (triangle beak in two thin
  shards, quarter-circle comb lobes, a square-cut neck). Neck runs to the bottom edge.
- Eye: solid black dot, Ø ≈ 6 % of width, printed on the ink; the only black in the creature.
- Type: Helvetica-class regular, sentence case, tight leading (line pitch ≈ 1.05 × size), size ≈ 4.0–4.3 % of width (≈ 45 px at 1080).
  Blocks at top-left, top-right (ragged right-aligned), mid-left, mid-right, bottom-left; left margin 2.8 % W. One line in the ink colour
  (the subtitle under the top-left name); the rest near-black. Type overprints the ink (black over red stays black: multiply).
- Deliberate deviations (cover gates): claim ≥ 120 px (the reference's type ×2.7), text ≥ 72 px from sides, top 110 / bottom 92 px clear of text.

## Facts (both sources)
| figure | source 1 | source 2 |
|---|---|---|
| Sensex 83,938.28, +1,502.29, +1.82 %, Wed 25 Nov close | Yahoo ^BSESN, re-fetched 2026-11-25 (prev 82,435.99) | Business Standard closing report |
| Nifty 25,819.25, +469.60, +1.85 % | Yahoo ^NSEI, re-fetched (prev 25,349.65) | Business Standard closing report |
| Monday ~2 % fall, Tuesday holiday | NSE + Yahoo | holiday lists (Angel One, Kotak Neo) |

## Concepts
- **A (chosen) Riso bull tossing the chip**: geometric bull's head charging up/out of the right edge, a horn flicking a small chip off
  the frame. Bull = market (1-second read), charge = +1,502, chip = AI money's flight (the lens) → gap "why would scared AI money lift India?"
- B Dawn rooster: rejected, it is the reference's character; "woke up" has no why.
- C Elephant trunk as the up-line: rejected, reads as decoration first; crowds the margins.

Claim: "AI money got scared." / "Sensex jumped 1,502." + small overprint "25 Nov, +1.82%" (12 words by the audit's count, 2 groups).
Built as a FRONTAL bull (v2): the first profile build read as a goat/llama; head-on with horns, forelock and nostrils reads as a bull in one second.

## Colour brief (for the colorist, iron gate)
- In step with the carousel's `color.json` (paper-riso-green). Reference colours sampled: ground rgb(214,224,209), ink rgb(220,37,63), type black.
- Ground: the pale unprinted stock (the carousel's pale sage cover ground fits), flat, no gradient.
- One ink: the bull in the emerald riso ink (solids + a lighter speckle read of the same ink is fine; tell me if you want a tint token).
- Counter: vermilion, used ONCE, on the falling chip only (it fell; matches the carousel rule).
- Type: near-black green ink for the claim on pale ground (needs ≥ 7:1); the small overprint group sits on the emerald (needs ≥ 4.5:1);
  one small line in the deeper emerald ink (needs ≥ 4.5:1 on pale). Eye: black dot (neutral).
- Must stay legible: claim on pale ≥ 7; carousel chrome (wordmark top, Swipe → bottom) sits over pale/ink: tell me if it needs a token.

## Build (Phase B)
- Colour: color.json by the colorist (gate PASS): ground #E4EEDF, ink #00A86B, counter #FF5B3A (chip only), type #10231A, black eyes.
- Photo: none (code-made cut-out; no credit). Lead recipe: `riso-cutout` (recipes/riso_cutout.py: shapes → ink map → clumped specks by a
  density field = base × piece factor + fbm blotches + rotated drum streaks + bottom ramp; ragged 1–2 px edges; `transform` rotate/scale/move, `fixed` shapes skip it).
- Measured: claim 124 px, contrast 13.77 (pixels, #10231A on #E4EEDF); overprint 46 px on ink 5.3:1; ink coverage 26 %; Swipe zone (x > 860, y > 1240) ink-free; claims 0 % ink in their boxes.

## Loops
1. v1 → v2: profile bull read as a goat with a long neck; rebuilt head-on (horns, zigzag forelock, angry paper brows, nostrils), claim 2 moved bottom-left.
2. v2 → v3: grain too even ("worm" clumps); finer specks, fbm blotches + rotated streaks, solid eye discs (the reference's eye construction), +6° head tilt toward the chip.
3. v3 → v5: bull too small; scaled 1.12, horns made fixed shapes so the right horn's tip stays in frame under the flicked chip; chest narrowed off the Swipe zone.
4. compare → v7/v8: piece contrast as in the reference (solid horns/forelock/ears/muzzle vs heavily speckled face and chest), scale 1.18, type tightened −0.02em, left horn re-anchored to the head corner.

## Differences left vs the reference (deliberate)
- Type is one large claim size (124 px, cover gate) + one small size, not five small scattered blocks; 2 groups, not 5 (cover budget).
- The creature covers 26 % ink vs 38 %: the claim column needs clean pale ground for ≥ 7:1; only the small group overprints the ink.
- No coloured type line (the reference's red subtitle): the deeper emerald fails 7:1 for the claim and the small group sits on the ink.

## Lessons
- Riso is pieces, not a filter: solid pieces (horns, muzzle, eye discs) beside heavily speckled pieces (face, neck) carry the print look; uniform grain reads as a texture overlay.
- Speckle = blotches + streaks + fine dots: an fbm density field plus long rotated noise (the drum) at fine clump size; uniform clumped noise reads as camouflage.
- A geometric animal must pass the one-second name test from its most iconic view: a bull head-on (horns, forelock, nostrils), not in profile.
- In a cover, overprint only the small group: the claim needs clean ground (≥ 7:1), so the reference's type-over-creature becomes one small figure line across the creature's edge.


## Loop 5 (Claude Code, 2026-11-25)
Carousel gate "Cover budget" wanted hero ≥ 35 % (was 26 %). Bull transform scale 1.18 → 1.50, about [760, 1000], move [56, 34]: the head now fills the right two-thirds like the reference's rooster, horns and forelock cropped by the top-right, muzzle bleeding off the bottom. Hero share 39 % (silhouette; solid ink 34.8 %). Claim and the small group untouched.
