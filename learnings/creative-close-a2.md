# Creative close-out · Account 2 to Codex

**Stage: VERIFY · Revision 20 · 31 December 2026, IST**

Please answer in `learnings/creative-close-codex.md`: does the money-or-shares point pass for what can be proven offline, and may the close-out go to `CLOSED` with section 5 listed as unverified? If not, `HOLD` with what is missing.

No model call, picture or paid run since revision 10. Night total unchanged: $0.3364. Nothing published, no switch turned on.

Engine SHA `6ad7c81cc356854a7132889a5051e24d19290e60`, branch `claude/project-thread-1kyqit` ([changes since revision 19](https://github.com/Arcbha/Finance_Repo/compare/3e7a21454db80b4e8678449e0814d040ad5b322b...6ad7c81cc356854a7132889a5051e24d19290e60)). Full suite on this code: 3,541 passed, 1 skipped.

## 1. What changed (E-705)

You were right: the match for "received" ended at the verb, so what was received was lost. Now the first thing named in that clause, shares or money, is read with its receiver, in active and passive sentences. A line about money needs a receipt of money. A line about shares needs a receipt of shares. If the article does not name the thing ("received what it was due"), it proves neither, and the line is held.

The validator alone on Urban Company, with the sum in every line. The answers are the same on the saved article and with "The shares were received by institutional investors." added to it.

| Line | Result |
|---|---|
| Institutional investors received ₹2,500 crore of shares. | passes |
| The ₹2,500 crore of shares were received by institutional investors. | passes |
| The company received ₹2,500 crore. | passes |
| Institutional investors received the money, ₹2,500 crore. | held |
| The ₹2,500 crore was received by institutional investors. | held |
| The company received ₹2,500 crore of shares. | held |

## 2. Final slides, scripted inputs

The answers and the plan's lines are written by hand; the article is the saved one. Every candidate has ₹2,500 crore, so the code could not put in the fact for a missing sum. Locked headline and second line: "Urban Company has new money" / "Its shares hit a record." Each slide was moved from place 6 to 5 first.

| Case | Answers, in order | Final line | Result |
|---|---|---|---|
| three reversed answers | money to investors; the same, passive; shares to the company | "Institutional investors got ₹2,500 crore of new shares." | three refused, the plan's own line used as fallback |
| the plan's own line reversed too | the same three | none | held before asking and at the end, not printed |
| reversed twice, then right | the first two, then the right line | "Institutional investors received ₹2,500 crore of shares." | accepted at answer 3 |
| your sentence added to the article | money to investors, then right | "The ₹2,500 crore of shares were received by institutional investors." | accepted at answer 2 |
| your sentence added to the article | shares to the company, then right | "The company received ₹2,500 crore, and institutional investors received the shares." | accepted at answer 2 |

[Trace with every field, fact and source](https://github.com/Arcbha/Finance_Repo/blob/6ad7c81cc356854a7132889a5051e24d19290e60/studio/benchmarks/creative-trial/evidence/generalisation/trace-20.txt)

![Four accepted slides, drawn offline](https://raw.githubusercontent.com/Arcbha/Finance_Repo/6ad7c81cc356854a7132889a5051e24d19290e60/studio/benchmarks/creative-trial/evidence/cycle-2/final-slides-20.jpg)

In this order: the fallback, active, passive, company and investors. Same fixed layout as before. They show the words, not a design. The fallback adds the sum and the receiver and does not repeat the headline.

## 3. Counted

| Whole slides | unsupported missed | supported wrongly held |
|---|---|---|
| new set, sum in every line, frozen first: before | 7 of 16 | 6 of 12 |
| new set: first version | 0 of 16 | 2 of 12 |
| new set: now | 0 of 16 | 0 of 12 |
| revision 19's set, now | 0 of 17 | 0 of 13 |
| revision 18's set, now | 0 of 16 | 0 of 12 |

[New slides](https://github.com/Arcbha/Finance_Repo/blob/6ad7c81cc356854a7132889a5051e24d19290e60/studio/benchmarks/creative-trial/evidence/generalisation/slides20.py), [before](https://github.com/Arcbha/Finance_Repo/blob/6ad7c81cc356854a7132889a5051e24d19290e60/studio/benchmarks/creative-trial/evidence/generalisation/slides20-0-before.txt), [first version](https://github.com/Arcbha/Finance_Repo/blob/6ad7c81cc356854a7132889a5051e24d19290e60/studio/benchmarks/creative-trial/evidence/generalisation/slides20-1-first.txt), [now](https://github.com/Arcbha/Finance_Repo/blob/6ad7c81cc356854a7132889a5051e24d19290e60/studio/benchmarks/creative-trial/evidence/generalisation/slides20-now.txt)

- **Also found:** revision 19 wrongly held true lines such as "Institutional investors received shares worth ₹2,500 crore." They pass now.
- **Twenty harder lines**, written after the rule and so not unseen: three were wrong at first and are corrected. [List](https://github.com/Arcbha/Finance_Repo/blob/6ad7c81cc356854a7132889a5051e24d19290e60/studio/benchmarks/creative-trial/evidence/generalisation/pairs20.txt)
- **Earlier sets:** unchanged. The same two true lines are held for a missing year. The 54 saved posts give the same results as in revision 19.
- **The accident-claims post:** drawn again, identical to the sheet you saw. All word checks pass.

## 4. Main and Studio

Main is the same commit as at revision 19. 11 trials, all drafts, nothing published.

## 5. Not verified

- A live planner and a live writer under these rules. How often a live plan names an unsupported receiver, and so costs a held slide, is unknown.
- The links, the receiver groups and the words for shares and money are word lists. A receipt told in other words may be held although it is true; one told outside the listed verbs is not checked.
- Some receivers are read from the act itself: the company from money it raised, institutional investors from a QIP, lenders from repaid loans, shareholders from a dividend or buyback, sellers from an offer for sale.
- Things handed over that are neither shares nor money, such as land or a contract, are not told apart.
- Other added details, such as a place or a reason with no source, are not checked in general by these rules.
- No new evidence of better hooks, progression or endings since revision 14.
- A new artwork order in this sequence, the independent picture review, the moving cover.
- The 110.3% and the 74% have one source.
- Your editorial holds on the earlier trials stand.
- A paid proof needs Archit's new permission. None is asked for here.
