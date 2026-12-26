---
id: A2-20261226-one-undrawn-screen-tile-can-stop-a-good-cover-after-its-pict
title: One undrawn screen tile can stop a good cover after its pictures are paid for
area: engine/poster.py (shoot), engine/editorial.py (inspect_cover)
severity: P1
category: reliability
main_commit: 89bb182b
status: open
created: 2026-12-26T04:10:45+00:00
updated: 2026-12-26T04:10:45+00:00
revision: 1
---
## Problem
The rupee post (evening-2026-12-24-v4) stopped at its cover options at 09:12 IST on 26 December: "cover option c · local contrast below 4.5:1 on ‘Cheaper crude did not’". The words read about 7:1 or better. The refused option was not even the chosen one.

- **Affected post:** evening-2026-12-24-v4, after a creative call of 21,596 tokens and two bought pictures ($0.048).
- **Affected modules:** `poster.shoot` and `editorial.inspect_cover`, used by the options step and the final cover.
## Evidence
Actual saved cover page and picture, real check, real browser. 110 repeated looks, six at a time: none refused. No word reads below the limit anywhere on that line; 96% of the ground under "not" gives 6.6:1 or more.

Simulated: I left one 256-pixel tile of the first picture without its words, for the 11 tile places down to the fourth row. Only the tile at x 512, y 768 gives exactly the production message, this one line and no other.
## Root cause
Inferred, not observed on the GitHub machine: the check compares the first picture of the page with three later ones. If one tile of the first picture is taken before it is drawn, its words are missing there and read as no contrast. The check takes one look and stops the build.
## Reproduction
`undrawn_tile.py` (attached) with the post's poster folder. The production failure itself does not come back on the saved files, which is the point.
## Recommendation
Patch attached: when the check finds something, wait 0.4 seconds, take the picture again and judge that one. A real fault is there both times. It costs nothing on a clean cover. Queue the rupee post again as it is: its cover needs no change.
## Expected improvement
Measured: the saved cover passes. Estimate: a build that stops here has already spent about 21,600 tokens and two pictures; those are kept only if the next attempt reuses them.
## Risks
About one second more for a cover that is really at fault. A tile missing twice would still stop the build.
## Offline test results
Three new browser tests (synthetic page): undrawn tile passes on the second look, a clean cover is looked at once, a real fault is still refused. Two fail before the patch, all pass after. The 24 test files that touch covers: 264 passed, 2 failed; both fail in my copy without the patch too.
## Related
The date label of premarket-2026-12-23 failed the same check on 23 December and passed at the second look; E-155 put that down to 4.6:1 contrast. Not re-tested here.
