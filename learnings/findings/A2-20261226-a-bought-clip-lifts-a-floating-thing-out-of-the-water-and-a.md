---
id: A2-20261226-a-bought-clip-lifts-a-floating-thing-out-of-the-water-and-a
title: A bought clip lifts a floating thing out of the water, and a stray piece in a bought picture cannot be painted out
area: engine/soft_motion.py, engine/still_cover.py, engine/seedream.py
severity: P1
category: recovery
main_commit: 2919ec7664287a9f10498075694455be19fe16f5
status: open
created: 2026-12-26T19:41:04+00:00
updated: 2026-12-26T19:41:04+00:00
revision: 1
---
## Problem
Two milestone or waiting posts could not be certified because of their cover. evening-2026-12-26-v2 (gold loan relief) finished with a still cover at 23:56 IST on 26 December. midday-2026-12-25-v2 (Sebi) stopped at its review at 00:25 IST on 27 December.

## Evidence
Actual saved inputs. Gold loan: the action asks for a bangle that rocks where it floats; the bought clip raised it out of the water and bent it, and the review refused it. Sebi: the cover picture has a second, short striped piece under the barrier. When code lifted the bar, the review read that piece as "left behind near the post", and the desk asked for it to go from slide 3.

## Root cause
Code moved cloth, plants, springs and a barrier's bar only. A bought slide picture was known by its hash alone, so a cleaned one was refused as no verified source. Asking for "loop" by name after a refusal used the same refused clip again, because it fitted the picture and the action.

## Reproduction
`python3 -m pytest engine/test_afloat.py engine/test_retouched_picture.py`; `python3 engine/rehearse.py evening-2026-12-26-v2 --redo=render,loop` and the same for midday-2026-12-25-v2.

## Recommendation
Pull request 790 (E-580, E-581). It also carries the cleaned pictures and the rupee post's slide 7 in plain words.

## Expected improvement
Measured: the free loop moves 8.4% of the gold loan cover at its peak and 5.5% on average, and 1.3% of the words' ground. Of two saved covers with such an action it moves one and refuses the other. Estimated: about $0.045 saved for each cover whose subject floats. Such covers are rare, so the average hardly changes.

## Risks
The review has not yet looked at a floating loop. A cleaned picture depends on the honesty of its record; the bought original beside it lets anyone compare.

## Offline test results
Full suite: 2,501 passed, 3 skipped, 0 failed. Free rehearsals of the actual saved gold loan, Sebi and rupee posts finish as ready; the review is a stand-in.

## Related
E-574 (the barrier), E-501 (springs), E-233 (the free loop before the still).
