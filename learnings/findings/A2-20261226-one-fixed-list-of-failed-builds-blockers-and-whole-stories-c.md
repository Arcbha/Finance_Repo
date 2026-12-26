---
id: A2-20261226-one-fixed-list-of-failed-builds-blockers-and-whole-stories-c
title: One fixed list of failed builds, blockers and whole stories counted apart
area: studio/benchmarks/history.json
severity: P2
category: measurement
main_commit: 61358e948
status: open
created: 2026-12-26T08:21:59+00:00
updated: 2026-12-26T08:21:59+00:00
revision: 1
---
## Problem
The headline recovery count rose from 21 of 104 to 43 of 156 in a day. Most of that rise is newer builds joining the list, so it does not show whether the older failures are being recovered.

## Evidence
The 104 failed builds (14 stories) on the card of engine 4ba34af7d, read on the committed card of every engine since. Actual saved inputs, stand-in pictures and reviews.

| | 25 Dec 21:09 IST | 26 Dec 12:56 IST |
|---|---|---|
| Original blocker cleared | 21 | 22 |
| Stopped earlier by a newer rule | 29 | 27 |
| Still stopped by the same blocker | 4 | 4 |
| Stopped by another blocker at that stage | 6 | 5 |
| Only a paid review could tell | 10 | 11 |
| Cannot be tested (answer or clip not saved, outage) | 34 | 35 |
| Builds that run to the end | 5 | 21 |
| Stories whose latest build runs to the end | 1 | 5 of 14 |
| Stories where any build runs to the end | 4 | 8 of 14 |

Between 25 Dec 19:39Z and 20:33Z the replay tool began to use the pictures' real names, and builds running to the end went from 5 to 18. That part is a better test, not a better engine. Since then: 18 to 21 builds, 5 to 5 stories by latest build, 7 to 8 by any build, blockers cleared 20 to 22.

## Root cause
Not a fault: the card counts all builds it knows, a growing list.

## Reproduction
`python3 fixed_cohort.py <base history.json> <later history.json> …`, each file taken from its commit.

## Recommendation
Quote the fixed list next to the headline. Only 9 of the 104 are still stopped at a rule code could change (`by-engine.txt`, columns open and other), so code alone can take the fixed list from 22 to at most 31. The other 73 need new answers from a model, a paid look, or were never saved. Retrying those old saved words is not worth more engineering; fresh builds are the better test.

## Expected improvement
None claimed. No patch in this batch changes the count.

## Risks
A story counted as running to the end still used a stand-in review, so it is not ready to publish.

## Offline test results
Read from committed cards; nothing rerun.

## Related
A1-20261226-catch-paid-stops-with-a-free-check-before-anything-is-bought
