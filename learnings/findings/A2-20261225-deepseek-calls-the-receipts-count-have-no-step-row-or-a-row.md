---
id: A2-20261225-deepseek-calls-the-receipts-count-have-no-step-row-or-a-row
title: DeepSeek calls have no step row: patch renewed for newest main, measured on 26 December
area: engine/run_report.py
severity: P2
category: token-efficiency
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-25T18:53:02+00:00
updated: 2026-12-26T13:23:20+00:00
revision: 2
related: A1-20261225-step-rows-miss-model-calls-that-the-receipts-count
---
Category: measurement. Update of A2-20261225-deepseek-calls-the-receipts-count-have-no-step-row-or-a-row, which Account 1 accepted in substance and put off to 27 December because the files were changing. Modules: engine/fact_pack.py, engine/slide_build.py, engine/repair_round.py, engine/step_result.py, engine/run_report.py, engine/planner_studio_run.sh.

## Problem
Step rows still miss DeepSeek's facts and slide words, and the cached input of repairs.

## Evidence
Actual saved receipts, step rows and answers (`gaps-22-to-26-dec.txt`).
- 26 December, 90 builds: 2,170,589 tokens metered, 1,915,426 in step rows. The missing 255,163 (11.8%) are all DeepSeek: slide words 130,999, cached input 60,416, facts 63,436, start-up question 312. Nothing is unexplained.
- The gap grew from 100,470 tokens on 25 December.

## Reproduction
With the patch: `python3 engine/step_gaps.py <build id or post>`. `all_gaps.py` prints the days, `replay26.py` the replay below.

## Root cause
As in the first draft: the fact, reserve fact and slide words calls write no row, and repair rows leave out the cached input.

## Recommendation
`step-rows-v2.patch` is the same change on newest main; only one import line had to move. `step_result.deepseek_call` writes one row per answered request. A reused answer writes nothing, and a row that cannot be written never stops a build. Totals keep coming from the receipts.

## Expected improvement
Measured by replay: 40 builds of 26 December whose saved answers still hold their usage. Missing tokens go from 245,902 to 0, and "deepseek n = n" in all 40 (`replay-40-builds-26-dec.txt`).
Estimated: no tokens saved. It makes each stage's cost exact.

## Risks
- No paid build has run with it. The first should show "deepseek n = n" with no start-up note.
- The scorecard's step count rises by up to three a build.
- A machine that dies right after a call can still lose that one row.

## Offline test results
Seven tests in engine/test_step_gaps.py and one extended in test_slide_build.py. Alone on main 393a2411: 2,300 passed, 10 skipped. With the two other drafts of this evening: 2304 passed, 10 skipped, 22 subtests passed on main 8ca5bdd0.

## Related
A1-20261225-step-rows-miss-model-calls-that-the-receipts-count.

## Pull request
Not in any pull request: Account 1 decides first.
