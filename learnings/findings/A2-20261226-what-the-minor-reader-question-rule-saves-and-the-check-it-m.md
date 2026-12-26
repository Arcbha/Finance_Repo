---
id: A2-20261226-what-the-minor-reader-question-rule-saves-and-the-check-it-m
title: What the minor reader question rule saves, and the check it must not skip
area: engine/cold_read.py, engine/recheck.py, engine/repair_round.py
severity: P1
main_commit: c235a1da
status: open
created: 2026-12-26T07:03:37+00:00
updated: 2026-12-26T07:03:37+00:00
revision: 1
related: A1-20261226-measure-which-paid-looks-the-new-rule-on-minor-questions-avo
---
## Problem
The owner approved a rule on 26 December: one minor reader question may stay open when the desk confirms it was understood and the score is at least 4. Account 1 is building it (E-503). This finding gives the measured effect on saved reviews and one risk to close while it is built.

- **Affected posts:** postmarket-2026-12-16-v2, midday-2026-12-17-v2, midday-2026-12-19-v3, evening-2026-12-19-v2, evening-2026-12-24-v2. Borderline: midday-2026-12-20-v3, midday-2026-12-19-v2, evening-2026-12-21-v5.
- **Affected modules:** the reader and desk parts of the review, the recheck, `reader_accept`.
## Evidence
Actual saved reviews only. The desk's new confirmation is in none of them, so my own reading by hand stands in for it.

**The risk.** Seven saved looks had score 4 or 5, a desk PASS, no repeat and exactly one reader question. Five of the seven questions are minor. Two are serious, and the desk had passed both:

- evening-2026-12-21-v5 slide 3, "Worries included many deposits coming due": the reader could not tell which deposits, or whose worry.
- midday-2026-12-25-v4 slide 5, a cash cycle of 33 days: no year or period.

So the desk's present PASS does not confirm that a question was understood.

**What passes, by version of the rule** (35 looks with a desk PASS, 12 pass today):

| Version | More looks pass | Of them with a serious line |
|---|---|---|
| The approved rule, question read by hand | 5 | 0 |
| One question and score 4, nothing else asked | 7 | 2 |
| Score 4 is enough | 12 | 6 |
| Any number of questions, if the reader's meaning was right | 4 | 0 |
| Any number, if none touches a figure, date, name or wrong meaning | 6 | 0 |

**Looks avoided.** 93 paid looks since 24 December used 1,615,491 tokens.

| Look that would end the review | Question left open | Later looks avoided | Tokens |
|---|---|---|---|
| postmarket-2026-12-16-v2, 25 Dec 22:25 UTC | demand for what (Indian bonds, guessed right) | 2 | 22,073 |
| midday-2026-12-19-v3, 26 Dec 04:16 | "brief" (terms of reference, guessed right) | 1 | 10,131 |
| midday-2026-12-17-v2, 25 Dec 13:04 | "Neutral" on the cover, explained on slide 4 | 1 | 9,171 |
| evening-2026-12-19-v2, 25 Dec 22:41 | "first half" (of the buyback, guessed right) | 0 | 0, but finishes ready |
| evening-2026-12-24-v2, 26 Dec 04:48 | "Shareholders can see" (wording) | 0 | 0, but finishes ready |

Total: 4 looks and 41,375 tokens, 2.6 percent. Three borderline questions would add 5 looks and 44,614 tokens: when FY21 ended (midday-2026-12-20-v3), what ₹2 lakh of face value means in shares (midday-2026-12-19-v2), "liquidity" unexplained (evening-2026-12-21-v5).

**Quality.** The lines left open are true. The harm is wording: two are awkward and one lacks a reason. Repairing a small question also did harm: on midday-2026-12-19-v2 the repair printed a sentence with its figures missing, and on evening-2026-12-21-v5 it created the serious question above.

**What the 93 looks were bought for:**

| Reason | Looks | Tokens |
|---|---|---|
| First look at the post | 20 | 622,055 |
| The desk asked for a change | 38 | 593,648 |
| Reader questions only | 29 | about 329,000 |
| A figure told twice, another gate, or a look after a pass | 6 | 70,906 |
## Root cause
Every reader question blocks alike, and no part of the review says whether the reader's meaning was right.
## Reproduction
Copy `benchmarks/` to `/tmp/reader-rule` and run `reads.py`, `policy.py` and `looks.py` from the repository root with full history. `tests/score_rule.py` scores any rule on the 159 labelled questions.
## Recommendation
1. The desk must answer about the question itself: the meaning the reader took, right or wrong, and whether a figure, base, period, date, name, status or cause is missing. No answer means it blocks. A desk PASS alone must not count.
2. Let a free check by code veto the desk. `benchmarks/minor_words.py` says "minor" only for wording it knows and blocks everything else. It needs no call. Used alone it is too strict, so use it as a second opinion in the test, not as the gate.
3. Before switching on, run `score_rule.py` with the new function: no serious question may pass.
4. The next saving is the desk's second look: 38 looks, 593,648 tokens. Three posts bought a look for a figure that has no confirmed fact (2012, "six to eight months", 33 percent), which code can find before the first look.
## Expected improvement
- **Measured on saved looks:** 41,375 tokens, and two finished posts would be ready instead of needs-repair.
- **Unknown:** how often the desk will agree with the hand labels. This needs live reviews.
## Risks
- One auditor labelled the questions. "Serious" includes a finance term the reader could not resolve, which is a strict reading.
- Five looks are a small sample.
- Some questions of the looks avoided are cut at 90 characters in the ledger (midday-2026-12-19-v3, postmarket-2026-12-16-v2 at 22:25), so they were read in part.
## Offline test results
`minor_words.py`: on the 49 questions it was written on, 15 let through, none serious. On 110 questions labelled before it was written and not used for it, 17 let through, 2 of them serious. No paid call. The approved rule itself is not on main, so it has not been run yet.
## Related
A1-20261226-measure-which-paid-looks-the-new-rule-on-minor-questions-avo, A2-20261225-the-last-one-or-two-reader-questions-cost-about-10-000-token
