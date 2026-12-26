---
id: A2-20261226-pr-748-leaves-two-second-plan-calls-it-could-settle-or-shrin
title: PR 748 leaves two second plan calls it could settle or shrink
area: engine/editorial_coordinator.py
severity: P2
main_commit: 5d914cf6
status: open
created: 2026-12-26T07:11:31+00:00
updated: 2026-12-26T07:11:31+00:00
revision: 1
---
## Problem
PR 748 (E-504) shortens the plan's cover line and keeps the legal name once. On saved plans two gaps remain.

## Evidence
Seen on main 5d914cf6 with PR 748 applied.
- midday-2026-12-26-v2, 05:40 UTC: the legal-name repair is taken back. A dek that stays too long now counts 17 words, not 18, so its finding reads as a new one. The check names no slide, so the whole plan and all notes go back to the planner: 27,933 characters.
- postmarket-2026-12-17-v2: "bond yield unexplained" in a post-market plan still goes to the planner. In a deep dive the same finding is already left to the slide words call.

## Reproduction
`python3 replay_plan.py <copy>` replays every saved first plan; `python3 second_after.py` inside the copy measures the second request. No calls.

## Root cause
`legal_once` asks for no finding with new wording, although its own change rewords the open ones. `REWORD` has no entry for an unexplained term outside deep dives.

## Recommendation
Apply plan-after-748.patch on top of PR 748. The name repair stands when the count of findings falls and none of them is about that name. An unexplained term on slides 2 to the second-last goes to the slide words call, which writes that slide next anyway.

## Expected improvement
Measured offline: saved first plans that need no second call are 14 of 33 on main, 15 with PR 748, 16 with this patch. The second request of the PSU dividend plan falls from 27,933 to 16,307 characters.
Estimate: about 7,500 tokens on a post like postmarket-2026-12-17-v2 and about 2,900 on one like the PSU dividends.
Most of the other 17 plans hold a real planner fault, most often one fact on two slides while another fact has none (8 plans). This patch does not touch them.

## Risks
The slide words call may explain the term poorly. The copy check then refuses the slide as it does today, and that costs a retry of the cheaper model.

## Offline test results
Inputs: 33 actual saved plans. The tests use synthetic plans. 48 related tests pass; the full suite has the same 10 known failures as main in a partial copy.

## Related
E-504, E-367, E-464.
