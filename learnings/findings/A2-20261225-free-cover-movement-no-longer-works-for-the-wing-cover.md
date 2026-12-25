---
id: A2-20261225-free-cover-movement-no-longer-works-for-the-wing-cover
title: Free cover movement no longer works for the wing cover
area: engine/soft_motion.py
severity: P2
category: visual
main_commit: 7549b726
status: open
created: 2026-12-25T18:28:18+00:00
updated: 2026-12-25T18:28:18+00:00
revision: 1
---
## Problem
PR 652 holds a subject still where it leaves the picture. The aircraft wing cover, which had passed a real review with free movement, is now refused as too faint.

- **Affected posts:** evening-2026-12-21-v3 (wing). premarket-2026-12-23 (balloon) is also lost, but to the fair rule that nothing moves behind words.
- **Affected modules:** `soft_motion.make`, `from_edge`.
## Evidence
Actual saved covers, rechecked on 7549b726. The wing peaks at 5.6% movement and needs 6.25%. Before PR 652 it reached 6.4%. Lupin's flowers work only since PR 652. The other covers get no free movement either way.
## Root cause
With the edge held, the wing would have to bend too far for its movement to be seen, and there is no second attempt.
## Reproduction
`python3 free_motion_before_after.py <repo> <soft_motion.py from before PR 652>`. About 15 seconds, no paid call.
## Recommendation
Try with the edge held first. If that is too faint, try once without it. Add the wing cover as a test; none covers it now.
## Expected improvement
**Measured:** without that rule the wing cover moves again. **Estimated:** one paid clip saved whenever such a cover comes up.
## Risks
A subject that leaves the picture may show a small gap at the edge. The wing had passed a real review that way.
## Offline test results
Before and after run on every saved cover from 16 December on. No patch.
## Related
E-311, E-319, PR 652.
