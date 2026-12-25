---
id: A2-20261225-about-72-percent-of-what-each-sonnet-review-bills-as-output
title: About 72 percent of what each Sonnet review bills as output is not in its answer
area: token economics, independent review
severity: P3
category: experimental, token use
main_commit: ed020ec8
status: open
created: 2026-12-25T19:11:55+00:00
updated: 2026-12-25T19:11:55+00:00
revision: 1
---
## Problem
A full Sonnet review bills a median of 5,362 output tokens, and its answer is at most about 1,500. The rest is most likely the model's thinking, which the receipts do not list separately. No effort level is set for the review, while the Opus cover call has one.

## Evidence
Actual saved inputs only: 12 full reviews and 9 rechecks of 23 to 25 December, read from `.paid-calls.json` (`unseen-output.txt`).
- Full reviews: 64,557 output tokens billed, about 18,068 in the answers. About 3,874 a call is unseen.
- Rechecks: 21,504 billed, about 5,409 in the answers. About 1,788 a call is unseen.
- Answer tokens are estimated at 3 characters each, which overstates the answer, so the unseen part is if anything larger.

How the Opus cover call responded to the same setting (one-request calls in the receipts): 8 calls at medium effort on 24 December averaged 11,128 output tokens (10,529 to 11,920). 4 calls at low effort on 25 December averaged 9,610 (8,984 to 10,253). That is 14 percent less, on different posts, so the stories may explain part of it. The status page already records that medium cut nothing.

Affected module: `engine/studio_role.py`, `run_inline_review`. Affected posts: every post with the inline review.

## Reproduction
From the repository's root: `python3 unseen_output.py`. It reads saved files only and costs nothing.

## Root cause
`run_inline_review` never sets `CLAUDE_RUN_EFFORT`, so the review runs at the command line's default effort.

## Recommendation
Hold this until the first-pass faults are settled. Then run it as a trial and not as a default. `review-effort.patch` adds a per-post switch, `24_low_effort_review`, with no post listed, so nothing changes until Account 1 names one.

Before any post relies on it, compare both settings on the same saved pictures of posts whose review found true faults, for example evening-2026-12-21-v3 and postmarket-2026-12-21-v2. Keep the setting only if low effort finds every fault that was confirmed. A review that misses one costs more than this saves.

## Expected improvement
Measured: none for Sonnet. No review has run at low effort.
Estimated: about 750 tokens a full review if Sonnet falls by the same 14 percent as Opus. The most it could ever be is about 3,900. The under-75,000 forecast should not count it.

## Risks
The review is the independent check on facts and clarity, and less thinking may miss a fault. This is the main reason for P3 and for the comparison above. Figures are also checked by code, but clarity is not.

## Offline test results
33 tests pass in the four review and cover-call test files, including new assertions that the call is unchanged with no post listed and that a listed post sends low effort. The full suite was not run for this patch. The tests use synthetic inputs and prove the wiring only.

Also measured and dropped: trimming the recheck's prompt. For a one-slide recheck of evening-2026-12-21-v4 the whole fact and slide pack is about 1,164 tokens, and the reviewer needs the other slides to notice repetition.

## Related
B3 on the status page (E-216, E-243), which did the same for the Opus cover call.
