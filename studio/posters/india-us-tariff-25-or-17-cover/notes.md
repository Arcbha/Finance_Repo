# midday-2026-11-30-cover — notes

**Brief.** Cover of the midday deep dive: the US proposed a tariff of up to 25% on Indian goods, 17% if India signs a trade deal; talks in Delhi 30 Nov–2 Dec. A proposal, not a done deal. Shape: versus.
**Claim:** "India's US tariff: 25% or 17%? Decided this week." (9 words, tension word "decided"; plain, only "US" as a short form.)

## Facts (two sources each; full table in studio/carousels/midday-2026-11-30/notes.md)
| Figure | Source 1 | Source 2 |
|---|---|---|
| up to 25% on goods of India | USTR release 25 Nov 2026 (einpresswire.com/article/958999346; ustr.gov India FRN) | Baker McKenzie Global Import Blog 25 Nov 2026 |
| 17% with a trade agreement | USTR release (same) | Baker McKenzie table; CM Trade Law |
| talks 30 Nov–2 Dec ("this week") | input article (PTI) | Business Today 30 Nov 2026 |

## Picture
- Artwork 60/40: share was 40% of the last 10 posts → this post takes a picture. Chose bookmark 20261128-191440-shots-49 (tote bag), art id `bm-20261128-191440-shots-49-midday-2026-11-30` (`art choose` + `art use`). Looked at shots-18 (tin held in hands: shrimp route, but its red-gold label fights the palette) and shots-01 (two billboards: two stories, not one duel).
- Route `code-rebuild` (COVER-PLAYBOOK §7f): the bookmark is 504 px, so nothing of its pixels ships; figure, bag, straps, towel, shirt collar, hang tag drawn in SVG; cloth texture from the own recipe `recipes/cotton_weave.py` (neutral-grey plain-weave map, overlay blend, clipped to the bag). No photo, no face (headless crop), no signature/watermark to remove; the original's brand words are not carried over.
- Editor's note ("replace the text on the bag with a headline"): taken — the claim is the bag's print.
- Lineage side-by-side: `lineage.jpg`.

## References
- bookmark shots-49: the crop (headless, back three-quarter, hand at the bag's left edge), dip-dye cloth, print in the dark half.
- ig-DTuwsd6DuuV (50 design styles): Swiss flush-left grotesk stack, the numeral line as the picture.

## Concepts
1. **The bag is the shipment** (chosen): a cotton tote, India's own export, carrying a towel and a shirt, the tariff printed on it.
2. Departure board (from story): rows of shipments, India's row flapping between 25 and 17. Kept for a later post.
3. The one-point cut (from story): a giant cropped 1 between 17 and 18. Answers slide 2's question, so not the cover.

## Loops
1. First render: nums fitted larger than planned and ran into "Decided this week".
2. Line 3 now sits under the numerals (JS); gradient darkened earlier so the lead line reads 7.7:1; arm and hand redrawn.
3. Hand redrawn as palm + four fingers; string runs to the tag hole.
4. Skin gradient set to user space and the arm's shading strip dropped (it left a seam at the wrist). Audit PASS. Loop: one sheen sweeps the cloth (no text moves), frame 0 Δ 0.0.

**Measured:** hero line 239.6 px; contrast 11.7 (hero), 7.7 (lead), 12.7 (last line). Coral on the deep cloth ≈ 4.6:1, display numerals only.
**New move:** `headline-screenprinted-on-a-tote`.

## For slide 3 (coverEcho)
The tote comes back: e.g. set down on a port scale / in a customs queue, its hang tag now flipped to the back reading the dates, or the shoulder handing it across a counter. A new pose, never the same crop; no round props.

## Open doubts
- The hand is flat and glove-like (stylised on purpose). If the editor wants a more naturalistic hand, redraw it with knuckles and curled fingers.
- The upper half is the dark tee + straps (quiet on purpose, so the bag owns the frame); if it reads empty on the phone, raise the bag 40 px.

## Lessons (proposed for POSTERS.md)
- A bookmark whose object IS the story's export (cotton tote → garment/textile tariff) carries the claim as its own print: the editor's "put the headline on the bag" turns a mock-up into a literal cover with no extra props.
- Code-drawn limbs: give skin one user-space gradient across arm and hand, or every separate path shows a seam at the joint.
- Fit the numeral stack first, then flow the line under it from its measured bottom; never fix positions before fitWidth.
