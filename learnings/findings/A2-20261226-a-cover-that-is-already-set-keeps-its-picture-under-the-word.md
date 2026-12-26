---
id: A2-20261226-a-cover-that-is-already-set-keeps-its-picture-under-the-word
title: A cover that is already set keeps its picture under the wordmark
area: engine/autofix.py
severity: P1
category: reliability
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:23:08+00:00
updated: 2026-12-26T13:23:08+00:00
revision: 1
---
## Problem
E-519 moves a cover picture down from under the wordmark, but only when the cover is first set. A post whose cover was set before still stops at the render on "Header contrast (pixels)" for slide 1.

## Evidence
Actual saved words, pictures and cover choice. build-20261226-015109-midday-2026-12-25-v2 (Sebi's trading curbs) stops at the render on main 7cfe0901 with "Header contrast (pixels) · 1 … 2.0:1", after E-519 was merged. Of 60 saved cover pictures it is the only one under the wordmark.

## Root cause
autofix.py answers a header contrast failure by choosing another ink. A dark head on a light ground leaves no ink that passes. free_wordmark (E-519) is never called for a cover that is already set.

## Reproduction
python3 engine/replay_history.py one build-20261226-015109-midday-2026-12-25-v2 (fetch the build's commit first; allow over five minutes).

## Recommendation
Apply the patch. For a header contrast failure on slide 1, code sets the chosen cover again with E-519's own rule, only when that rule would move the picture, and then measures and chooses the ink again.

## Expected improvement
Measured: the replay runs to the end (render, loop, review, certify, done). The clip and the review were stand-ins, so this does not say the post is ready. The rendered cover was looked at: the picture sits 48 px lower, heads are clear of the wordmark, headline and picture do not touch.
Not measured: tokens saved.

## Risks
The cover changes, so a bought cover clip made from the old picture needs a look: the post would buy or reuse its clip after this step. A cover filmed as it is, and one that already stands lower, are left alone.

## Offline test results
3 new tests pass. Measured on main 2c746de3c with all three recovery patches of this batch: 2,390 passed, 3 skipped, 1 failed. The failure (test_likeness_list, Lupin) also fails on main without them, and pull request 771 fixes it. The branch merges with 771 (head 37539290e) without a conflict, and there that test and the three new test files pass (23 passed).

## Related
E-519.

## Pull request
In https://github.com/Arcbha/Finance_Repo/pull/771 as E-555. Full suite with the whole pull request, on main bc8f9aa2: 2,411 passed, 3 skipped, 0 failed. Replays: cases 276 of 276, faults 17 of 17. The one saved session that fails (postmarket-2026-12-21-v2) also fails without it.
