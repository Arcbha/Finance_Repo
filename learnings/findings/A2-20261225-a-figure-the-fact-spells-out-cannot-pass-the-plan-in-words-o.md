---
id: A2-20261225-a-figure-the-fact-spells-out-cannot-pass-the-plan-in-words-o
title: A figure the fact spells out cannot pass the plan in words or in digits
area: engine/editorial_coordinator.py
severity: P1
category: reliability
main_commit: 0943d09f
status: open
created: 2026-12-25T18:27:58+00:00
updated: 2026-12-25T18:27:58+00:00
revision: 1
---
Category: preventable production failure. Post: midday-2026-12-20-v3, stopped at its plan on 25 December at 23:45 IST.

## Problem
The fact reads "adding one crore investors in eight months". Sol's first headline, "NSE adds a crore people in eight months", was refused: write figures as digits. Its second, "NSE adds 1 crore people in 8 months", was refused too: 8 is not in the fact. Both headlines are true. The stage failed after 20,161 tokens (11,831 and 8,330, measured).

## Evidence
**Inputs: the two actual saved Sol answers and the post's saved notes.** Replayed on 0943d09f, both are refused as in production. With the patch the first answer passes the plan checks and the preflight, so the second call is not bought.

## Root cause
One check demands digits. The figure check then reads only digits in the fact. The "1" passed by luck, because the row's source number "S01" contains it.

## Recommendation
Apply `digits.patch` first; it stands alone.
- `in_digits()` reads a spelled count before a magnitude (crore, lakh, million) or a time unit (days, months, quarters) as its figure. "One of the banks" stays words.
- The plan check and `fact_with_values()`, which the later checks read, both use it.
- Where the slide's own fact holds the figure, code writes the digits itself, so no planner call is needed. A spelled figure the fact does not hold still goes back.

## Reproduction
`python3 replay_plan.py <throwaway copy> midday-2026-12-20-v3`, with the script from the second-planner-call finding. `engine/test_plan_digits.py` holds the cases.

## Expected improvement
- **Measured on saved calls:** the stopped plan passes, and its second call (8,330 tokens) is not needed.
- **Estimated:** any story whose source spells a count is exposed. I did not count how many do.
- **Not proven:** the later stages of this post have no saved answers, so this does not show that the post would finish.

## Risks
A slide may now print the digits of any count its fact spells out before those units, also if it uses the count for something else. That is the same limit digits already have.

## Offline test results
9 new tests pass, including counts that must stay words and a figure the fact lacks. The full suite result is in the second-planner-call finding.

## Related
E-377 to E-385 (the same story), E-322, E-381.
