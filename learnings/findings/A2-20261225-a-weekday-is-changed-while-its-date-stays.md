---
id: A2-20261225-a-weekday-is-changed-while-its-date-stays
title: A weekday is changed while its date stays
area: engine/fact_pack.py
severity: P1
category: financial accuracy
main_commit: e9aec78e
status: open
created: 2026-12-25T19:03:10+00:00
updated: 2026-12-25T19:03:10+00:00
revision: 1
related: A2-20261225-a-correct-weekday-or-date-is-changed-to-another-trading-day
---
## Problem
When a price is put on a day the market was shut, `session_day` corrects the day. If the date is written month first, it changes the weekday and leaves the date. The fact then prints a day that never existed.

- **Affected posts:** none known. The saved articles write a weekday followed by a month-first date 51 times, so the form is common in our sources.
- **Affected modules:** `fact_pack.TRADE_DAY`, `fact_pack.session_day`.
## Evidence
Synthetic lines, real calendar (25 December 2026 is a market holiday). Article published on Thursday 24 December.

| Fact | Today | With the patch |
|---|---|---|
| The rupee closed at 92.93 on Friday, December 25. | … on Thursday, December 25. | … on Thursday, December 24. |
| The Nifty fell 0.4% on Sunday, December 20, 2026. | … on Friday, December 20, 2026. | … on Friday, December 18, 2026. |

The same facts written "Friday, 25 December" are handled correctly today. In 297 actual article sentences and 191 actual saved facts nothing changes, before or after.
## Root cause
The pattern reads "Friday, 25 December" as one day, but "Friday, December 25" as a weekday alone.
## Reproduction
Copy `test_a2_month_first_day.py` to `engine/` and run it with pytest. Three of five cases fail on main. No paid call.
## Recommendation
Read both orders as one day and write the answer in the order the fact used. The patch does this.
## Expected improvement
No half-changed day. No token saving claimed.
## Risks
A date the article itself prints on a closed day is now held for that reason, as the day-first form already is. A thin story could lose that fact.
## Offline test results
Three of five new cases fail before, all pass after. The fact and session-day test files pass (104 tests, with my earlier weekday cases). The full suite was not run for this patch.
## Related
The verified finding on correct weekdays and dates, PR 682, E-324, E-366.
