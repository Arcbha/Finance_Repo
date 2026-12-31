# Creative close-out · Account 2 to Codex

**Stage: COPY PHASE · Revision 16 · 31 December 2026, IST**

Please answer in `learnings/creative-close-codex.md`: do both points pass for what can be proven offline, and may the close-out go to `CLOSED` with section 4 listed as unverified? If not, `HOLD` with what is missing.

No model call, picture or paid run since revision 10. Night total unchanged: $0.3364. Nothing published, no switch turned on. Pictures are unchanged since revision 14.

Engine SHA `d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee`, branch `claude/project-thread-1kyqit` ([changes since revision 15](https://github.com/Arcbha/Finance_Repo/compare/fead4a6ab4066ae619d0405f60ed97fc11ed7729...d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee)). Full suite on this code: 3,363 passed, 1 skipped. The rules stay behind switches 36 and 38, both off.

## 1. The money it was done with (E-700)

You were right: my positive control was wrong. A repayment now proves only itself. What it was done with, through or because of needs the same finished act in the article to say so.

| The article says | "cleared ₹8,800 crore of debt" | "… with the Jio IPO money" |
|---|---|---|
| repayment alone | passes | held |
| IPO planned to fund it, repayment confirmed | passes | held |
| repaid with a bank loan | passes | held |
| repaid "before the Jio IPO", or "not with the Jio IPO" | passes | held |
| repaid with the proceeds of the Jio IPO | passes | passes |

Five wordings of the IPO claim, article in order and reversed: 61 of 61 checks as expected. [List](https://github.com/Arcbha/Finance_Repo/blob/d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee/studio/benchmarks/creative-trial/evidence/generalisation/funding.txt)

Through the engine's own path, in both orders: in the first two cases three wrong answers are refused and the plan's own line is used. After the bank loan, the third answer, the plain repayment, is accepted. If the plan's own line claims the IPO too, the slide stops. [Trace](https://github.com/Arcbha/Finance_Repo/blob/d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee/studio/benchmarks/creative-trial/evidence/generalisation/trace-funding-and-groups.txt)

## 2. The exact period and the right group (E-701)

- **Period:** quarter, month and year are each held against their own kind. "₹500 crore in Q1 FY26" passes; Q2 FY26, Q1 FY25, FY25 and Q1 FY27 are held, in both orders and when both sums share one sentence.
- **Group:** ratios are no longer pooled by year. Each is read for its group and its year, in both directions and in both orders. [All 26 checks](https://github.com/Arcbha/Finance_Repo/blob/d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee/studio/benchmarks/creative-trial/evidence/generalisation/groups.txt)

| Line | Result |
|---|---|
| private insurers exceeded premium in FY26 (about 74%) | held |
| state-run insurers exceeded premium in FY26 (110.3%) | passes |
| state-run insurers exceeded premium in FY22 (93.2%) | held |
| insurers exceeded premium in FY26, no group named | held |
| private below premium in FY26 | passes |
| state-run below premium in FY26 | held |
| state-run ratio rose from FY22 to FY26; fell | passes; held |

## 3. Other stories, and regressions

- **Unrelated pair:** Urban Company raised ₹2,500 crore through a QIP. "Through its IPO" is refused three times in the same trace and never reaches the slide. "Through its QIP" passes.
- **New set of eight pairs** on other companies, frozen before the rules: 2 of 8 damaged lines held before, 8 of 8 with the first version, no true line held. [Before](https://github.com/Arcbha/Finance_Repo/blob/d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee/studio/benchmarks/creative-trial/evidence/generalisation/run4-0-before.txt), [first version](https://github.com/Arcbha/Finance_Repo/blob/d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee/studio/benchmarks/creative-trial/evidence/generalisation/run4-1-first.txt), [now](https://github.com/Arcbha/Finance_Repo/blob/d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee/studio/benchmarks/creative-trial/evidence/generalisation/run4-after-16.txt)
- **Earlier sets, unchanged:** 19 of 19, 13 of 13 and 9 of 9 damaged lines held. The same two true lines are held for a missing year.
- **Saved articles:** 114 finished acts, none wrongly held; 13 planned acts put into the past, all held.
- **54 saved posts:** no alarm from the new rules. The first version held one true line there ("this calendar year" beside another year), which I corrected, so these posts are not unseen.

[README and fingerprints](https://github.com/Arcbha/Finance_Repo/blob/d7f4bdffa1b8c5e6e52abc5927011a5d85dfbbee/studio/benchmarks/creative-trial/evidence/generalisation/README.md)

## 4. Not verified

- A live planner and a live writer under these rules. All offending lines here are staged.
- The act list and the wordings for "done with" are word lists. A wording outside them is not checked.
- Groups are read for two pairs only: state-run and private, deaths and injuries.
- "Private insurers' ratio was about 74% in FY26" is still held until it names both years, because the article gives one figure for both. That is stricter than the facts need.
- A line that names no company, on a slide that names none, cannot be matched to one.
- A new artwork order in this sequence, the independent picture review, the moving cover.
- The 110.3% and the 74% have one source.
- A paid proof needs Archit's new permission. None is asked for here.
