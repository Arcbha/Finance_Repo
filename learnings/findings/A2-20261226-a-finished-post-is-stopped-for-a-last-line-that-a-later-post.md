---
id: A2-20261226-a-finished-post-is-stopped-for-a-last-line-that-a-later-post
title: A finished post is stopped for a last line that a later post copied from it
area: engine/follow.py
severity: P1
category: reliability
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:22:56+00:00
updated: 2026-12-26T13:22:56+00:00
revision: 1
---
## Problem
Affected posts: evening-2026-12-24-v2 (PhonePe) and midday-2026-12-26-v5 (three IPOs). Module: engine/follow.py (history, novelty). PhonePe passed its review. Its tenth build stopped at certify with "Follow slide", because its last line echoes midday-2026-12-26-v5.

## Evidence
Actual saved step rows and slides. PhonePe's plan was made on 25 December 23:43 UTC, the other post's on 26 December 08:46 UTC. PhonePe's line has not changed since. midday-2026-12-26-v5 passed this check only because its build predates the commit that dates lines by the post's day.

## Reproduction
python3 engine/follow.py check evening-2026-12-24-v2, on main.

## Root cause
The check holds each post against every other one and never asks who wrote first.

## Recommendation
In https://github.com/Arcbha/Finance_Repo/pull/771 (E-554): a post keeps the lines it already holds against posts planned after its own plan. A line written now is held against everybody, and so is a post with no plan row.
By hand: midday-2026-12-26-v5 needs a fresh last line BEFORE its cover loop and review are paid for, or it stops at certify too. Tested, these pass: "Follow The Rupee Magazine for how these three listings turn out." and "IPO applicants can compare each price band before the bidding window closes."

## Expected improvement
Measured: of 34 saved posts with a plan row, only PhonePe changes from refused to free. Estimated: its next build needs no paid step. Tokens spent so far: 214,364 in 10 attempts.

## Risks
Two posts can now carry nearly the same line when the later one was never rebuilt. The later one stays refused, so it can't become ready like that.

## Offline test results
One new test. The same pull request also mends test_likeness_list on main: it read the live list of posts and began to fail when the newest builds joined it. Full suite: 2,411 passed, 3 skipped, 0 failed. Replays: cases 276 of 276, faults 17 of 17. No paid call.

## Related
E-464, b7103fa05.
