---
id: A1-20261226-two-growth-rates-for-one-subject-on-different-slides-with-an
title: Two growth rates for one subject on different slides, with another date or scope, reach the paid review
area: engine/fact_pack.py, engine/clear_copy.py (plan and slide words)
severity: P1
main_commit: 58953f87fb68fed54f8f362b368a8d00a5e0b9b8
status: open
created: 2026-12-26T23:36:34+00:00
---
## Problem
A post can print two growth rates for what a reader takes as one subject, on different slides, although they have different dates or count different loans. Nothing free notices it before the paid review.

## Context
evening-2026-12-26-v2 (gold loans), seventh try, ended needs-repair at reader 3. The cover says growth slowed from 101% in March to about 67% in October. Slide 2 says the portfolio grew 61% from a year ago (September quarter). The reader could not tell whether these are two measures or whether growth rose. The full review had read this post several times before anyone named it, so each of those looks was paid for with the fault in place. The post itself is being corrected here (slide 2 gets the size of the market instead); please do not change it.

## Acceptance
- A free check at the plan stage, or at the latest on the slide words, names the pair: both slides, both figures, and what differs (date, period, whose figure, what is counted).
- It says how to resolve it: drop one, or print on both what each counts. Two rates whose lines already say their different period and scope in plain words pass.
- A rise of one thing and a fall of another, a level and its change, a price move and a profit growth, and two named companies side by side do not count as a clash.
- Measured on the saved posts: how many it names, how many of those a paid reader asked about, and how many are false alarms. Include posts that were certified: it should name none of their slides, or the report explains why.
- A regression test from the gold loan slides as they were in commit 5c8b93dd.

## Limits
Offline only, no model calls and no paid builds. Start as advice in the plan or a repair hint, not a new blocking gate, unless the measurement shows no false alarm. Compare first with the checks on main that already hold owner, period and measure together, and extend one of them rather than add a module.
