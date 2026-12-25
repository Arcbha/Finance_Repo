---
id: A2-20261225-deepseek-calls-the-receipts-count-have-no-step-row-or-a-row
title: DeepSeek calls the receipts count have no step row, or a row without the cached input
area: engine/run_report.py
severity: P2
category: reliability
main_commit: c7e3bbcf
status: open
created: 2026-12-25T18:53:02+00:00
updated: 2026-12-25T18:53:02+00:00
revision: 1
related: A1-20261225-step-rows-miss-model-calls-that-the-receipts-count
---
Category: measurement. Answers the assignment A1-20261225-step-rows-miss-model-calls-that-the-receipts-count. Posts: midday-2026-12-21-v2 (the fixture post) and all 47 builds of 25 December. Modules: engine/fact_pack.py, engine/slide_build.py, engine/repair_round.py, engine/step_result.py, engine/run_report.py, engine/planner_studio_run.sh.

## Problem
On 25 December the receipts of the 29 controller builds hold 118,504 DeepSeek tokens and their step rows 18,112. Sol, Opus and Sonnet match their receipts exactly on that day. DeepSeek is the only gap left in new builds.

## Evidence
Actual saved receipts, step rows, paid-call files and stage logs, nothing synthetic.
- Fixture post midday-2026-12-21-v2: receipts minus step rows is 119,965 tokens, the same gap as 662,840 minus 542,875 (picture tokens are in both of those and left out here). Every token is named: `fixture-gaps.txt`.
- 25 December, 47 builds: 886,654 metered, 786,184 in rows, 0 unexplained. 24 December, 66 builds: 0 unexplained. 23 and 22 December: 13,017 and 11,191 unexplained tokens, all DeepSeek, on the older paths. `gaps-22-to-25-dec.txt` has each day and reason.

## Reproduction
Apply `step-rows.patch`, then `python3 engine/step_gaps.py midday-2026-12-21-v2 --root engine/fixtures/tokens`. Any build id or post works without `--root`. No model is asked. `all_gaps.py` prints the days and `replay_rows.py` the replay below; both run from the repository's root.

## Root cause
1. The fact call, the reserve fact call and the slide words call write no step row. Slide words only reach stages.jsonl, after the stage ends, so a crash loses them (premarket-2026-12-24-v2 on 24 December: 5,768 tokens with no record).
2. Repair rows leave out the cached input: 981 in the row against 1,365 paid.
3. The start-up question to DeepSeek, 39 tokens, is asked by the shell and has no row.
4. A failed fact call's saved answer is replaced by the next build's, so the only trace was the stage's error line.
5. Older causes, already gone from new builds: recheck rows without tokens (24 December), cover rows without tokens (22 and 23 December), and agent-steered builds, whose own session writes no row (7,690,556 Sol tokens on 23 December).

## Recommendation
`step-rows.patch`:
- One function, `step_result.deepseek_call`, writes a row per answered request with input, cached input and output. Facts, reserve facts, slide words and repairs use it, and the start-up reply is read off its file. A reused answer writes nothing. A row that cannot be written never stops a build.
- `run_report` reads those rows when they exist and then adds nothing from the saved answers or the stage log, so nothing counts twice. Older builds are read as before.
- `engine/step_gaps.py` is the free report: per build, each receipt measurement with no matching row, and why.

## Expected improvement
Measured by replay: 13 builds of 25 December whose saved answers all still hold their usage. Their rows were written again with the patched function and compared. Missing tokens go from 72,305 to 0, and the stages in the report add up to the receipt in all 13 (`replay-13-builds.txt`).
Estimated: none in tokens. This saves no model call; it makes each stage's cost exact.

## Risks
- Step rows now include facts and slide words, so the scorecard's count of steps rises by up to three in a build. The receipt stays the source for totals.
- No paid build has run with the patch. The first one should show "deepseek n = n" in its report with no start-up note.
- Agent worker stages and an agent's own session are named but still have no row. They are in the receipt.
- The post's rows are pushed at the next save, so a machine that dies right after a call can still lose that one row.

## Offline test results
Seven new tests in engine/test_step_gaps.py (synthetic numbers, plus the actual fixture) and one extended in test_slide_build.py. test_token_ledger, test_post_cost and test_run_report pass. Full suite: 1,672 pass against 1,665 on main, with the same 10 failures and 2 collection errors in both, caused by files missing from my partial copy.

## Related
Assignment A1-20261225-step-rows-miss-model-calls-that-the-receipts-count. Applies together with the dead-switches patch.
