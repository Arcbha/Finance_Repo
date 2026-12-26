---
id: A2-20261226-a-word-s-meaning-is-moved-to-the-slide-that-uses-it-first-be
title: A word's meaning is moved to the slide that uses it first, before anything is drawn (answers the assignment on late terms)
area: engine/clear_copy.py, engine/slide_build.py, studio/glossary.json
severity: P1
category: editorial
main_commit: 4a2f74b783ef1652e4f802230a4f11fe16f5003d
status: open
created: 2026-12-26T20:03:08+00:00
updated: 2026-12-26T20:03:08+00:00
revision: 1
---
## Problem
evening-2026-12-26-v3 used "service subsectors" on slide 2 and said on slide 6 what a subsector is. Its paid reader asked, and the first build was not certified. The gold loan post (evening-2026-12-26-v2) met the same question about a lender's "capital". The answer to A1-20261226-a-term-is-used-on-an-early-slide-and-explained-only-on-a-lat is pull request 792 (E-583).

## Evidence
Inputs: actual saved posts, 110 of them in 155 saved versions; 39 saved review answers.
- Measured: 17 sentences there only say what a common word means. All 17 were read; all are real.
- Measured: 2 of them come after an earlier body slide that uses the word unexplained: evening-2026-12-26-v3 (subsector, slides 2 and 6; its paid reader asked) and evening-2026-12-16 (round-trip, slides 2 and 4; built before there was a paid reader). False alarms: none.
- Measured: on India-EU's third look the reader also named the repeat once slides 2 and 6 both explained the word. So the later slide must give the sentence up.

## Root cause
clear_copy.unexplained knows the glossary's terms and abbreviations only. Nothing asked whether the post explains a word later.

## Reproduction
`pytest engine/test_meaning_first.py`. The first saved words of evening-2026-12-26-v3 are in commit 7a618e03.

## Recommendation
Merge 792. What code does, in order:
1. The sentence goes to the first body slide that uses the word, after the line that uses it, else first in the body.
2. If it is over the word limit, one sentence whose every word the post tells elsewhere makes room. A sentence with a figure or a condition never does.
3. The later slide gives the sentence up when a full line stays there. When it has nothing else, the writer's next round is asked for a new line for that slide.
4. If it still does not fit, or the body is locked or a table, nothing changes and the writer is asked on the first slide.
The cover may use the word: it raises the question and slide 2 answers it, as for glossary terms today. A meaning with a figure or a name in it is not moved, so no citation is needed.
"Capital" is explained in brackets, not in a sentence of its own, so the glossary learns "less capital", "capital requirement" and "capital rule" instead.

## Expected improvement
Measured: on India-EU's saved words the meaning stands on slide 2 within the limit; slide 6 is asked for a new line.
Estimated: the late term cost that post a second and a third build, 31,978 tokens together, but the cover's wording had its part in them.
Unknown: how often it will happen in new posts. It was 1 of the last 10 or so.

## Risks
One more small DeepSeek request when the later slide has no other line. A meaning in an unusual form is not seen. The advice never fails a stage.

## Offline test results
2,547 passed, 3 skipped, full suite on the tree of 792. 35 tests are new here, 18 of them sentences of the same form that are no meaning ("The plan is", "This means", "Gold is most of the loans"). The writer's real loop is run with a stand-in writer. No paid build has used it.

## Related
A1-20261226-a-term-is-used-on-an-early-slide-and-explained-only-on-a-lat; pull request 792; E-583.
