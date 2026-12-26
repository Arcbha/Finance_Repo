---
id: A2-20261226-a-cover-line-that-was-replaced-counted-as-not-replaced-and-g
title: A cover line that was replaced counted as not replaced, and gold loan's finished post ended needs-repair
area: engine/repair_round.py
severity: P1
category: reliability
main_commit: d800ebfe9dca1ccb823f20dd04992723f2385d72
status: open
created: 2026-12-26T22:45:16+00:00
updated: 2026-12-26T22:45:16+00:00
revision: 1
---
## Problem
evening-2026-12-26-v2 (gold loan) ended attempt 6 at 03:57 IST with "the dek still has the old words, and the desk asked to replace them". The review's own sentence was already printed on the cover.

## Evidence
Inputs: actual saved records of build-20261227-033852.
- Measured: .repair-round.json lists the new dek under "fixed" and the same finding under "left". Three small repair calls, 2,914 tokens, all for a line the first one had set. The look before them cost 9,908 tokens.
- Measured: no other saved post stopped this way. The other cover requests on record did not begin with "Replace the dek".

## Root cause
repair_round.untouched compares the slide in carousel.json before and after. A cover's new words stand in its option in cover-spec.json until the cover is drawn again. So every "Replace the dek", "Reword the headline" and the like looks undone on slide 1.

## Reproduction
`pytest engine/test_repair_round.py -k cover_line`: fails on d800ebfe9dca1ccb823f20dd04992723f2385d72, passes with the patch.

## Recommendation
Merge 797, which now holds it (E-590). Then start gold loan with controller_redo "render,loop". Its cover line is already the review's; no new words are needed.

## Expected improvement
Measured: 2,914 tokens of repair calls in this build. Estimated: this post needs one short review of slide 1, about 10,000 tokens like the last. Unknown: how often it will happen.

## Risks
A cover line that is truly unchanged stays open; a test covers it.

## Offline test results
Full suite on the tree of 797: 2,566 passed, 3 skipped. Free rehearsal of the saved post, 797 and newest main together: reaches done, asks for slide 1 only, with a stand-in review.

## Related
Pull request 797; E-590.
