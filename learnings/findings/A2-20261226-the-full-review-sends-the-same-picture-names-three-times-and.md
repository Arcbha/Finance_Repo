---
id: A2-20261226-the-full-review-sends-the-same-picture-names-three-times-and
title: The full review sends the same picture names three times and an oversized comparison sheet
area: engine/small_review.py, engine/cold_read.py, engine/recheck.py
severity: P3
category: token-efficiency
main_commit: 4e46695e601298fb129f169a15f768bde400da22
status: open
created: 2026-12-26T11:36:31+00:00
updated: 2026-12-26T11:36:31+00:00
revision: 1
---
## Problem
The full Sonnet review is the largest single call of a post (median 29,848 tokens). Part of what it sends says nothing new.

## Evidence
- The list "use these names when it is the same element" holds 80 names, and 20 of them are exact repeats of another ("line chart with a threshold band" three times): 4,213 characters, 3,203 without the repeats (median of 12 posts).
- The "Measured pairs" sheet goes out at 990 x 1,920, while the other sheets were made small in step 3. 16 saved posts have one.

## Reproduction
`python3 measure.py <copy without the patch> <copy with it>`. No calls.

## Root cause
The ledger keeps several elements under one name, and the list is made from their ids. small_review.shrink never named the pairs sheet, which came later.

## Recommendation
Apply review-sends-twice.patch. The names are cut at 80 as before and then listed once each, so the reviewer sees the same information. The pairs sheet is 660 wide: each slide 330 px, with its body text still readable (I looked at the sheet of midday-2026-12-26-v2).

## Expected improvement
Estimated with the engine's own estimator (small_review.estimate) on saved posts, in results.txt: about 1,600 tokens less per full review, and about 250 on a short look that has a new picture. No paid review has confirmed it; the provider may already shrink large pictures, and then the sheet saves less.

## Risks
Very small. If two elements with one name were ever meant to differ, the list did not show that before either.

## Offline test results
- In the combined set of sixteen on main 4e46695e601298fb129f169a15f768bde400da22: full suite 2,353 passed, 3 skipped, 0 failed; recorded cases 248 of 248.
- Actual inputs: saved posts with a pairs sheet. Synthetic: one new test. Full engine tests on pull request 765 with this patch alone: 2,189 passed, 10 skipped, none failed.

## Related
Plan step 3 (21_small_review), E-336.

**On newest main (30f035b8, pull requests 765 and 766 merged):** applies alone and together with the other three of this evening (last-slide-word-over, plan-false-refusals, short-cover-answer, review-sends-twice, in that order). Full engine tests with all four: 2,232 passed, 10 skipped, none failed. Saved first plans that need no second call: 22 of 33 on main, 28 with the first two.
