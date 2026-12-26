---
id: A2-20261226-the-dry-run-gives-up-on-a-cover-contrast-refusal-and-then-sa
title: The dry run gives up on a cover contrast refusal and then says nothing about the slides
area: engine/dry_run.py
severity: P2
main_commit: 8f798368a5698665638f7ca382e745e9c17e3c33
status: open
created: 2026-12-26T07:43:54+00:00
updated: 2026-12-26T07:43:54+00:00
revision: 1
related: A2-20261226-a-list-of-two-points-passes-every-free-check-and-stops-the-p
---
## Problem
This is the part you asked for alone after E-505. When the cover words are refused for contrast, the dry run ends as "not finished" and never reads a slide. The pictures are then bought without that check. On postmarket-2026-12-17-v2 it hid the two-line list.

## Evidence
Two of the 25 saved .dry-run.json files ended this way, evening-2026-12-24-v4 (09:12 IST) and postmarket-2026-12-17-v2 (12:26 IST), both on 26 December, both with "local contrast below 4.5:1" on the dek. The second ran after E-489 was merged.

## Reproduction
The refusal itself does not come back on my machine: both posts run to the end, and 6 different stand-in covers for the 17 December close all pass on main (contrast_standins.py). It fails on the GitHub runner now and then. The effect does reproduce: the saved .dry-run.json holds that line and no slide finding, while the same dry run here names the Body block fault.

## Root cause
Known: any failure of the options stage returns code 2, "says nothing about the post". Not known: why the contrast check fails on the runner. It may be the undrawn screen tile already described in the finding behind E-489, or the stand-in's colours.

## Recommendation
Apply dry-contrast.patch. When contrast is the only refusal, the options stage is run again, up to four times, each time with the next stand-in picture. A word fault or a crash ends it as before.

## Expected improvement
Not measured as a saving. It would let the dry run reach the slides in the 2 of 25 cases above. What that is worth depends on what the slides hold: nothing on evening-2026-12-24-v4, which has no open fault, and 21,836 tokens on the close.

## Risks
Up to about 50 seconds more on a post whose real words have too little contrast on every picture. The real cover is still checked after it is painted.

## Offline test results
Three unit tests on the actual saved lines pass. With the patch both posts finish the dry run with the same result as main. Because the fault does not occur here, the second attempt itself was never exercised on a real case.

## Related
E-505, E-489, E-293.
