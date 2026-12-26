---
id: A2-20261226-a-headline-that-opens-with-the-company-s-name-is-refused-as
title: A headline that opens with the company's name is refused as naming nothing
area: engine/editorial.py
severity: P1
category: repeated-spend
main_commit: e81892a6e5cf8d4038efb6560500a75dae057c95
status: open
created: 2026-12-26T11:36:19+00:00
updated: 2026-12-26T11:36:19+00:00
revision: 1
---
## Problem
"PhonePe’s fintech business reverses its net loss" is refused with "the headline names nothing a reader can check". The name is the first word, so the check does not see it. It also treats "PhonePe’s" and "PhonePe" as two different names.

## Evidence
Actual saved files and build records.
- build-20261226-042504-evening-2026-12-24-v2 (PhonePe): its saved state still stops at the dry run on main, on this refusal alone.
- build-20261226-015109-midday-2026-12-25-v2 (Sebi's trading curbs): its failure lists "Sebi’s proposal blocks trades in the affected security" as naming nothing. Its layout checks were open too, so this was not its only stop.
- premarket-2026-12-23: the stage log holds the same refusal of "Brent's rise puts company costs in focus".

## Root cause
proper_nouns() reads names only from the second word of a sentence, since any first word has a capital. has_anchor() compared the word with its possessive ending against names without one. "Sebi" and "Brent" are known names, but "Sebi’s" and "Brent's" were not.

## Reproduction
python3 engine/replay_history.py one build-20261226-042504-evening-2026-12-24-v2 --fast (fetch the build's commit first; tesseract is needed).

## Recommendation
Apply the patch. The possessive ending is taken off on both sides, and a word with a capital inside it (PhonePe) is a name wherever it stands.

## Expected improvement
Measured: the PhonePe build's original stop clears. Over 617 saved headlines, refusals go from 120 to 117. The three released are two of Sebi's and "Tata's clock has hours left."; none is newly refused.
Not measured: tokens saved, since no paid attempt was run.

## Risks
Low. A mood that opens with a known name in the possessive ("Tata's clock has hours left.") now passes this check, as it already did without the possessive. A first word with a plain capital is still no name, which the tests hold.

## Offline test results
- In the combined set of sixteen on main 4e46695e601298fb129f169a15f768bde400da22: full suite 2,353 passed, 3 skipped, 0 failed; recorded cases 248 of 248.
- test_named_headline.py: 4 passed. Full suite with year-told, words-that-fit and name-first-headline together on main e81892a6: 2,241 passed, 3 skipped. No pull request was open at that time. Each patch also applies alone, in any order.

## Related
E-164, E-171, E-228.
