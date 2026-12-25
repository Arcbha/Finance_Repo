---
id: A2-20261225-true-facts-about-a-sebi-rule-are-dropped-since-the-owner-of
title: True facts about a SEBI rule are dropped since the owner of a figure is read from one article's names
area: engine/fig_meaning.py
severity: P1
category: regression
main_commit: 43d4b52c
status: open
created: 2026-12-25T22:20:05+00:00
updated: 2026-12-25T22:20:05+00:00
revision: 1
---
## Problem
PR 693 (E-400) requires the sentence that prints a fact's first figure to be about whoever the fact opens with. A sentence that states a rule rarely repeats the regulator. It names "IPO", "SME", "QIP" or the news agency instead, and those now count as the owner. The fact is dropped as `no_match`.

- **Affected posts:** premarket-2026-12-22, premarket-2026-12-23-v9.
- **Affected modules:** `fig_meaning.Entities.owners`, used by `fig_meaning.backs` and `fact_pack.check`.
## Evidence
**Actual saved** facts and articles, 379 different facts. Four are accepted on 259bf3c8 with the abbreviation fix, and dropped on 43d4b52c. All four are true to their article:

- a monitoring agency was needed only for IPOs, QIPs or preferential issues over ₹100 crore (saved in two wordings)
- the minimum application for SME IPOs falls from ₹2 lakh to ₹1 lakh
- the minimum number of allottees in an SME IPO rises from 200 to 500

In the same comparison six facts that were refused are newly accepted. I did not check those six against their articles.
## Root cause
`owners` lets a sentence go on about the names before it only if it names nobody. Letters that the articles give to common words are already no owner in the fact and in `names`. Here they still are, and so is the source in "As per the ANI report".
## Reproduction
Run the new test in `test_owner_holes.py`: it fails on main.
## Recommendation
Apply `regulator-owner.patch`. In `owners`, letters that one of the post's articles gives to common words name nobody. Neither does the agency in "as per the X report". No ignore list is added.
## Expected improvement
**Measured:** all four facts are accepted again. None of the other 375 changes.
**Not measured:** how many live builds stop for this.
## Risks
A sentence about "the IPO" now goes on about the company or regulator just named. That is usually right and could be wrong in an article on several issuers. The learnings benchmarks show no such case: altered owners accepted stay at 5 of 98 and 87 of 907 (the latter from cases kept aside), and the count of true facts refused is the same.
## Offline test results
One new test, which fails on main and passes with the patch. Full suite on the engine files of 43d4b52c: 1,989 passed, 3 skipped. The network was blocked.
## Related
E-400, E-370, A2-20261225-the-figure-check-takes-a-nearby-capitalised-word-as-the-owne.
