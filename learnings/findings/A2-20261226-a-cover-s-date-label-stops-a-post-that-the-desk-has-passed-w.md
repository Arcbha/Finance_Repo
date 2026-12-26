---
id: A2-20261226-a-cover-s-date-label-stops-a-post-that-the-desk-has-passed-w
title: A cover's date label stops a post that the desk has passed, when the review lists the date alone
area: engine/cold_read.py, engine/repair_round.py
severity: P0
category: failed-build
main_commit: f5b3f0ea3190800ebf8973cb7b40cd87f8249426
status: withdrawn
created: 2026-12-26T16:20:17+00:00
updated: 2026-12-26T17:01:48+00:00
revision: 1
---
## Problem
midday-2026-12-26-v6 (Jakson Powergen), build of 26 December 21:22 IST: reader 4 of 5, desk PASS, and the build stopped at review. The only stop was "26 December has no confirmed fact: remove it".

## Evidence
Actual saved review, cold-read.json. The desk's figures hold {slide 1, "26 December", fact none, ok true}. The cover prints the label "26 December · Midday", which code writes. The same review wrote a new dek that answers the reader's one question, and it was not printed.

## Root cause
E-551 takes only the whole label off the desk's list. The date alone counted as an unconfirmed figure. The finding had no owner who could repair it, and one such finding keeps the second round, which prints the review's own words, from starting.

## Reproduction
`python3 engine/rehearse.py midday-2026-12-26-v6 --redo` with and without the patch.

## Recommendation
Merge pull request 779, commit E-572. The post's own day on slide 1 needs no fact unless the cover's own words say it.

## Expected improvement
Measured on the saved build with a stand-in for the review: the next request prints the new dek and finishes. It needs one short review; the last one took 10,292 tokens. With the fix in place tonight, that second look would have run inside the same attempt.

## Risks
A wrong date on the label itself would not be caught here. Code writes it from the post's name.

## Offline test results
Five new cases in engine/test_own_facts.py. All four commits of 779 on main f5b3f0ea: 2,463 passed, 0 failed.

## Related
E-551, pull request 779.
