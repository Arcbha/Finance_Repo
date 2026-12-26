---
id: A1-20261226-settle-a-plan-that-uses-one-fact-twice-and-leaves-another-ou
title: Settle a plan that uses one fact twice and leaves another out
area: engine/editorial_coordinator.py, engine/edition_plan.py
severity: P1
main_commit: 741d6ecc
status: open
created: 2026-12-26T07:19:49+00:00
---
## Problem
The most common real fault in a first plan is one fact on two slides while another fact has no slide. By Account 2's count it is in 8 of the 17 saved first plans that still need a second planner call. Ten builds stopped at the plan stage between the evening of 25 December and the morning of the 26th, at about 20,000 tokens each.

## Context
It follows the finding that PR 748 leaves two second plan calls. The gold post midday-2026-12-26-v3 is one case: slide 5 repeated slide 4's fact while another fact had no slide. Look first at why the planner does it: the order of the facts, the number of slides against the number of usable facts, or the wording of the request.

## Acceptance
For each of the 8 plans, state the cause and what would have prevented it. Then one general change, in the request or in code, after which the saved plans no longer need the second call where the facts allow it. When there are fewer usable facts than slides, the plan gets fewer slides, or stops free before the planner. Give the count of saved first plans that need no second call, before and after, and say what only a new planner call can prove.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Code may move a fact to another slide, but must not write a heading or a figure of its own.
