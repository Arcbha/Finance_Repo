---
id: A2-20261226-the-transline-cover-says-the-company-brings-shares-though-on
title: The Transline cover says the company brings shares, though only owners sell
area: studio/carousels/midday-2026-12-26-v5
severity: P1
category: financial-accuracy
main_commit: ad6eb8c49cc41298870f62f57aa59d4c780345df
status: open
created: 2026-12-26T11:18:24+00:00
updated: 2026-12-26T11:36:46+00:00
revision: 2
---
## Problem
midday-2026-12-26-v5 stopped at its cover in the second attempt (16:41 IST). Three saved lines should be put right in the next attempt, before it is called ready.
1. The cover's second line says "shares that the company is bringing". Transline's issue consists only of existing owners selling, so the company brings no new shares and gets no money.
2. Slide 7 says "before December 30". The issue closes on that day, so it is "by December 30".
3. Slide 6's second row, "Shares already owned", has no amount beside a first row with ₹420.79 crore. The heading does give it: ₹593.71 crore.

- **Affected posts:** midday-2026-12-26-v5.
- **Affected modules:** none named; no code check compares who sells with the cover's words.

## Evidence
Actual saved slides and facts of the first attempt, read side by side on 26 December. They stood unchanged after the second attempt.

## Reproduction
Read slides 1, 6 and 7 of the post beside its facts.md.

## Root cause
Who sells the shares is stated in the fact and lost when the cover line is shortened. The free checks compare figures, days and direction, not the seller.

## Recommendation
Check these three lines in the finished post. If the cover line still stands, send it to repair. No patch is proposed: one saved case is too few for a rule.

## Expected improvement
One factual fault less in this post. No saving claimed.

## Risks
None; these are wording changes that the facts support.

## Offline test results
None; a reading of saved files. No paid call was made.

## Related
None.
