---
id: A2-20261226-one-word-too-many-on-the-last-slide-sends-a-plan-back-to-sol
title: One word too many on the last slide sends a plan back to Sol
area: engine/editorial_coordinator.py, engine/meaning_words.py
severity: P2
category: token-efficiency
main_commit: c831bb7b1f655ee72dfba99d393924616850ad5c
status: open
created: 2026-12-26T10:57:52+00:00
updated: 2026-12-26T10:57:52+00:00
revision: 1
---
## Problem
The last slide holds 24 words. Two saved first plans had 25, and one word bought (or helped to buy) a second Sol call. One of them was also refused for "Wednesday's close" beside a move of Thursday 17 December.

## Evidence
midday-2026-12-17-v3 (second plan call 8,320 tokens) and midday-2026-12-26-v6 (9,553 tokens). 2 of 44 different closing texts in saved plans are over 24 words, both by one.

## Reproduction
`OMP_NUM_THREADS=1 python3 replay_first_plans.py <repository copy>`. No calls. It leaves out plans whose facts were gathered again later, hides posts made after the plan, and writes the months of E-524 into the saved facts as a new build does.

## Root cause
No code shortens the last slide's own two lines. The weekday check accepts the session after a fact's date but not the session before it, which is the base every daily move is measured from.

## Recommendation
Apply last-slide-word-over.patch.
- "to see how …" becomes "for how …"; if that is not enough, "New IPO readers" becomes "IPO readers". A change stands only when it closes a fault and opens none.
- "vs / from / above / below Wednesday's close" passes when Wednesday was the last session before the fact's own date. The market holiday list is used. Any other use of that day is still refused.

## Expected improvement
Measured offline on pull request 765: first plans that need no second call go from 22 to 23 of 33 (midday-2026-12-17-v3). In midday-2026-12-26-v6 one of several faults goes; plan-false-refusals clears the rest. A second plan call costs 7,251 to 12,511 tokens. Unproven in a paid build.

## Risks
Small. "Follow The Rupee Magazine for how Siemens Limited earnings change." reads a little stiffer than the original.

## Offline test results
Actual inputs: 33 saved first plans. Synthetic inputs: 11 new tests. Full engine tests on pull request 765 together with plan-false-refusals: 2,205 passed, 10 skipped, none failed.

## Related
E-453, E-464, E-515, A2-20261225-most-second-planner-calls-fix-faults-that-code-or-the-slide
