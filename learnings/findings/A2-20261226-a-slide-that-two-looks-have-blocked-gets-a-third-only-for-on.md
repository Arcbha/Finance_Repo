---
id: A2-20261226-a-slide-that-two-looks-have-blocked-gets-a-third-only-for-on
title: A slide that two looks have blocked gets a third only for one last point, and never a fourth (answers the assignment on four looks)
area: engine/repair_round.py, studio/carousels/evening-2026-12-24-v4
severity: P1
category: cost
main_commit: 20089acdc87077d00545c6fe7ad76fe8fa3d5ce9
status: open
created: 2026-12-26T22:22:40+00:00
updated: 2026-12-26T22:22:40+00:00
revision: 1
related: A1-20261226-one-build-bought-four-looks-at-the-same-slide-each-with-a-ne
---
## Problem
evening-2026-12-24-v4 bought four looks at slide 7 in one build, 38,086 tokens, and still ended without a certificate. Each look asked something new.

## Evidence
Inputs: actual saved review records of all posts; stand-ins only in the rehearsal.
- Measured: 14 builds bought three or more looks. Four posts were finished by a third look: evening-2026-12-21-v4, midday-2026-12-19-v3, midday-2026-12-21-v2 and midday-2026-12-26-v5. No fourth look finished any.
- Measured: where the second look left one point at a score of 4 or 5, the third finished 3 of 5. In the other nine builds it finished 1 of 9.
- Measured: stopping always after the second look would have saved about 184,000 tokens and stopped those four finished posts.
- Measured: with the rule in 797 about 138,000 tokens are saved over nine builds, and one finished post would have been stopped in that build: midday-2026-12-26-v5. Its next request would have started at the saved words.

## Root cause
repair_round.second_due allowed another look whenever fewer points were open than before. Look two left three, look three left one, so the fourth was bought. The count does not notice that the points are new ones about the same slide.

## Reproduction
`pytest engine/test_repair_round.py`, and the review rows in the saved steps.jsonl files.

## Recommendation
Merge 797. This differs from the acceptance in one point: a third look stays allowed when the second scored 4 or 5 and left one point, because a strict stop would have cost three finished posts more. A look at another slide goes ahead as before. A new request has its own first looks.
Slide 7 of the rupee post now tells another verified fact of its pack: "The rupee lost 0.7% against the dollar in a week", its sharpest weekly fall since mid-September. The one-year dollar rate had failed in several wordings. The last slide's line now speaks of weekly moves, since the follow line must share a word with the slides.
After the merge, start it with controller_redo "render".

## Expected improvement
Measured on past builds: about 138,000 tokens over nine builds. Unknown: how often it happens in new posts.

## Risks
One build in ten or so that a third look would have finished now ends as needs-repair and needs another request.

## Offline test results
Full suite on the tree of 797: 2,564 passed, 3 skipped. A free rehearsal of the rupee post reaches done with a stand-in review; it asks for a look at slides 1, 7 and 8 only. No paid look has been bought on the new words, so whether a reader follows them is unknown.

## Related
A1-20261226-one-build-bought-four-looks-at-the-same-slide-each-with-a-ne; pull request 797; E-588.
