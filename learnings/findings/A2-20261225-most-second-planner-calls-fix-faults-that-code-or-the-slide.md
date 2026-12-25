---
id: A2-20261225-most-second-planner-calls-fix-faults-that-code-or-the-slide
title: Most second planner calls fix faults that code or the slide words call can settle
area: engine/editorial_coordinator.py
severity: P1
category: repeated expenditure
main_commit: 0943d09f
status: open
created: 2026-12-25T18:28:01+00:00
updated: 2026-12-25T18:28:01+00:00
revision: 1
---
Category: repeated expenditure. Posts: midday-2026-12-20-v2, evening-2026-12-21-v4, postmarket-2026-12-16-v2, evening-2026-12-21-v5, midday-2026-12-20-v3, and 13 older first plans.

## Problem
The first Sol plan is still sent back for faults that need no planner. These four posts of 25 December all bought the second call. It cost 8,835, 8,870, 7,251 and 8,398 tokens, 8,339 on average (measured, from `steps.jsonl`).

## Evidence
Each saved first plan was replayed through `plan_post` with nothing else supplied. **Inputs: actual saved Sol answers and each post's saved notes.** No call was made.

| | Before | After |
|---|---|---|
| First plans that need no second call, all 18 saved | 3 | 10 |
| The four posts named above | 0 | 4 |

One of the seven new passes, midday-2026-12-20-v3, comes from the separate finding on spelled figures. Both columns run with the lean planner and slide words switches on, as the 25 December posts had them. The notes are the ones saved at the end of each post, so an older post's facts may differ slightly from the day it was planned.

## Root cause
1. `edition.in_rupees` (E-381) already treats "3 trillion rupees" and "₹3 trillion" as one sum. The planner's own figure check never adopted it.
2. A company with no known NSE symbol filed as a stock story can only be a sector story, yet the planner was asked to say so. Sol's second answer chose sector both times.
3. A missing body block was asked for again. Sol's second answer named a paragraph each time.
4. A fault that stands only in a slide's body was sent back, though the slide words call writes that body again from the same fact.
5. A trade word nobody explains is found only after the plan is merged, too late for the rule that leaves wording to the slide words call.

## Recommendation
Apply `plan-first.patch` after `digits.patch` from the spelled-figures finding. `settle_first()` tries each change, checks the whole plan again, and keeps the change only when it closes a fault and opens none. Nothing in it names a company, date or story. It works only where the slide words switch is on. A wrong story, a figure the fact does not hold in a headline or dek, picture plans, the cover and the follow lines still go back to Sol.

This replaces the held `plan-line-fix` patch, which paid DeepSeek for one line. This one adds no call.

## Reproduction
`python3 replay_plan.py <copy of the repository>` for the plans, `python3 words_after.py <copy> one` for the slide words that follow. Use a throwaway copy: both rewrite post folders and put them back.

## Expected improvement
- **Measured on saved calls:** 33,354 tokens would not have been bought on the four posts.
- **Estimated:** about 8,300 tokens per post. A clean pass falls from about 83,900 to about 75,600. That alone does not reach 75,000 with a recheck.
- **Not proven:** no paid build has used it.

## Risks
- The slide words call gets one or two more lines to write. On the four posts it needed the same number of rounds after one plan as after two (2, 3, 3, 2), and ended with the same open slides. In that replay a reopened line took Sol's saved second wording, because the saved DeepSeek answers predate the change. So how well DeepSeek writes those lines is untested.
- A body that is dropped can't serve as the fallback when the rewrites keep failing.
- A sector story is asked, as a taste note only, to name 2 to 4 companies.

## Offline test results
6 new tests pass. With both patches on 0943d09f, the engine suite has 1,649 passes against 1,634, and the same 10 failures and 2 collection errors, all present without the patches in my partial copy.

## Related
E-310, E-381, E-236, E-269. Supersedes `tokens/plan-line-fix.patch`. First step of the under-75K model.

## Still sent to Sol, not addressed
One fact used on two slides while another waits (4 plans), a cover line over 16 words (1), several figures from the wrong fact (1), and wording that comes with a missing picture plan or missing size (2).
