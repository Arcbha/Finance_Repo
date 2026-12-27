---
id: A2-20261226-covers-turn-the-saved-artwork-down-because-most-of-it-leaves
title: Rendered examples for the saved-artwork cover, and a ground without a seam
area: engine/cover_build.py
severity: P2
category: editorial-quality
main_commit: 85e00da47c948c180fb7847563d4785c20abafa3
status: open
created: 2026-12-26T10:01:56+00:00
updated: 2026-12-27T01:45:16+00:00
revision: 3
related: A1-20261226-offer-the-editor-s-saved-artwork-to-covers-built-by-the-cont
---
## Problem
Covers turn the editor's saved pictures down: 2 of 29 took one. This revision adds rendered examples, a correction, and the editor's decision.

## Evidence
Three covers of finished posts were set again with a saved picture, the post's own words and its approved palette. No picture was bought and no model was called. Two look like finished covers. The third shows the limit: a busy picture on a flat ground reads as a strip under the words.

| Post | Saved picture (ID) | How it stands | My reading |
|---|---|---|---|
| midday-2026-12-24-v2 | 20261128-191440-shots-42 | plain on all sides, shown whole | good; the link to a share that is still down is loose |
| midday-2026-12-19-v3 | 20261130-173110-shots-13 | plain top edge, runs out at the sides | good after the change below |
| midday-2026-12-26-v2 | 20261128-191440-shots-14 | busy to every edge | a strip; heads are cut at its top edge |

In all three the bought picture tells the news more directly. The saved ones are the editor's taste and more striking.

The images contain private bookmarks. They stay with Account 2 and are not shared here.

## Correction to the first finding
It counted 41 of 74 pictures that can carry a cover: 10 with calm ground of their own and 31 on a flat ground. Of those 31 only 7 end in a plain colour at the top or all round and look whole. The other 24 become a strip. So 17 of 74 give a cover without a seam.

Looked at by eye, 8 of those 17 still carry lettering that tesseract missed (20261130-173110-shots-03, -04, -08, -25, -38, -39, -42, -43). **That leaves 9 that blend in.** Of the 24 strips only 6 are free of lettering, a signature or a figure (20261128-191440-shots-03, -14, -26, -29, -31, -38); an earlier version of this draft guessed 13. So 15 of 74 are usable. At 60% of four posts a day they last about six days.

One more picture was tried and dropped: 20261128-191440-shots-33 carries an artist's signature, and the first version of the patch cut its head off.

## Root cause
The cover call was offered the 40 oldest pictures by path, and most of them have no calm part for the words.

## Recommendation
Apply the patch after the five milestone posts. It is based on main 85e00da4.

New in `cover_build.grounded`: when the top edge of the picture is one colour, the ground takes that colour, the picture keeps its top and comes out of the ground over an eighth of its height. The first version cut the flowers of shots-13 and left a visible edge.

## The editor's decision
26 December 2026, 18:57 IST: both kinds may be used. The attached patch does that and replaces the first one.
- `cover_ready` marks a picture calm, ground (blends in) or strip, and offers the strips last. The brief says to take a strip only when none of the others carries the news as well.
- The 26 pictures with lettering, a signature or a figure that tesseract missed are marked by eye in the kept file. A picture saved later is only read by tesseract, which can miss drawn letters.
- The brief also says: a real person's portrait only when the news is about that person (two of the 15 are portraits).
- With PR 771: the list of offered pictures is written by code from the sheet that was really shown (cover-offer.json), not from the 40 oldest. `art_lines` and its test go, because no list of 40 paths is printed any more.

## Offline test results
**27 December, on main 85e00da4:** the patch was moved to the newest main without a change to its code; only its error-log entry has a new place. Full suite: 2,571 passed, 10 skipped. It is held: no pull request until the five fresh stories are measured. A test run leaves an untracked cover-offer sheet in studio/carousels/postmarket-2026-12-18, to delete before a commit.

On PR 771 at f672b2cc (main bc8f9aa2) with saved-art-4: 2,412 passed, 0 failed, 10 skipped, `engine` and `tools` together. It also passes on main 8616de87 together with pull request 779: 2,443 passed, 3 skipped, 0 failed. The brief of midday-2026-12-26-v7 (actual saved inputs) was built and read: 15 pictures offered, the 9 that blend in first. The poster audit, the cover clip and the paid review were not run on such a cover.

## Not known
Whether the cover call picks such a picture more often, and how its clip looks on a flat ground.

## Reproduction
`python3 engine/cover_ready.py` with the patch prints which pictures can carry a cover.

## Expected improvement
Unknown until paid covers are made with it: more covers from the editor's own pictures. The call should cost about the same.

## Risks
A busy picture reads as a strip under the words. Lettering that tesseract misses in a picture saved later can get through.

## Related
A1-20261226-offer-the-editor-s-saved-artwork-to-covers-built-by-the-cont.
