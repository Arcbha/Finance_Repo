---
id: A2-20261226-a-picture-at-dusk-counts-as-every-other-picture-at-dusk-and
title: A picture "at dusk" counts as every other picture at dusk, and a finished post is held
area: engine/sameness.py
severity: P1
category: reliability
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:22:53+00:00
updated: 2026-12-26T13:22:53+00:00
revision: 1
---
## Problem
Affected post: midday-2026-12-26-v7 (Karur Vysya Bank). Module: engine/sameness.py (anchor, match). The paid review gave reader 5 of 5, desk PASS and freshness PASS. The build stopped at "resting elements used: empty fuel station forecourt at dusk". The post shows an office tower at dusk and no fuel station.

## Evidence
Actual saved review, step rows and likeness list, nothing synthetic. Of 73 recorded posts, 3 have a resting hit, all through this one name: midday-2026-12-24-v2, postmarket-2026-12-17-v2 and midday-2026-12-26-v7.

## Reproduction
On main, call sameness.problems("midday-2026-12-26-v7") and read the row "Sameness review".

## Root cause
A time of day was accepted as the thing a name is about. "at dusk" or "at night" then linked any two pictures.

## Recommendation
In https://github.com/Arcbha/Finance_Repo/pull/771 (E-549): a time of day defines a name only when it opens it, and on its own it never merges two names. The rest on dawn and dusk worlds stays.

## Expected improvement
Measured: 3 false hits before, 0 after. The post has cost 133,453 tokens and $0.2045 in 3 attempts; with this fix its saved review can be used. Estimated: no new review is needed if the engine accepts the saved one. Unknown until the next build.

## Risks
Two pictures that share only their hour are no longer held against each other. A world made of its hour ("night starfield ground") still is.
Seen and left alone: 76 names in the list are defined by the word "band" of a picture band, so a true repeat among them can be missed.

## Offline test results
Two new tests. Full suite with the whole pull request: 2,411 passed, 3 skipped, 0 failed. Replays: cases 276 of 276, faults 17 of 17. No paid call.

## Related
E-077, E-336, E-485.
