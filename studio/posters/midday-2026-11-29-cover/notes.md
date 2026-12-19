# midday-2026-11-29-cover: notes

## Brief
Carousel `midday-2026-11-29` slide 1 (Tata Sons listing deep dive, shape zoom). Claim "The Tata empire may get a price tag" (8 words, tension "may get a price tag"). Picture: a sealed cloth-red bahi-khata with a lemon highlighter stroke over a blank "₹ ?". Pop-culture cue: none. Editor art / bookmark: none (artShelf none). Cover loop required (SHAPES.md §5).

## Facts (no figure is printed on the cover; the claim rests on these, all two-sourced in the carousel notes)
| Fact | Source 1 | Source 2 |
|---|---|---|
| Tata Sons board meets 30 Nov 2026, listing on the agenda | input article | ETV Bharat 27 Nov 2026 |
| RBI's upper-layer rule makes Tata Sons list (Oct 2021 rule, named Sep 2022, RBI wrote again Nov 2026) | RBI circular / Business Today 17 Nov 2026 | ThePrint 12 Sep 2026 / Moneylife |
| Tata Sons is unlisted today (private limited since 2017; only book values exist) | Business Standard 22 Sep 2017 / 13 Oct 2025 | Business Today 22 Sep 2017 / Outlook Business 14 Oct 2025 |

## Photo
None. Everything is drawn in code (SVG + one numpy ground layer). No signatures, watermarks or third-party marks.

## References
- ig-DTuwsd6DuuV (50 styles): one object owns the poster, flat editorial illustration, one light.
- evening-2026-11-29-cover (the peacock, 5/5): an Indian object that carries the story, never a stock symbol. This cover takes the direct side (mode mix) after v3's abstract peacock.

## Concepts
A (chosen) sealed ledger + highlighted blank price · B ownership tree as ledger ruling (a diagram, not an object) · C a price tag on Bombay House's mast (clip-art). A wins: the ledger is literally "the books", which is the post's insight (₹449 crore cost vs ₹30,705 crore book value), and the blank highlighted price is the gap.

## Build
- Ground: own recipe `recipes/ledger_desk.py` (ramp #16050A→#2A0812, cloth-red pool bottom-left, lamp lift behind the book, wood streaks, grain).
- Ledger: SVG, local 672×892, rotated −7°; feTurbulence weave + hatch pattern for cloth; stitched binding; gilt double border; pasted blush label ("बही खाता", "Tata Sons", "Market price", "₹ ?" as data-t=object, "₹ ?" is the hero); cord with knot, tails and wax seal; black highlighter with a lemon chisel nib resting at the stroke's end.
- Loop (`window.coverLoop`, 4 s): the pen lifts off the stroke as if to write tomorrow's number, hesitates, settles back; a fluorescent sheen runs once along the stroke; the desk light breathes. Text never moves; t = 0 equals poster.png (Δ 0.0). It sets up the closing line "Tomorrow a board votes on one company…": the number is about to be written.

## Loops
1. First render: all gates pass; highlighter read mustard (multiply on blush paper) and its streak lines looked like ruled paper.
2. Band to normal blend (lemon reads as lemon), two faint edge streaks, darker chisel-overlap ends. Pass.
3. Added `pal.ground` to the layer so the Rotation gate can tell the cover's ground from slide 3's (both use ledger-desk). Pass; loop rendered.

## New move
`highlighter-stroke-on-a-blank-price`: a highlighter marking a number that does not exist yet.

## Open doubts
- The cloth weave is fine at full size but soft at phone size; the book reads as "red book" first, "bahi-khata" through the Devanagari label.
- No NSE ticker tag: Tata Sons is unlisted (the point of the post).

## Lessons
- A highlighter on a light paper label must sit in normal blend: multiply on blush turns lemon into mustard.
- When two posters in a post share an own recipe, give each layer a `pal.ground`, or the Rotation gate reads both grounds as empty and equal.
