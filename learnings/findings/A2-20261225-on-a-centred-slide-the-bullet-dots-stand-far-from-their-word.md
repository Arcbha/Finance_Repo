---
id: A2-20261225-on-a-centred-slide-the-bullet-dots-stand-far-from-their-word
title: On a centred slide the bullet dots stand far from their words
area: engine/compose.py
severity: P2
category: visual
main_commit: 7d4a8fda
status: open
created: 2026-12-25T20:01:04+00:00
updated: 2026-12-25T20:01:04+00:00
revision: 1
---
## Problem
On a "centered-poster" slide the dots stay at the left edge while each line is centred. The words float in the middle, 200 to 260 pixels from their dot, and each line starts at a different place.

- **Affected posts:** evening-2026-12-21-v5 slide 4. The same block and layout stand in the last slides of postmarket-2026-12-15, -16 and -17, which I did not render.
- **Affected modules:** the centred styles in `compose.py`.
## Evidence
The actual exported slide 04.png of evening-2026-12-21-v5. The paid review passed it without a word, so no gate and no reader catches this today.
## Root cause
`.cz-text.center` centres everything inside. The dots and numbers are placed from the left. Only the dek and paragraphs have a rule of their own.
## Reproduction
`python3 engine/compose.py evening-2026-12-21-v5 --slides 4`, before and after. No paid call.
## Recommendation
Apply `10-bullets-left.diff`, one line: bullets and numbered lists are set from the left on a centred slide. The heading and dek stay centred.
## Expected improvement
**Measured, offline:** on the same saved slide each line now starts 20 pixels after its dot, at one edge. Nothing else on the slide moves. No token change.
## Risks
A centred heading over a left-set list is a taste choice. The other answer is not to pair this layout with lists.
## Offline test results
One new test; the compose, grammar and spacing tests pass. The slide was rendered with the patch and looked at. The full suite was not run for this line of style.
## Related
None found.
