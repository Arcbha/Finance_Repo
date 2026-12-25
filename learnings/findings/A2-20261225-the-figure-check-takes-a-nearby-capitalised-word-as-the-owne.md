---
id: A2-20261225-the-figure-check-takes-a-nearby-capitalised-word-as-the-owne
title: The figure check takes a nearby capitalised word as the owner
area: engine/fig_meaning.py
severity: P1
category: reliability and financial accuracy
main_commit: 288d2650
status: open
created: 2026-12-25T18:04:38+00:00
updated: 2026-12-25T18:04:38+00:00
revision: 1
---
## Problem
`fig_meaning` decides whose figure it is from nearby capitalised words. This fails in both directions: true facts are dropped, and some facts given to the wrong owner pass.

- **Affected posts (true facts refused):** evening-2026-12-21-v3 F03; midday-2026-12-19-v2 F08; postmarket-2026-12-16-v2 F07, F08, F09, F19, F20, F21; premarket-2026-12-18-v2 F10; premarket-2026-12-24 F11, F14; others are listed by the benchmark.
- **Affected modules:** `fig_meaning.names`, `named_clauses`, `match`; `fact_pack.check`.
## Evidence
**Actual saved inputs.** 191 saved facts in 16 posts were rechecked against their own saved articles. 13 are refused although one cited article prints every figure in them.

| Fact | Word taken as the owner |
|---|---|
| Indian Railways freight loading (F07) | "April-November" |
| Shukra Medtech (F19) | "Further" |
| Bajaj Healthcare profit after tax (F21) | "Profit" |

**Altered inputs (synthetic change to actual facts).** The opening name of accepted facts was replaced by another name from the same article. 18 of 88 altered facts were still accepted. 4 of those are the same owner or neutral ("Reserve Bank" for "RBI"), so 14 are wrong. Examples: Honasa Consumer's ₹73.24 crore profit accepted for "The Derma Co"; Belrise's ₹900 crore purchase accepted for "Gaurav Sharma". I have not seen a wrong owner in a saved post.
## Root cause
A capital letter is treated as a name. The check has no list of the entities in the article, and it does not know which one is the subject of the clause.
## Reproduction
From the repository root run `python3 true_facts_refused.py` and `python3 altered_owner.py` (both in the benchmarks folder). No paid call.
## Recommendation
Build one list of entities per article once (companies, indices, countries, regulators, with their short names), and use it for owner matching. A word outside the list can neither own a figure nor clear one. If a clause names no entity, use the article's subject. Accept a change only if both benchmarks improve or hold.

**Do not just add words to the ignore list.** I tried this with 4,045 ordinary words taken from the saved articles. It recovered 2 true facts and let 14 new altered ones through, so I do not propose it and attach no patch.
## Expected improvement
Target: refusals from 13 of 191 to 5 or fewer, and wrong owners from 14 of 88 to 5 or fewer. These are targets, not measurements. Fewer dropped facts should also mean fewer stops for "not enough facts"; token saving not measured.
## Risks
A company missing from the list would be refused, so an unknown name must fall back to today's behaviour. Subsidiaries and parents need separate entries.
## Offline test results
Benchmarks run on the PR 677 branch (head 1597635d). The refusal count is the same 13 on main 288d2650. No fix tested successfully yet.
## Related
E-220, E-236, E-237, E-262, E-322, E-370.
