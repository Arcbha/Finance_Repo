---
id: A2-20261226-the-order-for-a-cover-clip-never-says-that-the-words-space-m
title: The order for a cover clip never says that the words' space must stay empty
area: engine/cover_build.py
severity: P1
category: repeated-spend
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:23:00+00:00
updated: 2026-12-26T13:23:00+00:00
revision: 1
---
Category: first-pass failure. Posts: evening-2026-12-21-v4, evening-2026-12-24-v2, evening-2026-12-24-v4, midday-2026-12-19-v3, midday-2026-12-20-v2, midday-2026-12-24-v2, midday-2026-12-24-v3, midday-2026-12-25-v4, midday-2026-12-26-v5, premarket-2026-12-23. Modules: engine/cover_build.py (finish), engine/seedance.py (read only).

## Problem
29 posts have a cover-clip step since 20 December. In 10 of them the first loop was refused because it moved behind the words, and the clip step failed. Eight reached a passing loop in a later step. Two still have a still cover and needs-repair.

## Evidence
Actual saved step rows and loop files, nothing synthetic (`survey.py`, run from the repository's root).
- The clip model gets the picture without its words. Its order says "all the text fields stay still", which names nothing in that picture.
- "It never rises into the empty area above it, where the words stand" exists only in repair_round.WIDER, for a second take. Since E-223 no second take is bought, so no new clip is told.
- 38 clips since 22 December cost an estimated $2.088, $0.0446 each at two seconds.

## Reproduction
Read `motion.still` in the ten posts' poster.json and `seedance.video_prompt` built from it.

## Root cause
The words are drawn over the picture later. Code knows where they stand, but does not say so in the order.

## Recommendation
`words-space.patch`: `held_still` adds one sentence to what stays still: "The empty area at the top of the picture stays empty from the first second to the last: nothing rises, leans, swings or grows into it". Code picks top, bottom or around the moving subject from the text boxes. A post whose action is unchanged keeps the order its clip was bought with, so no saved clip is bought twice.

## Expected improvement
Measured: 10 of 29 first loops refused for this. How many the sentence prevents is unknown: only new bought clips can show it. Watch the same count on the next ten new covers, 3 or 4 refusals being today's rate. No tokens are added: the order goes to the clip model.

## Risks
- The clip may move less and be refused as too small. That happened in 2 of the 29 without the sentence.
- The reviewer sees the same sentence as part of what must stay still.
- No switch: new covers get it at once.

## Offline test results
One new test in engine/test_cover_build.py (synthetic layout). No clip bought. Full suite with the two other drafts of this evening: 2304 passed, 10 skipped, 22 subtests passed on main 8ca5bdd0.

## Related
E-091, E-223, E-319. The free awning movement (awning-moves-free) covers midday-2026-12-26-v5 itself.

## Pull request
In https://github.com/Arcbha/Finance_Repo/pull/771 as E-552. Full suite with the whole pull request, on main bc8f9aa2: 2,411 passed, 3 skipped, 0 failed. Replays: cases 276 of 276, faults 17 of 17. The one saved session that fails (postmarket-2026-12-21-v2) also fails without it.
