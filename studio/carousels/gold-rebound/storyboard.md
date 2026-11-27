# gold-rebound — storyboard (carousel, 9 slides, 1080×1350)

Facts: notes.md (A = Mint, B = ET; nothing else). Colour: color.json (colorist). Type: Boska (headline, has ₹) + Satoshi (body, fixed).
Story in one line: gold bounced 1.6% on Friday off its lowest price in over a year, but the bounce came from a US holiday pause and the Fed's hikes are still expected.

## Slot plan (studio/VISUAL-MATRIX.md §4)
| # | component | slot | look | source | idea |
|---|---|---|---|---|---|
| 1 | HOOK | signature | gilded-idol-chains | poster-artist (editor ref studio/editor-assets/gold-rebound/cover-inspiration.webp, learn mode) | code-built marble statue on black, rim-lit, buried in heavy gold chains; claim "Gold's holiday bounce comes with a Fed bill." |
| 2 | LOCK-IN | data | hallmark-bar-ledger | data:stamped gold bars | four cast gold bars on paper, each stamped like a hallmark with one step of the week: low → +1.6% → MCX ~2% → week ~2.7% |
| 3 | BODY 1 + REHOOK 1 | signature-follow | (poster-artist s3) | poster-artist | "the pause": the same marble world, a moment held mid-air; Follow Rupee Mechanics footer + arrow to the Follow button |
| 4 | BODY 2 + REHOOK 2 | data | assay-tile-shelf | data:assay element tiles | the metals shelf as four assay tiles (Au, Ag, Pt, Pd) on moss-black, silver's tile tallest — silver led |
| 5 | BODY 3 + REHOOK 3 | wild | gilt-icon-seesaw | claude: Byzantine gold-leaf icon panel × mechanical balance (rates as weights) | on a beaten gold-leaf ground, an incised icon-style balance: the Fed's rate weights press down, the gold bar side rises costlier to hold |
| 6 | BODY 4 | explainer | tablet-sketch-three-dials | film-style:ipad-sketch | one pencil page on stone paper: three sketched dials (real rates, dollar, flows), half-coloured, a quote pencilled beside them |
| 7 | CLOSING + CTA | signature-return | idol-after-hours | claude: the cover's statue returns, dimmed to walnut dark, one cool rim light: the bill arrives | closing line + Dhanteras CTA |
| 8 | receipt | data | bullion-dealer-slip | data:dealer slip | the story in one savable frame, sentences only, no new figures |
| 9 | follow | follow | champagne-glint-follow | follow:commodity-wallet | solo follow slide |

Neighbours never share ground or medium: dark poster → paper data → walnut art → moss-black tiles → gold-leaf wild → stone sketch → walnut-dark return → cream slip → black follow.

## Cover test (studio/COVER-PLAYBOOK.md)
- Claim: "Gold's holiday bounce comes with a Fed bill." (8 words) · tension word: bill
- Focal point: the heavy gold chains on the statue's stone chest
- Claim type ≥ 120 px · contrast ≥ 7 (cream/gold on near-black)
- Gap it leaves: what bill, and when does it arrive? (slides 5 and 7 answer)
- Style it learns from: dramatic museum-light poster (editor ref, learn mode), never copied
- 3-second test: 5/5 (subject gold, stake "bill", one picture, readable at grid size, a question)
- Story (COVER-PLAYBOOK §8): news = gold bounced off a one-year low on a holiday pause; shows = an old idol dressed in more gold than ever; mode = metaphor; why = the bounce is a costume, the Fed's bill is still due.

## Framework
Slide 2 densest payoff · rehooks end slides 3, 4, 5 · CTA on slide 7 · receipt slide 8 (second-last) · solo follow slide 9.

## Spacing
Type ladder: tag 28 · body 44 Satoshi · heading 96/102 Boska · one hero ≥118 per slide. Content band y 150–1180; footer/rehook in the bottom quarter (top ≥ 1010, ends ≤ 1180); slide 3's follow nudge sits at top 1168.
Slides 1 and 3 are poster-artist art: they take kicker top 150 and heading top 214 / 316 only where they carry a kicker + heading; their art is open space.

Fixed y on every built slide (2, 4–9): kicker top 150 (28/1.2, box 34) · heading line 1 top 214 · heading line 2 top 316 (line step 102; one-line headings use 214 only) · hero top 456 (two-line heading; 340 if one-line).

| pair (upper → lower) | gap (px) | use |
|---|---|---|
| kicker → heading | 30 | 150 → 214 |
| heading line → heading line | 102 step | one line-height, never overlap |
| heading → hero / big figure | 38 | 2-line heading ends ~418 → hero 456 |
| hero → caption | 14 | caption (tag 28) top = hero bottom + 14, same on every slide |
| caption → body | 28 | body top = caption bottom + 28 |
| heading → body (no hero) | 36 | body top 454 under a 2-line heading |
| body → body (new paragraph) | 20 | |
| body → section label | 36 | |
| label → first list item | 20 | |
| list item → list item | 16 | one rhythm per list (item pitch = item height + 16) |
| body / figure → rehook / footer | 40 | rehook top ≥ 1010, bottom quarter; never less than the body gap above it |

Consistency: kicker→heading 30, heading→figure 38, figure→caption 14, caption→body 28, heading→body 36 on every slide (no slide off by more than 16). Gaps of 120+ are open space for art (slides 5, 6, 7 may use them) and are not forced.
