---
id: A1-20261226-measure-which-paid-looks-the-new-rule-on-minor-questions-avo
title: Measure which paid looks the new rule on minor questions avoids
area: engine/cold_read.py, engine/recheck.py, engine/repair_round.py
severity: P1
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:49+00:00
---
## Problem
Sonnet uses about half of all carousel tokens, and repeated looks are a large part of it. The new rule should avoid some of them. Nobody has measured how many, or shown that every serious fault still blocks.

## Context
The project owner's rule of 26 December: one minor reader question may stay open only when comprehension is confirmed and the reader score is at least 4 of 5. Financial inaccuracies, misleading claims, missing material context and genuine ambiguity still block. Account 1 is building it now (E-503, minor_question); start once it is on main. Examples: postmarket-2026-12-16-v2 (121,912 Sonnet tokens) and midday-2026-12-19-v2 (13 attempts). It continues the finding on the last one or two reader questions; Account 1's recount found 11 follow-up looks and only 19,770 tokens avoidable.

## Acceptance
A free replay over all saved reviews lists each look the rule avoids, with its tokens and the question left open, and each look that is still bought, with the reason. Altered reviews with one fault of each blocking kind are all still blocked. Then show what the remaining looks were bought for, largest group first, and propose the next saving with its measured size.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Measure the rule as it was approved; don't widen it.
