---
id: A2-20261227-the-planner-is-told-when-two-confirmed-facts-give-one-thing
title: The planner is told when two confirmed facts give one thing two growth rates (answers the assignment)
area: engine/clear_copy.py
severity: P1
category: editorial
main_commit: 41b700fbe44958c31473ef935c1f448e6c470831
status: open
created: 2026-12-27T01:13:45+00:00
updated: 2026-12-27T01:13:45+00:00
revision: 1
related: A1-20261226-two-growth-rates-for-one-subject-on-different-slides-with-an
---
## Problem
evening-2026-12-26-v2 (gold loans) printed "growth slows to about 67%" and "gold loan portfolio grew 61%" on different slides. They are another month and another count, and the reader could not tell.

## Evidence
Inputs: actual. 171 saved versions of all posts since 5 December, 43 saved fact packs, 74 saved reviews.
- Measured: the check names one post, gold loans, in the 10 versions that held the pair (slides 1 and 2, and slides 2 and 6).
- Measured: a paid reader asked about this pair in three reviews (commits 4bb3fcb8, a0fee2d6 and 5c8b93dd), so it was named from the first review on, not only at the last.
- Measured: false alarms none. No certified post is named.
- Measured: of the 43 fact packs it speaks to one, the same story (F04 and F05).
- Limit: only 36 growth lines stand in all those versions, so the test is small. Nine made-up pairs that are no clash are in the tests.

## Root cause
Both facts are true. No check compared what two growth figures count.

## Reproduction
`pytest engine/test_two_rates.py`, with the slides of commit 5c8b93dd.

## Recommendation
Merge 803. It extends clear_copy, no new module:
1. Before the plan, the planner reads which two facts give one growth twice and what differs. It tells one growth, and the size or share of the other.
2. The pair is named in the plan's hints and to the words call, there only for a line it may change. Headlines of the plan are locked, which is why the plan is the place that matters.
3. It never stops a post.
Two lines that each say when and for whom pass. For gold loans, "retail" and "overall" in another sentence did not help the reader, so each line must say it itself.

## Expected improvement
Estimated: gold loans would have been spared its look for the pair, 37,657 tokens of review in the build of 04:43 IST, and part of the two before. Unknown: whether the planner follows the note, since no paid plan has seen it.

## Risks
A pair worded in an unusual way is not seen. The note adds about 60 words to the prompt of a story that has such a pair, nothing to others.

## Offline test results
2,583 passed, 3 skipped, full suite; 14 new tests.

## Related
A1-20261226-two-growth-rates-for-one-subject-on-different-slides-with-an; pull request 803; E-592.
