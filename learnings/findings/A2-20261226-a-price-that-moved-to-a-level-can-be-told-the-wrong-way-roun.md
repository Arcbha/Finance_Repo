---
id: A2-20261226-a-price-that-moved-to-a-level-can-be-told-the-wrong-way-roun
title: A price that moved "to" a level can be told the wrong way round
area: engine/clause_check.py (ways)
severity: P0
category: financial-accuracy
main_commit: 040b018b2d363b4dc52dd50080c5e3a8edbb9bc7
status: open
created: 2026-12-26T10:31:17+00:00
updated: 2026-12-26T10:31:17+00:00
revision: 1
---
## Problem
The new direction check (E-522) skips every direction word followed by "to". "Rupee rises to 92.41" passes where the fact says it fell to 92.41. This is the commonest sentence in a market post. No saved post has the fault; the check would not stop one.

- **Affected posts:** none printed.
- **Affected modules:** `clause_check.ways`, so `claims.slide`.
## Evidence
Actual facts with one direction word of the slide turned (made-up wrong lines):
- "Spot gold drops to $3,706.70" · fact: up 1.3% to $3,706.70.
- "February gold fell 1.61% to ₹1,26,400" · fact: jumped ₹1,997, or 1.61%, to ₹1,26,400.
- "Rupee rises to 92.41 per US dollar early" · fact: fell 28 paise to 92.41.
All three pass on this main commit.
## Reproduction
`clause_check.opposite(line, [fact])` for the three pairs; they are in the attached test.
## Root cause
The word pattern ends with "not followed by to", meant for "up to 50". It also removes "fell to" and "rose to". Second, the comma before "or 1.61%" cuts the figure away from its verb.
## Recommendation
Apply moved-to-a-level.patch: only "up to", "down to", "higher to" and "lower to" are skipped, and ", or 1.61%," stays in its clause.
## Expected improvement
Measured on the altered lines of 35 saved posts: 99 of 224 turned lines are refused, against 96. The three gained are the ones above. No token saving is claimed.
## Risks
None of 2,345 true saved lines (finished, older and draft slides) is refused, before or after. A new kind of true line could still be.
## Offline test results
Five new cases; the wrong ones fail on this main commit and pass with the patch. 418 related tests pass; 3 cover tests fail with and without the patch in my copy, which has no font files.
## Related
E-522, A2-20261226-a-changed-direction-and-a-possibility-told-as-certain-pass-t
