---
id: A2-20261227-a-plan-s-repeated-fact-is-swapped-by-code-and-slide-lines-ne
title: A plan's repeated fact is swapped by code, and slide lines never point at nothing (answers two assignments)
area: engine/editorial_coordinator.py, engine/clear_copy.py, engine/slide_build.py
severity: P1
category: reliability
main_commit: 8c5a483acd0e5423c272fda4bbd35b3b66e8e2c7
status: open
created: 2026-12-27T05:34:53+00:00
updated: 2026-12-27T05:34:53+00:00
revision: 1
related: A1-20261227-a-plan-with-a-story-of-six-facts-stops-on-repeats-that-code
---
## Problem
1. The stock-split plan (evening-2026-12-27-v3) stopped after two calls with one fact on two slides while another fact had none.
2. The dividend post (evening-2026-12-27-v4) had twelve unclear lines; most pointed at something the slide did not have.

Affected posts: the two above. Modules: the three named above, with engine/edition_clock.py and engine/edition_flow.py for one wording.

## Evidence
Inputs: actual saved answers of both builds, replayed. 45 saved plans, 34 of them with a second call. 1,799 saved slide versions of 110 posts.
- Measured: v3's plan passes with its two saved answers. No other saved plan gains or loses a pass, on the first call or the second.
- Measured: v4's slide on Indian Oil keeps "₹15-₹30 per share in 2017, 2018 and 2021", "a refiner" becomes Indian Oil, and "shows this next" goes.
- Measured: the new hints name no line in the 1,799 saved versions, certified posts included. So there is no false alarm there, and the fault is rare.
- No plan is settled one call earlier: v3 would still buy its second call.

## Root cause
- **The plan.** The swap of E-515 did try, and was undone, because it left slide 2 without its group's name. That is wording the slide words call settles. Two of the first plan's faults were none: "₹3,225.70" for a fact that prints "₹3225.70", and "touched ₹4,160.25", because "touched" was held to own the 52 of "52-week high".
- **"That range".** The writer had printed the range. Our own shortening removed that sentence and left the one that points at it.
- **"A refiner", "shows this next".** The plan's lead-on lines.
- **"Finished session".** Our own prompt's wording, in two places. Both now say "last trading day".
- **"crisil".** No code of ours made it. The saved answer has "CRISIL"; the reader copied it from the picture in small letters.
- **Infosys and ITC beside the story.** Three facts were lost to glued sub-headings (E-600), ONGC's payouts among them, so the pack had few payouts left.
- **The clip.** The saved record says the first picture moved by 9.2, one line lay 56% over the movement (35% allowed), and everything else passed.
- **The dateline.** Code did know before the purchase. The director was not told (E-601).

## Reproduction
`pytest engine/test_plan_false_faults.py engine/test_points_at_nothing.py`. Both stops can be replayed from .paid-calls.json of the two posts.

## Recommendation
Merge pull request 814, which now holds both (E-602 and E-603).

Not done: a warning before the plan is paid for when a story has too few facts. With E-597 this story has nine confirmed facts, not six, so there was no case to measure it on. A story of under six facts would be one; name it if it comes.

## Expected improvement
- Measured: one stopped plan of 45 now passes.
- Unknown: how much the reader's score rises on v4. Its lines about one-day closes depend on what the planner chooses next.

## Risks
A dek may lose its last sentence so that the slide's only figure stays. It must hold no "not", "may" or the like, and every check still has to pass.

## Offline test results
Full suite: 2,624 passed, 10 skipped. Both new plan tests fail on the old code. Before E-603: 316 cases pass; sessions 10 of 11, the one failure is on main too.

## Related
Pull request 814; A1-20261227-slides-point-at-things-they-never-name-or-give-dividend-paye.
