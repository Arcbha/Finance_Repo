---
id: A2-20261225-the-reviewer-s-finished-words-are-thrown-away-when-they-come
title: The reviewer's finished words are thrown away when they come as two lines for a one-paragraph slide
area: engine/repair_round.py
severity: P2
category: repeated expenditure
main_commit: 0943d09f
status: open
created: 2026-12-25T18:28:08+00:00
updated: 2026-12-25T18:28:08+00:00
revision: 1
---
Category: repeated expenditure. Post: midday-2026-12-19-v2, slide 5.

## Problem
The review wrote a finished body for slide 5 as two sentences in two entries. `one_answer()` lets two entries through for a paragraph, then `repair.check_patch()` refuses them: "paragraph repair must preserve nonempty lines". The writer model was asked instead and returned a broken sentence, so the next look (8,533 tokens) had to report it.

## Evidence
All 40 saved reviewer corrections on slides 2 and later were replayed through `print_reviewer_words`. **Inputs: actual saved reviews and slides.** One of the 40 hits this fault. With the patch it prints, and the other 39 are unchanged.

## Root cause
Two functions disagree on how many entries a paragraph may have.

## Recommendation
Apply `two-lines.patch`: the reviewer's two sentences are joined into the one paragraph and then pass every existing check. The writer model's answers keep today's stricter rule, which `test_a_paragraph_may_lose_a_line_never_gain_one` protects.

## Reproduction
Run the new test in `engine/test_repair_round.py` without the change: it fails.

## Expected improvement
- **Measured:** one refused correction in 40 is now used.
- **Estimated:** one writer call and one or two short looks (about 8,900 tokens each) when it happens. It is rare, so do not count it in the per-post model.

## Risks
The joined text was 37 words after code cut it to fit, and the cut dropped the second sentence. The first sentence answers the reader's question, but a later reader may still stumble.

## Offline test results
166 passed, 1 skipped in `test_repair_round.py`; the new test fails without the change.

## Related
E-346, E-375, E-305.
