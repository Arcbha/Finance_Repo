---
id: A2-20261226-covers-turn-the-saved-artwork-down-because-most-of-it-leaves
title: Covers turn the saved artwork down because most of it leaves no room for words
area: engine/creative_director.py, engine/cover_build.py, engine/cover_ready.py (new)
severity: P2
category: quality
main_commit: d90107383b02995d72b005fb41fec989b1f70558
status: open
created: 2026-12-26T10:01:56+00:00
updated: 2026-12-26T10:01:56+00:00
revision: 1
related: A1-20261226-offer-the-editor-s-saved-artwork-to-covers-built-by-the-cont
---
## Problem
The cover call already gets the taste sheet and a list of unused saved pictures, so the assignment's premise needs correcting: they are offered, and nearly always refused. Of 29 saved option-a answers with an artwork record, 2 took a picture, both times the same one (20261130-173110-shots-03).

## Evidence
Actual saved answers and pictures. Pictures are named by ID only.

| Measured | Count |
|---|---|
| Answers that say the picture fills the frame or leaves no calm part | 20 of 27 refusals |
| Answers that say no offered picture shows the news | 15 of 27 (8 give both reasons) |
| Unused pictures never offered, because the list stops at the 40 oldest | 34 of 74 |
| Unused pictures where a claim and dek fit on calm ground at 4:5 | 10 of 74 |
| Unused pictures that carry someone else's lettering, or are no picture (one is 6 by 2 pixels) | 33 of 74 |
| Width of one picture on the taste sheet as sent | about 76 px |

## Reproduction
`python3 engine/cover_ready.py` prints the shelf. The tests are in the patch (engine/test_cover_ready.py).

## Root cause
1. Most saved pictures are wide. Cut to 4:5 they lose about 40% of their width and the rest fills the frame.
2. The call is given paths in order of age, with no hint which picture has room, on a sheet too small to judge.
3. The rules never say that a metaphor is enough.

## Recommendation
Apply saved-art.patch.
- engine/cover_ready.py measures each saved picture once, with tesseract and the engine's own calm-ground test. Measurements are kept in studio/artwork/cover-ready.json.
- Each cover is offered 16 pictures instead of 40: first those whose note shares a word with the story, then an order that changes from post to post, so the whole shelf comes round.
- They are shown whole and larger on cover-offer.jpg, with the place where the words go.
- New `art.ground`: a picture with no calm part stands at the foot of the cover on a flat approved colour, with the words above it. A picture that ends in one plain colour is shown whole and the ground continues in that colour, without a seam.
- One rule line says that a metaphor is enough, and never to take a picture with lettering.
- Code records what was offered, so the answer no longer lists the ids.

## Expected improvement
Measured: pictures that can carry a cover go from 10 to 41 of 74. All 31 of the new ones were set with Bosch's cover words: none needs a box behind the words.
Input of the cover call: about 300 characters less text, and one more sheet of about 1,160 image tokens (size divided by 750). Net about 1,100 tokens more.
Output: the ids typed back were 2,234 characters in most recent answers, about 1,000 tokens (estimate), and are no longer asked for. So the call should cost about the same.
A cover that uses a saved picture as option a also saves that option's bought image (estimate, from the ledger's price per picture).

## Risks
- Unknown: whether Opus takes a picture more often. Only live cover calls can show it. If the next five covers still take none, withdraw the sheet and keep the rest.
- Tesseract misses drawn or stylised lettering: about 9 of the 41 still carry some. The larger sheet and the rule are the only guard.
- Many pictures of the 20261130 batch are about 240 px wide. They are upscaled as studio/UPSCALE.md asks, but details can look soft.
- The cover's clip with a picture on a flat ground has not been filmed.
- The measuring takes about 45 seconds once; the saved file avoids it.

## Offline test results
Free rehearsal of midday-2026-12-24-v2 as a fresh post, with its actual words, palette and facts. The cover answer was changed by hand to take 20261128-191440-shots-42 in keep mode on a ground. Bought pictures and the review were stand-ins.
- "Editor art kept" passes, "Picture resolution" passes, no word box, no shift. "Artwork 60/40" reports nothing.
- creative, layout, options, pick and art pass. The rehearsal stops at the dry run and at render for slide 4's saved words, which a newer copy rule refuses; that has nothing to do with the cover. The clip and review stages were not reached cleanly.
- Tests: 8 new ones pass. Full suite: 2,172 passed, 3 skipped, 1 failed (test_filing_is_an_event, which failed on main without the patch and is fixed since). Run on main b67dd8f6 with this round's other patches; the patch applies to the commit above.

## Related
A1-20261226-offer-the-editor-s-saved-artwork-to-covers-built-by-the-cont
