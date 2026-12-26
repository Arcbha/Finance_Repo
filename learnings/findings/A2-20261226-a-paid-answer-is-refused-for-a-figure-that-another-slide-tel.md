---
id: A2-20261226-a-paid-answer-is-refused-for-a-figure-that-another-slide-tel
title: A paid answer is refused for a figure that another slide tells already
area: engine/slide_build.py
severity: P1
category: repeated-spend
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:23:12+00:00
updated: 2026-12-26T13:23:12+00:00
revision: 1
---
## Problem
midday-2026-12-26-v6 (Jakson Powergen) bought three slide-word answers in build-20261226-173002 and stopped. The last answer for slide 7 failed only because its dek named "the previous record of ₹1.76 lakh crore in 2025", an amount slide 6 tells. That amount also made the dek 19 words long, where 16 fit.

## Evidence
Actual saved answers. Four of the five refusals of the third answer are about that amount or the words it adds; the fifth is the slide total of 39 words, one over. The calls took 6,069 input and 2,462 output tokens.

## Root cause
No free repair takes a repeated amount out of a line that already names what the amount is.

## Reproduction
Replay build-20261226-173002-midday-2026-12-26-v6. On main its slides stage asks for new words.

## Recommendation
Apply the patch. "the previous record of ₹1.76 lakh crore in 2025" becomes "the previous record in 2025", and "the ₹1.76 lakh crore record" becomes "the record". Only for record, high, low and peak, only when another slide tells the figure, never in a locked line, and kept only when it closes a fault and opens none.

## Expected improvement
Measured: the third paid answer now passes and is taken from the saved file with no new call. The replay passes slides and copy, then stops at the cover, which has never been bought for this post, so its real outcome is unknown.
Reach is narrow: of 15,208 saved lines of all posts the wording rule fits three slide lines, all from this post. Expect it to help rarely.

## Risks
A reader sees the comparison without its amount; the amount is on another slide. "A total of ₹500 crore" is never touched.

## Offline test results
6 new tests pass. Measured on main 2c746de3c with all three recovery patches of this batch: 2,390 passed, 3 skipped, 1 failed. The failure (test_likeness_list, Lupin) also fails on main without them, and pull request 771 fixes it. The branch merges with 771 (head 37539290e) without a conflict, and there that test and the three new test files pass (23 passed).

## Related
E-407 (saved answers are judged again by today's checks).

## Pull request
In https://github.com/Arcbha/Finance_Repo/pull/771 as E-556. Full suite with the whole pull request, on main bc8f9aa2: 2,411 passed, 3 skipped, 0 failed. Replays: cases 276 of 276, faults 17 of 17. The one saved session that fails (postmarket-2026-12-21-v2) also fails without it.
