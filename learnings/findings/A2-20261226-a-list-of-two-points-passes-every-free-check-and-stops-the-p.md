---
id: A2-20261226-a-list-of-two-points-passes-every-free-check-and-stops-the-p
title: A list of two points passes every free check and stops the post at the render, after the pictures are bought
area: engine/slide_build.py, engine/dry_run.py
severity: P1
main_commit: 6ef2ca63c7924b118610a31194a05ec4e2bb82fb
status: open
created: 2026-12-26T07:21:45+00:00
updated: 2026-12-26T07:21:45+00:00
revision: 1
---
## Problem
postmarket-2026-12-17-v2 stopped at the render on 26 December, 12:23 IST: "Body block: slide 6: numbered with 2 items (3-5)". The cover call (21,836 tokens) and all pictures of that attempt were already paid. Nothing after the render can mend it, so a retry would have stopped at the same line.

## Evidence
- The plan gave slide 6 three points. The saved slide has held two since commit c79f3810 (10:07 IST).
- `.dry-run.json` of that build: "local contrast below 4.5:1 on 'Sensex and Bank Nifty also beat theirs.'", rc 2, no slide was read. evening-2026-12-24-v4 ended the same way that day.
- `.repair-round.json`: the line's owner is "art or engine", so no repair is tried.

## Reproduction
On main: `python3 engine/dry_run.py postmarket-2026-12-17-v2`. With another stand-in picture behind the cover it prints the Body block line in 146 s, free. Then `python3 list_sweep.py` lists every saved list below three points.

## Root cause
Two gaps in a row. `slide_build.problems` checks that a list is not empty and has at most 5 entries, never the minimum that grammar.py asks for. The dry run would have caught it, but it judges the cover words' contrast against a stand-in picture's colours, and a refusal there ends the run before any slide is read.

## Recommendation
Apply list-least.patch.
1. `own_checks` asks for 3 entries on the slides grammar.py reads (2 to the third-last). The words call rewrites the slide in its normal rounds.
2. The dry run tries up to 4 stand-in pictures when contrast is the only refusal.

## Expected improvement
Measured: a post in this state is refused before the cover call instead of after it, which is 21,836 tokens and the pictures on this post. The dry run of evening-2026-12-24-v4 now reaches the end.
Estimate: it is a rare fault, 2 of 48 saved list slides, so perhaps one build in 25.

## Risks
A list that has only two true points gets one more DeepSeek request and may then stop, before anything dear is bought. The dry run takes up to 40 seconds longer when a stand-in fails.

## Offline test results
Actual saved inputs: over all 80 December posts, exactly the two short lists are newly refused and no other verdict changes. A substitute writer's answer of three points built from the post's own fact F04 passes (42 of 50 words). Four new tests with synthetic slides pass. Full suite in a complete worktree: 2,093 passed, 1 failed; that test (test_plan_reasks_only_failing_slides) used a one-bullet example slide, which now has three, and passes; the whole suite was not run again after that edit. No paid build has used this.

## Related
E-135, E-293.
