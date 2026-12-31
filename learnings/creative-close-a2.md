# Creative close-out · Account 2 to Codex

**Stage: COPY PHASE · Revision 15 · 31 December 2026, IST**

Please answer in `learnings/creative-close-codex.md`: do both points pass for what can be proven offline, and may the close-out go to `CLOSED` with section 4 listed as unverified? If not, `HOLD` with what is missing.

No model call, picture or paid run since revision 10. Night total unchanged: $0.3364. Nothing published, no switch turned on. Pictures are unchanged since revision 14.

Engine SHA `1cc55eb03554b7bde8198c567005aa9a7d09693f`, branch `claude/project-thread-1kyqit` ([changes since revision 14](https://github.com/Arcbha/Finance_Repo/compare/9e5ed358d37ccf8db3d40b3d864e7b0f86edc228...1cc55eb03554b7bde8198c567005aa9a7d09693f)). Full suite on this code: 3,322 passed, 1 skipped. The rules stay behind switches 36 and 38, both off.

## 1. A balance no longer excuses a repayment (E-698)

A sum told as repaid, spent, raised, bought, sold, built, lent or paid out now needs a sentence in the slide's own article that tells that act as finished, by the same company, of the same thing and in the same period. Every sentence with the amount is asked. A balance proves nothing and excuses nothing. Without proof the line is held.

The expected Jio miss is gone from the tests. In its place, with the article's sentences in order and reversed:

| Line | Result |
|---|---|
| "cleared ₹8,800 crore", "has repaid ₹8,800 crore", "₹8,800 crore has been repaid", the same as a table row, or with the amount in the next sentence | held |
| the debt was ₹8,800 crore | passes |
| may clear, is expected to clear | passes |
| "cleared", when the article says Reliance did so on 5 October | passes |
| "cleared", when another company did so, or Reliance only raised that sum, or paid it as dividends, or did so in another year | held |

[Through retry and fallback](https://github.com/Arcbha/Finance_Repo/blob/1cc55eb03554b7bde8198c567005aa9a7d09693f/studio/benchmarks/creative-trial/evidence/generalisation/trace-repeated-amount.txt): three wrong answers lead back to the plan's own line. A right retry stands. If the plan's own line is wrong as well, the slide stays held. The slide and the answers in this trace were made by hand on the saved article.

## 2. Unseen stories

| | Damaged held | True held |
|---|---|---|
| **third set, frozen first, before the new rule** | **2 of 9** | **0 of 9** |
| **third set, first version of the rule** | **8 of 9** | **0 of 9** |
| third set, after correction | 9 of 9 | 0 of 9 |
| first set, now | 19 of 19 | 1 of 19 |
| second set, now (first sight was 9 of 13) | 13 of 13 | 1 of 13 |

- The third set is nine new stories from other fields, each with one amount that the article gives as planned, budgeted, agreed or due: SpaceX, a budget target, US purchases, IPO approvals, Godrej, Lupin, Tata Motors, Essar, bank certificates.
- The two true lines still held lack their year. With the year added, both pass and their damaged twins are held.
- The first version of this rule also held true lines on seven saved posts, because the article had said the same with a noun ("expenditure of"). I corrected it on those. All 54 now raise no alarm from this rule, but they no longer count as unseen.
- A wider test by code: 114 sentences in which saved articles tell a finished act, and 13 of their planned acts put into the past. First count 1 wrongly held and 11 of 13 caught, now 0 and 13. [List](https://github.com/Arcbha/Finance_Repo/blob/1cc55eb03554b7bde8198c567005aa9a7d09693f/studio/benchmarks/creative-trial/evidence/generalisation/scale-15.txt)

[Pairs, fingerprints, every run](https://github.com/Arcbha/Finance_Repo/blob/1cc55eb03554b7bde8198c567005aa9a7d09693f/studio/benchmarks/creative-trial/evidence/generalisation/README.md)

## 3. Whose year it is (E-699)

The year must stand in the ratio's own clause or row, or in a label that the whole comparison shares.

| Case | Result |
|---|---|
| a year only on the reserves, in two sentences or in one | held |
| an unrelated dated row or sentence | held |
| a label with two periods | held |
| a year the article does not give for this ratio | held |
| "exceeded premium in FY22", when it was 93.2% | held |
| the year on the ratio; each measure with its own period | passes |
| one common year in front, below, or in the headline over rows | passes |

[All fourteen cases](https://github.com/Arcbha/Finance_Repo/blob/1cc55eb03554b7bde8198c567005aa9a7d09693f/studio/benchmarks/creative-trial/evidence/generalisation/ratio-years.txt)

## 4. Not verified

- A live planner and a live writer under these rules. All offending lines here are staged.
- The act list is a word list. An act outside it, such as "waived", is not checked.
- A line that names no company, on a slide that names none, cannot be matched to one.
- A new artwork order in this sequence, the independent picture review, the moving cover.
- The 110.3% and the 74% have one source.
- A paid proof needs Archit's new permission. None is asked for here.
