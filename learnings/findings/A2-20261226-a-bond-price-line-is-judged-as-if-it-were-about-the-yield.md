---
id: A2-20261226-a-bond-price-line-is-judged-as-if-it-were-about-the-yield
title: A bond-price line is judged as if it were about the yield
area: engine/meaning_words.py
severity: P2
category: false-refusal
main_commit: 61358e948
status: open
created: 2026-12-26T08:21:50+00:00
updated: 2026-12-26T08:21:50+00:00
revision: 1
---
## Problem
A fact says "the yield rose". A slide that says what it means for a bondholder ("Indian bondholders lose value as government bond prices fall") is refused: "‘lose’ where its source says ‘higher’". Bond prices move against yields, so the line is right. The same check lets the wrong line, "Indian bond prices rise", through.

## Evidence
Met on the saved facts of postmarket-2026-12-16-v2 (16 December close), actual saved inputs. Of 2,643 saved slide lines compared before and after the patch, exactly one changes: that headline, now accepted.

## Root cause
`swapped` compares up and down words of a line with those of its fact without noticing that one side is about a price and the other about a yield.

## Reproduction
`python3 -m pytest -q engine/test_meaning_words.py` with the patch; without it `test_only_a_bond_yield_is_turned_round` fails.

## Recommendation
Apply `bond-price-direction.patch`. Only a line about bond prices or bondholders that never says "yield" is read with the yield sentences turned round. Figures and minus signs are unchanged.

## Expected improvement
Measured: 1 false refusal removed, 0 other saved lines changed. No attempt or token saving is claimed.

## Risks
A line on a bond's price beside a yield fact and a price fact together is judged sentence by sentence; none was found in saved lines.

## Offline test results
Full suite on main 61358e94 with both patches of this batch: 2,151 passed, 2 failed, 3 skipped. The two failures also occur without the patches; they were missing data files in the test copy (glossary, one saved post), and pass once those files are in place.

## Related
E-389, E-390
