---
id: A2-20261225-a-promise-that-begins-with-will-still-passes
title: A promise that begins with will still passes
area: engine/claims.py
severity: P2
category: financial accuracy
main_commit: 7549b726
status: open
created: 2026-12-25T18:28:11+00:00
updated: 2026-12-25T18:28:11+00:00
revision: 1
---
## Problem
"Brazilian customers will still get every Lupin medicine" passes, although the article promises access only to select medicines. Since PR 650, "will still" does not count as a promise.

- **Affected posts:** none printed it. Found while checking PR 650 on the midday-2026-12-20-v2 story.
- **Affected modules:** `claims.PROMISE`, `claims.stronger`.
## Evidence
Actual saved article, synthetic lines. All three passed before: "Brazilian customers will still get every Lupin medicine", "All Lupin medicines will still be sold in Brazil", "Patients will still pay the same price".
## Root cause
"Will still" was dropped as a whole because it also refused true lines such as "will still be served through a local company".
## Reproduction
Copy `test_a2_still_promises.py` to `engine/` and run it with pytest. Three of five cases fail on main.
## Recommendation
Count "will still" as a promise only before what a customer gets: get, receive, have, pay, buy, be able, be sold, be available. The patch changes one line.
## Expected improvement
The three false promises are refused. No token saving claimed.
## Risks
Low. Read over the 333 slide fields of saved posts that have articles, the check refuses none. "The sale will still need approval" and "can still get some medicines" pass.
## Offline test results
3 of 5 cases fail before, all 5 pass after. Full suite result as in "A right figure with one wrong word beside it passes".
## Related
PR 650, E-318. "A regulator approval is reworded to saw" is another effect of the same PR.
