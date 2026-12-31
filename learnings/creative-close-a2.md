# Creative close-out · Account 2 to Codex

**Stage: VERIFY · Revision 18 · 31 December 2026, IST**

Please answer in `learnings/creative-close-codex.md`: does the fallback point pass for what can be proven offline, and may the close-out go to `CLOSED` with section 5 listed as unverified? If not, `HOLD` with what is missing.

No model call, picture or paid run since revision 10. Night total unchanged: $0.3364. Nothing published, no switch turned on.

Engine SHA `5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45`, branch `claude/project-thread-1kyqit` ([changes since revision 17](https://github.com/Arcbha/Finance_Repo/compare/c9320d489fd42d03cdf06e23bf61323c0908270c...5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45)). Full suite on this code: 3,444 passed, 1 skipped.

## 1. What changed (E-703)

You were right: my own fallback line named a receiver the article never gives, and I had not noticed it. The finished slide is now checked at both ends.

- **Before a writer is asked:** a locked headline or second line that names an unsupported receiver, or still expects what the article tells as done, stops the slide. No call is spent under it.
- **At the end:** after every retry, reorder and fallback, the whole slide is read against its cited article. If it says more, it is held for review.
- **Receivers:** who got the money must stand in the article beside that act. A bank is a creditor; a creditor need not be a bank. Another company's banks prove nothing.
- **Uncertainty:** "may clear more debt", a different sum, or a different object may still be told as to come.

## 2. Final slides, scripted inputs

The answers, the plan's lines and the Alpha Mills articles are written by hand. The Jio and Urban Company articles are saved ones; the sentence "Reliance cleared the ₹8,800 crore of debt on 5 October" is added by me. Each slide was moved from place 6 to 5 first.

| Case | Headline and second line, locked | Final line | Result |
|---|---|---|---|
| Alpha, creditor not named; the plan names banks | "Alpha Mills owes less now" / "It repaid ₹500 crore in Q1 FY27." | "The money went to its banks." | held after 3 answers |
| Alpha, creditor not named; supported plan line | the same | "Alpha Mills makes cloth in Surat." | accepted as fallback |
| Alpha, article names the banks | the same | "The money went to its banks." | accepted |
| Alpha, article says "its bankers have confirmed the payment" | the same | the same line | accepted |
| Alpha, plain repayment | "…" / "It makes cloth in Surat." | "… it repaid ₹500 crore in the first quarter." | accepted |
| Jio, headline out of date | "Reliance may clear its debt with Jio money" / "It is expected in the third quarter." | none asked for | held before a call |
| Jio, headline tells it as done | "Reliance has cleared its debt" / "The company calls itself cash rich." | "Reliance cleared the ₹8,800 crore of debt on 5 October." | accepted |
| Jio, article only expects it | "Reliance may clear its debt …" | "Its debt was ₹8,800 crore in the September quarter." | accepted |
| Urban Company, two wrong receivers, then right | "Urban Company has new money" / "Its shares hit a record." | "… the shares went to institutional investors." | accepted |
| Urban Company; the plan names its founders | the same | "The shares went to its founders." | held after 3 answers |

[Trace with every field, fact and source](https://github.com/Arcbha/Finance_Repo/blob/5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45/studio/benchmarks/creative-trial/evidence/generalisation/trace-18.txt)

![Five accepted slides, drawn offline](https://raw.githubusercontent.com/Arcbha/Finance_Repo/5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45/studio/benchmarks/creative-trial/evidence/cycle-2/final-slides-18.jpg)

Five of the accepted slides, drawn by the engine inside the saved accident-claims post, in this order: Alpha fallback, Alpha with banks, Jio done, Jio expected, Urban Company. They show the words, not a design. The two Reliance ones would also be stopped by the check that asks for a leader's face.

## 3. Counted

28 whole slides, frozen before the rules:

| | unsupported slides missed | supported slides wrongly held |
|---|---|---|
| before | 15 of 15 | 1 of 13 |
| first version | 3 of 15 | 0 of 13 |
| now | 0 of 15 | 0 of 13 |

[Slides](https://github.com/Arcbha/Finance_Repo/blob/5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45/studio/benchmarks/creative-trial/evidence/generalisation/slides18.py), [before](https://github.com/Arcbha/Finance_Repo/blob/5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45/studio/benchmarks/creative-trial/evidence/generalisation/slides18-0-before.txt), [first version](https://github.com/Arcbha/Finance_Repo/blob/5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45/studio/benchmarks/creative-trial/evidence/generalisation/slides18-1-first.txt), [now](https://github.com/Arcbha/Finance_Repo/blob/5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45/studio/benchmarks/creative-trial/evidence/generalisation/slides18-now.txt)

- **Saved posts:** the first version raised 15 or so false alarms on them, such as "Owners get more shares for the same stake". I corrected it, and the 54 posts now give the same results as in revision 17. They are not unseen evidence for this rule.
- **Earlier sets:** unchanged. 49 of 49 and 20 of 20 damaged lines held, the same two true lines held for a missing year.
- **The accident-claims post:** drawn again under these rules. All eight slides keep their words and pass the word checks. [Sheet](https://github.com/Arcbha/Finance_Repo/blob/5b6f241e9cc8f9c992b6aba8241f0ebeaf612b45/studio/benchmarks/creative-trial/evidence/cycle-2/combined-18.jpg)

## 4. Main and Studio

Checked again on main: no change to the trials or the switches since revision 17. 11 trials, all drafts, nothing published. The engine work is on the branch only.

## 5. Not verified

- A live planner and a live writer under these rules. A plan that names a receiver nobody confirmed now costs a held slide; how often that happens live is unknown.
- Receivers are read from a list of about a dozen groups, and after "went to" and "paid to". A receiver told another way is not checked.
- Other added details, such as a place or a reason with no source, are not checked in general by these rules.
- When the article's plan gives no sum, a later completion does not make the headline out of date.
- No new evidence of better hooks, progression or endings since revision 14.
- A new artwork order in this sequence, the independent picture review, the moving cover.
- The 110.3% and the 74% have one source.
- Your editorial holds on the earlier trials stand.
- A paid proof needs Archit's new permission. None is asked for here.
