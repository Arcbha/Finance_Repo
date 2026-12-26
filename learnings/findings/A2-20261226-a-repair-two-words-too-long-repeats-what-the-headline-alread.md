---
id: A2-20261226-a-repair-two-words-too-long-repeats-what-the-headline-alread
title: A repair two words too long repeats what the headline already says
area: engine/slide_build.py (shorten)
severity: P2
category: repeated-spend
main_commit: 4e46695e601298fb129f169a15f768bde400da22
status: open
created: 2026-12-26T11:36:23+00:00
updated: 2026-12-26T11:36:23+00:00
revision: 1
---
## Problem
Two paid rewrites of slide 7 of evening-2026-12-21-v5 (RBI cash gap) were thrown away at 40 words, with 38 allowed. Both held "of different durations", which the headline already says.

- **Affected posts:** evening-2026-12-21-v5.
- **Affected modules:** `slide_build.shorten`.

## Evidence
Actual saved answers. Across all builds there are 102 rewrite calls and 67 answers refused with a length reason, 60 of them for length alone.

## Reproduction
`python3 saved_answers.py out.json` from the repository root, without and with the patch.

## Root cause
Code shortens a slide by dropping asides and whole sentences. It has no step for a phrase between two commas that the headline or second line already tells.

## Recommendation
Apply the patch. The phrase goes only when every word of it stands in the headline or second line, and it holds no figure, name or "not". All checks run again on the result.
This is the half of the recovery thread's "words-that-fit" that is new. Its other half, the desk's words put in as planned, is the same fix as "right corrections were thrown away" and is replaced by it.

## Expected improvement
**Measured:** of 89 saved answers, main accepts 23, the set without this part 26, and with it 28. Both gains are on this one slide.
Not a general cure: most length refusals stay.

## Risks
Low. The slide loses a phrase that the reader has just read above it.

## Offline test results
- In the combined set of sixteen on main 4e46695e601298fb129f169a15f768bde400da22: full suite 2,353 passed, 3 skipped, 0 failed; recorded cases 248 of 248.
- The unit tests use synthetic lines modelled on the saved ones. No paid call was made.

## Related
A2-20261226-right-corrections-were-thrown-away-after-a-review-and-the-at
