---
id: A2-20261225-a-regulator-approval-is-reworded-to-saw
title: A regulator approval is reworded to saw
area: engine/claims.py
severity: P0
category: financial accuracy
main_commit: 288d2650
status: open
created: 2026-12-25T17:58:35+00:00
updated: 2026-12-25T17:58:35+00:00
revision: 1
---
## Problem
Articles write "SEBI approved". Slides write "the regulator approved". `claims.decided` looks for the word "regulator" in the article, does not find it, and `claims.settle` swaps the verb. The slide then says the regulator "saw" the IPO, which removes the news and is false.

- **Affected posts:** none printed so far. Any story that turns on a SEBI, CCI or RBI approval can meet it.
- **Affected modules:** `claims.decided`, `claims.settle`.
## Evidence
**Synthetic inputs only.** The article reads "SEBI approved the ₹720 crore IPO of Baanganga Gold on Thursday."

| True slide line | Printed |
|---|---|
| The regulator approved the ₹720 crore IPO. | The regulator saw the ₹720 crore IPO. |
| The market regulator has approved the IPO, so shares can be sold. | The market regulator has saw the IPO, so shares can be sold. |

I have not seen this in a saved post.
## Root cause
The group word is matched literally, and one verb swap is used for every group and tense.
## Reproduction
Copy the test into `engine/` and run `python3 -m pytest engine/test_a2_regulator.py`. Both tests fail on main and with PR 677. No paid call.
## Recommendation
Treat SEBI, CCI, RBI and the other named bodies as "regulator" when reading the article. Never swap a regulator's verb, or any verb after "has", "have" or "will": an unsupported approval is refused and goes to the existing repair. The patch does this and applies on top of PR 677.
## Expected improvement
No approval turned into "saw". No token saving claimed.
## Risks
If the article names two regulators, the check does not tell which one approved. It did not before either.
## Offline test results
Both new tests fail before and pass after. The related test files pass (216 tests, on main).
Full engine suite on the PR 677 branch with all three urgent patches of tonight applied: 1,693 passed, 3 skipped, 0 failed.
## Related
E-318, E-326, PR 650, PR 657. The false refusals I reported for the same function were cleared by PR 657.
