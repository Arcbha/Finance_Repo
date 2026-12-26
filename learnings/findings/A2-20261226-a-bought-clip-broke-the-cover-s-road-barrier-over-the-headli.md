---
id: A2-20261226-a-bought-clip-broke-the-cover-s-road-barrier-over-the-headli
title: A bought clip broke the cover's road barrier over the headline; code can lift the bar for nothing
area: engine/soft_motion.py
severity: P1
category: false-refusal
main_commit: f5b3f0ea3190800ebf8973cb7b40cd87f8249426
status: open
created: 2026-12-26T16:42:43+00:00
updated: 2026-12-26T16:42:43+00:00
revision: 1
---
## Problem
midday-2026-12-25-v2 (Sebi) has no moving cover. Its bought clip was to lift the striped boom a few degrees. It broke the bar and dropped the pieces across the headline.

## Evidence
Actual saved cover, clip and loop.json of build-20261226-173006. The moving parts pass behind 34.2% of the words (18% is allowed) and 72.4% of one line. cuts_left is empty. The film strip shows the bar broken, so a lower picture would not save the clip.

## Root cause
engine/soft_motion.py moves only soft things. A rigid bar that needs one small turn on its post always goes to a bought clip.

## Reproduction
python -m pytest engine/test_barrier_boom.py; or python engine/rehearse.py midday-2026-12-25-v2 --redo=art,loop

## Recommendation
Merge pull request 779, commit E-574. When the action names a road barrier first and says it lifts, sways or swings, code finds the striped bar and the end its post holds, turns the bar straight on its post, lets it cover what is above and closes the strip below. It refuses when only a part of the bar is found, when the post's end is unclear, or when the bar would rise behind the words. Then a clip is bought as before.

## Expected improvement
Measured in rehearsal on the actual cover, by poster.py: accepted, peak 7.7%, mean 4.6%, moving in 99% of frames, 0% of the words covered, 2% of the motion under words. No clip to buy: about $0.045 (44,590 video tokens).
Measured on the three saved barrier covers: it lifts this one and refuses the other two, which keep their bought clip.
Not measured: how the paid reviewer judges the movement. It is small, about 4 degrees.

## Risks
The strip under the bar is closed by drawing up what stands below it, so the scooter's rear wheel and body stretch by a few pixels at the top of the swing. I looked at the largest frame and it reads clean.

## Offline test results
Actual cover at half size as fixture. 10 new tests. All commits of pull request 779 on main f5b3f0ea: 2,483 passed, 3 skipped, 0 failed; 17 fault replays pass.

## Related
E-574, E-091, E-233, E-501, E-556, E-560.
