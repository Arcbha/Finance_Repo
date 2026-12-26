---
id: A2-20261226-a-price-or-a-move-told-without-its-base-reaches-the-paid-rev
title: A price or a move told without its base reaches the paid review
area: engine/slide_build.py, new engine/base_told.py
severity: P2
main_commit: 11d90132
status: open
created: 2026-12-26T08:22:12+00:00
updated: 2026-12-26T08:22:12+00:00
revision: 1
related: A1-20261226-find-a-price-or-a-move-told-without-its-base
---
## Problem
A slide can say a price is lower, or a cover can ask about a small fall, and never say from where. Nothing free finds it, so the paid reader does.

- **Affected posts:** midday-2026-12-24-v2 slide 6 ("open lower at ₹3,075", previous close of ₹3,270 not shown); evening-2026-12-24-v4 (the cover says 0.1% lower, slide 2 compares only with a week earlier).
- **Affected modules:** `slide_build.problems`, `slide_build.own_checks`.
## Evidence
Actual saved slides, facts and paid reviews. The reader's words: "No previous close is shown, so I had to guess what it was lower than" and "I had to guess what the 0.1% is measured against".
## Root cause
The fact holds the base, but the words stage never asks whether the slide kept it. In the rupee post the base stood on no body slide while the cover carried the figure.
## Reproduction
From the repository root: `python3 benchmarks/base.py` (posts as they stand) and `python3 benchmarks/basehist.py` (every committed version).
## Recommendation
Apply `patch/base-told.patch`.

- `missing`: a figure told as lower, higher, up or down, whose own fact gives a base that the slide does not have. A weekly comparison does not answer a daily move, and a move from the open is not told as the day's.
- `cover`: the cover's percentage has to stand with its base on a later slide. The message goes to slide 2.
- The message always quotes the base from the fact. When the facts give none, nothing is asked. Nothing is computed.
- It runs in the words stage only, never on the cover's own words or at the sign-off, so it can't stop a post after pictures are bought.
## Expected improvement
- **Measured:** both cases are found from the words alone, before any picture.
- **Estimated:** one reader question fewer on a post that has this fault. Both reviews held other questions too, so no whole look is claimed.
## Risks
- Small sample: two posts, and the rule was written with them at hand.
- The rule reads the base only when the fact words it as "from", "below", "vs" or "compared with" and names a close, a day, an open or a period.
- A line it asks about costs one more writer answer when the base does not fit the word limit.
## Offline test results
- 202 current slides of 30 posts: 1 line named, the Bosch one. No certified post is named.
- 586 slide versions in 148 committed post versions: only these two posts are named by the parts that run in the patch.
- Engine tests on 11d90132 with the patch: 2,127 passed, 18 skipped, 0 failed (8 new tests; one of them was then made independent of the post's later repairs and passes).
- Replays: the same result and the same number of requests per saved session as without the patch. The one failing session is the E-505 one already reported.
## Related
A1-20261226-find-a-price-or-a-move-told-without-its-base
