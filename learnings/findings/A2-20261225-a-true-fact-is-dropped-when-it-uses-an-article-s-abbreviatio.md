---
id: A2-20261225-a-true-fact-is-dropped-when-it-uses-an-article-s-abbreviatio
title: A true fact is dropped when it uses an article's abbreviation such as NBFCs
area: engine/fig_meaning.py
severity: P1
category: reliability
main_commit: 293c579d
status: open
created: 2026-12-25T19:23:40+00:00
updated: 2026-12-25T19:23:40+00:00
revision: 1
---
## Problem
E-370 stopped the figure check from reading a bracketed abbreviation of common words, such as "variable-rate repo (VRR)", as a company. It did so on the article's side only. A fact that uses the bare letters still has an owner called NBFC or QIP, and the article no longer has one. When the article also says who reports the figure ("investment firm JPMorgan has warned"), the letters are the fact's only owner and the fact is dropped as `no_match`.

- **Affected posts:** midday-2026-12-17-v2, premarket-2026-12-22.
- **Affected modules:** `fig_meaning.backs`, called by `fact_pack.check`.
## Evidence
**Inputs:** actual saved facts and articles of every post on main and of 90 failed builds. Nothing synthetic.

- "JPMorgan expects gold AUM growth across the NBFCs under its coverage to moderate to 3% quarter-on-quarter in Q3 FY27, compared with 10% …" repeats the article. The only change is that "non-banking financial companies (NBFCs)" became "NBFCs". It is dropped.
- Sebi's rule on a monitoring agency for IPOs, QIPs or preferential issues over ₹100 crore was accepted when its two builds ran. It is dropped now.
- Usable facts of midday-2026-12-17-v2 fell from 4 to 3 since this morning.
## Root cause
`own_short_form` works on "words (LETTERS)". A fact seldom repeats the bracket.
## Reproduction
Run the new test in `test_fig_meaning.py` on main: its first line fails. `compare_facts.py` compares every saved fact with and without the change.
## Recommendation
Apply `article-letters.patch`. In `backs`, letters that this article gives to common words name nobody in the fact either. Measures (AUM, PAT) and known names (RBI, FPI) keep today's reading. Nothing is added to an ignore list: the article decides.
## Expected improvement
**Measured:** of 3,569 pairs of a saved fact and an article, 4 change, all from refused to accepted, and all 4 are true to the article. They are two facts, each saved in two wordings. No pair is newly refused. midday-2026-12-17-v2 is back to 4 usable facts.
**Not measured:** how many live builds stop for this.
## Risks
A fact whose only owner is such an abbreviation now passes on its figures alone, as "banks" or "lenders" already do.
## Offline test results
`test_fig_meaning.py` with one new test: 19 passed. The full suite with this patch on the engine files of main 293c579d: 1,824 passed, 3 skipped. The network was blocked. The patch also applies to PRs 683 and 688 as they stood at 00:55 IST on 26 December.
## Related
E-370. A2-20261225-the-figure-check-takes-a-nearby-capitalised-word-as-the-owne: its patch `4-figure-owner.diff` does not cure this case. It applies on top of this one, and midday-2026-12-17-v2 keeps the recovered fact with both. The full suite was not run with both.
