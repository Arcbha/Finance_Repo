# evening-2026-11-29-v3-s3 — notes (poster-artist, slide 3 signature-follow)

## Brief
Slide 3 of the Kalyan Jewellers v2 carousel: heading "Kalyan Jewellers borrows gold and repays in gold." (was "…gold, not rupees.", changed for gate E-048: say what happened), open line "Cheaper debt is one part. What about sales?", subtle "Follow Rupee Mechanics" footer in the colorist's follow accent (#8FA6FF), no arrow (V-03). The cover's jeweller comes back in a new pose acting out the gold metal loan (COVER-PLAYBOOK §9).

## Facts
| On the slide | Source 1 | Source 2 |
|---|---|---|
| Kalyan Jewellers borrows gold (gold metal loans, owed in gold: cheaper gold = fewer rupees to repay) | Mint (mechanism) — F9 | Kalyan Q2 coverage: gross debt is all gold metal loans (multibagg.ai, compoundingai.in) — F9 |
| The dashed "in May" pile is 1.26× today's pile (gold ₹1,57,859 vs ₹1,25,350 per 10 g; no figure printed) | F14 | F15 |

## The art
A level brass two-pan balance on the bank's counter, plated "Bank". One pan: the cover's six gold biscuits ("Gold owed: same grams"). The other: four rupee bundles, the jeweller setting the last one down, a dashed ghost of the fifth bundle May would have needed ("Rupees to repay: fewer"). He is turned three-quarter, loupe pushed up on his brow. Text sits on open velvet (heading) and on the counter front (open line + follow), never over the art. The follow line is the counter's own inlaid lettering beside a thin brass inlay line (followCarrier), not a box or pill.

## Loops
1. Art too small, ghost hidden behind the hand, tag text wider than its plates.
2. Scene scaled 1.15× about the counter line; hand redrawn to grip the bundle's end; ghost to true scale (one bundle) drawn in front; tags moved into SVG and widened.
3. Head lowered 12 px (neck read long); stray elbow crease removed; brass inlay line added as the follow carrier. OCR reads "Follow Rupee Mechanics".

## New move
`level-balance-same-gold-fewer-notes`: a level balance shows that a debt owed in gold now settles with fewer notes.
4. Carousel audit fixes: heading → "Kalyan Jewellers borrows gold and repays in gold." at 96 px (type ladder); open line 44 px; footer 28 px; scale tags, "Bank" and "in May" moved to HTML at 28 px (tag "Rupees to repay: fewer" → "Repay: fewer rupees" so it fits at 28 px); velvet given four tone stops (valleys to the black point, crests to #3F4A3A) + a counter-front gradient: flat 53 % → 40 %.

---

# v3 (2026-11-29) — the colorist's palette, with the cover's peacock

## Colour
- recolor-map.json applied (87 + 6 hits); palette note → v3 color.json; color_gate PASS.
- Fixed after the swap: the follow footer took the map's #7FEDE3, but this slide's color.json names `follow` = #B5F6EF → set to #B5F6EF. Gold-biscuit tarnish 0.42 → 0.22 (the copper biscuits read as wood). Skin now #E8C6B2 / #DAB29A with #C2904E lines; kurta #F5EDE6 with #B8B6D4 shade, vest #34304E → #1B2470: checked, they read right.
- Peacock from color.json → peacock tokens only; a 0.18 ivory hairline (approved `hairline`) rims the bird's breast, neck and head so the indigo bird separates from the indigo velvet. No lit eye on this slide (the turquoise is the crest tips and the follow line). No colour outside color.json was needed.

## The art
The scene (balance + jeweller) scaled 1.15 → 1.05 and moved 65 px right to free the left third. The cover's peacock walks in along the bank's counter from the left, its closed train lifted up-left out of frame (eyes shingled along it at 50 %), neck bent like a question mark, beak at the gold biscuits on the balance's pan: it audits the grams owed, with "Gold owed: same grams" under its beak. The jeweller sets the last bundle on the other pan as in v2. Text and tags unchanged.

## coverEcho
The peacock: cover = fanned lopsided train on the jeweller's counter, looking up at its lit eye; slide 3 = closed train, walking, auditing the gold pan.

## v3 loops
1. Swap + follow token fix + tarnish.
2. Peacock with the train as a sliver along the counter: read as a generic blue bird.
3. Train lifted into a plume out of frame, body made an upright pear, ivory hairline rim. Audit PASS.

## New move
`peacock-audits-the-gold-pan`: the cover's symbol inspects the one thing the slide says stays the same.

## Lessons (proposed)
- A cover creature returning on slide 3 should keep its identifying silhouette (the train) in frame even when cropped; without it the bird lost its name.
