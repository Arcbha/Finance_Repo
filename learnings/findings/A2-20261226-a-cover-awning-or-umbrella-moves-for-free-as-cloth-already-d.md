---
id: A2-20261226-a-cover-awning-or-umbrella-moves-for-free-as-cloth-already-d
title: A cover awning or umbrella moves for free, as cloth already does
area: engine/soft_motion.py
severity: P2
category: reliability
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:23:04+00:00
updated: 2026-12-26T13:23:04+00:00
revision: 1
---
Category: recovery and purchases. Post: midday-2026-12-26-v5. Module: engine/soft_motion.py (switch 18_free_motion, unchanged).

## Problem
midday-2026-12-26-v5 passed its review and is needs-repair only because its cover does not move. Its bought clip lifted the whole awning through the headline: behind 61% of the words (limit 18%) and all of one line (limit 35%), with no other cut left.

## Evidence
Actual saved loop.json, job and picture.
- The free movement was on for this post but never ran: the code knows cloth, curtain, flag and tent, not awning. So a clip was bought first ($0.0446) and the still cover came after it.
- Adding the word alone is not enough. The cut-out of the subject holds the seller and his parcels, and the existing cloth bend dragged his face (seen in the frames of the first tries).

## Reproduction
`python3 free.py midday-2026-12-26-v5` from the repository's root, with the patch. It makes the loop from the saved picture in a temporary folder and judges it with poster.py's own measures. No clip is bought and no saved clip is judged.

## Root cause
A missing word, and no way to move cloth that has people under it.

## Recommendation
`awning.patch` adds awning, marquee, parasol and umbrella. Code finds the cloth by its own colours, column by column, and moves only that, laid over the untouched picture. The hem only drops and comes back, so nothing has to be invented behind it.

To finish the post, start it at the loop stage. `still_cover.free_left` answers yes on its saved files, so the free loop comes before the still. A paid review of the loop is still needed.

## Expected improvement
Measured offline on the real picture: peak 6.8% and mean 4.0% of the picture moving, 99% of frames alive, 1% of the motion under words, 0% of any line crossed, seam 1.46. All of poster.py's movement checks that `free.py` runs pass. I looked at the frames: the seller, posts and parcels stay as drawn (`frames.jpg`, `loop.mp4`).
Reach: 1 of 52 saved covers. It saves one clip ($0.0446) whenever such a cover returns.

## Risks
- The Sonnet review has not seen this loop. It may find the billow stylised.
- The hem covers a little of the seller's hair at its lowest point.
- Only striped cloth has been tried on a real cover. An umbrella is recognised by word, but no saved cover has one.

## Tested and dropped
A stiff lean for any subject that stands alone, as a second chance after a refused clip: possible on 1 of the 34 saved covers without a soft subject (premarket-2026-12-24, which had other open problems). evening-2026-12-21-v4 is refused, since hands hold the glass. Not worth the code.

## Offline test results
One new test and two new cases in engine/test_soft_motion.py, on the actual cover at half size (new fixture awning-plate.jpg). Full suite with the two other drafts of this evening: 2304 passed, 10 skipped, 22 subtests passed on main 8ca5bdd0.

## Related
E-172, E-223, E-233, E-319. Draft clip-keeps-words-space is the wider fix for clips that move behind words.

## Pull request
In https://github.com/Arcbha/Finance_Repo/pull/771 as E-553. Full suite with the whole pull request, on main bc8f9aa2: 2,411 passed, 3 skipped, 0 failed. Replays: cases 276 of 276, faults 17 of 17. The one saved session that fails (postmarket-2026-12-21-v2) also fails without it.
