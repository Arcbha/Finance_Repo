---
id: A2-20261225-code-turns-the-reviewer-s-line-back-into-the-opening-the-rea
title: Code turns the reviewer's line back into the opening the reader refused
area: engine/repair_round.py
severity: P1
category: repeated-spend
main_commit: 43d4b52c
status: open
created: 2026-12-25T22:03:10+00:00
updated: 2026-12-25T22:03:10+00:00
revision: 1
---
## Problem
The reviewer writes "For shareholders, …". The rulebook forbids that opening, so code rewrites it as "What matters to shareholders: …". The reader then stops at that line. The reviewer again writes "For shareholders, …", code again adds the same opening, the slide counts as settled and another paid look is bought.

- **Affected posts:** evening-2026-12-19-v2 (Patanjali Foods buyback), stopped 26 December 03:19 IST on this line alone. Slides 2 and 7 of the same post, and slide 7 of postmarket-2026-12-16-v2, print the same opening.
- **Affected modules:** `group_inside` and `print_reviewer_words` in `engine/repair_round.py`.
## Evidence
Actual saved files of evening-2026-12-19-v2:

- 03:17 IST, paid look, 11,039 tokens. Reader, slide 6: "What matters to shareholders: Friday, 18 December brought a 0.51% fall …" does not say how the fall relates to the paused buyback.
- 03:19 IST, paid look, 8,832 tokens. Desk, slide 6: "Replace the unclear dek, which still reads exactly as the last review flagged it." Everything else passed, reader score 5.
- The desk's own new line in that answer starts "For shareholders, the stock slipped 0.51% …".

## Root cause
Code repairs the opening to satisfy the rule that a slide names its group. It does not notice that the reader has just refused this same repaired form.

Not known: whether the 03:17 answer also gave a dek that code turned into the one already printed. That answer was overwritten.
## Reproduction
On main 43d4b52c, give the saved slide 6 and the saved desk answer to `one_answer(..., theirs=True)`. The result is "What matters to shareholders: The stock slipped 0.51% on Friday, 18 December, from Thursday's ₹313 close.", and the slide counts as settled. The next attempt would buy a look at it.
## Recommendation
If the slide already opens this way, do not print the same opening again. Leave the finding open and tell the writer model why: one plain sentence, the group as subject of a verb that is true of it. The patch does this. "Shareholders saw the stock slip 0.51% …" passes every check on the same slide.

Also worth doing: tell the reviewer the opening rule. Its prompt asks for finished lines and never says that "For <group>," is not allowed.
## Expected improvement
Measured in the saved ledger: one look of 8,832 tokens was bought with the flagged dek unchanged. Estimate: about 9,000 to 11,000 tokens saved each time it happens, against one short writer call. I found one such stop in the saved posts.
## Risks
- The writer model's sentence is not proven clear to a reader.
- If the one writer call of the request is already used, the post stops without a paid look. That is cheaper, but it still stops.
- The first use of the opening is unchanged, so a reader can still stop at it once.
## Offline test results
Three new tests; the first fails without the patch. Whole suite in a copy of main 43d4b52c: 1,892 passed and 10 failed. The same 10 fail without the patch, because my copy has no git history and older linked data. The replay used the actual saved slide and the actual saved desk answer; no new paid answer was used.
## Related
E-319, E-342, E-414, A2-20261225-making-the-reader-group-the-subject-gives-lines-that-are-not.
