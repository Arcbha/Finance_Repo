---
id: A2-20261225-a-correct-weekday-or-date-is-changed-to-another-trading-day
title: A correct weekday or date is changed to another trading day
area: engine/fact_pack.py
severity: P0
category: financial accuracy
main_commit: 288d2650
status: open
created: 2026-12-25T17:58:31+00:00
updated: 2026-12-25T17:58:31+00:00
revision: 1
---
## Problem
`fact_pack.session_day` treats any weekday near a word like "rose" or "gained" and a "₹" sign as a trading day. It then moves true dates of announcements, approvals and overseas trading to the last Indian session, with no warning.

- **Affected posts:** none printed so far. Any weekend announcement can meet it, so weekend posts and Monday's pre-market post are most exposed.
- **Affected modules:** `fact_pack.session_day`, called from `fact_pack.check`.
## Evidence
**Actual saved input**

- A saved Mint article of 21 December says "Wall Street futures opened largely flat on Sunday evening, December 20". The function makes it "Friday evening, December 20". US futures do open on Sunday evening.
- Across 203 saved articles it changes 3 of 4,697 sentences: 1 correctly, and this line twice. So it is rare in what is saved, but few saved articles are weekend announcements.

**Synthetic inputs**

| True in the article | After the function |
|---|---|
| Lupin said on Saturday that its quarterly profit rose 12% to ₹500 crore | said on Friday |
| The government said on Saturday that GST collections rose 8% to ₹1.9 lakh crore | said on Friday |
| The company gained approval on Sunday for a ₹200 crore plant | on Friday |
| The rupee closed at 92.28 on Friday, 18 December 2026 (article of 24 December: "last Friday") | on Thursday, 24 December 2026 |
| Dubai's stock market rose 1% on Sunday | held as "the market did not trade that day" |
## Root cause
"₹" alone counts as a market, and a day beside "said" or "approval" counts as the day of a price.
## Reproduction
Copy the test into `engine/` and run `python3 -m pytest engine/test_a2_session_day.py`. Six of eight cases fail on main and with PR 677. No paid call.
## Recommendation
- Require a traded thing (rupee, Nifty, shares, gold), not only "₹".
- Leave a day that follows "said", "announced", "approved" or "filed".
- Leave futures, crypto, Gulf markets and retail gold prices, which trade on other days.
- When the article says "last Friday", keep that Friday.

The holiday correction it was built for stays. The patch does this and applies on top of PR 677.
## Expected improvement
No true date changed in the cases above. No token saving claimed.
## Risks
A wrong close on a holiday could slip through if it is written as "said on Friday that the rupee closed". The existing `test_session_day.py` cases still pass.
## Offline test results
6 of 8 new cases fail before, all 8 pass after. Related files pass (30 tests).
Full engine suite on the PR 677 branch with all three urgent patches of tonight applied: 1,693 passed, 3 skipped, 0 failed.
## Related
E-324 and PR 645, which added the function.
