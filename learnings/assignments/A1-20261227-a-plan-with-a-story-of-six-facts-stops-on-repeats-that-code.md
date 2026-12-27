---
id: A1-20261227-a-plan-with-a-story-of-six-facts-stops-on-repeats-that-code
title: A plan with a story of six facts stops on repeats that code could have settled (stock split, evening-2026-12-27-v3)
area: engine/editorial_coordinator.py, engine/clear_copy.py, engine/edition_plan.py
severity: P1
main_commit: 8c5a483acd0e5423c272fda4bbd35b3b66e8e2c7
status: open
created: 2026-12-27T05:06:39+00:00
---
## Problem
The first of the five fresh builds to stop at the plan: two faults, both still there after the paid correction call. 22,031 tokens, no post.

## Context
steps.jsonl and notes.md in studio/carousels/evening-2026-12-27-v3 (main, commit above). The faults: "slide 5 says slide 4 again", and "slide 4: F01 is already slide 2's fact, and F08 has no slide". The story has six facts: F01, F03, F05, F07, F08, F09. F07 says only that the shares are in focus. F03 to F09 hold a close, a holding, a rally and a high, so the plan had enough for its slides if each took its own fact.

## Acceptance
- When the planner's answer repeats a fact and another confirmed fact has no slide, code gives the slide the free fact and has only that slide's words asked for, or says why it can't.
- A repeated line that a slide does not need is dropped or replaced by code from that slide's own fact, before the correction call.
- When a story has too few usable facts for the slides planned, that is said before the plan is paid for, with the number of slides it can carry (the editor allows six or seven slides on a thin day for pre-market only; for other posts say so, don't decide it).
- Replayed offline on this build and on the saved plans that stopped or used a second call: how many are settled without that call, and none of the certified plans gets worse.

## Limits
Offline only, no model calls. No slide may tell a fact that is not in the pack, and no figure may be lost to make a plan pass. Don't loosen the repeat check itself.
