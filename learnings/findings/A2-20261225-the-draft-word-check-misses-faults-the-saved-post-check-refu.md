---
id: A2-20261225-the-draft-word-check-misses-faults-the-saved-post-check-refu
title: The draft word check misses faults the saved-post check refuses
area: engine/slide_build.py
severity: P2
category: reliability and cost
main_commit: 43fa35e6
status: open
created: 2026-12-25T19:48:41+00:00
updated: 2026-12-25T19:48:41+00:00
revision: 1
related: A1-20261225-one-word-check-for-drafts-plans-and-saved-posts
---
## Problem
A new slide is accepted by `slide_build.check_all`. A repair and a saved post are read by `copy_contract.slide_lines`, which holds more rules. A draft can pass and be refused later, after its picture is bought.

- **Affected posts:** midday-2026-12-20 and midday-2026-12-21 (5 slides that a draft check should have refused). Older posts are listed in the benchmark.
- **Affected modules:** `slide_build.check_all`, `copy_contract.slide_lines`, `editorial_coordinator.validate`.
## Evidence
All inputs are actual saved ones, except the 17 replay faults, which are saved lines with one fault put in.

**Draft against saved post, 90 saved posts, 619 slides.** The draft check never found a line the saved-post check lacks. The other way round:

| Rule | What was missing in the draft | Resolved as |
|---|---|---|
| figure-repeated, heading-length, line-repeated, currency-mix, copied-line, next-market-day, names-nothing, unexplained-term | read later only | read in the draft |
| who: a dek opening "For shareholders, …" | read only later | read in the draft, unless the dek is the plan's locked one |
| points-at-the-page, basis-points, advice, picture-text | read only later | read in the draft |
| who, points-at-the-page in a locked dek | the words call may not change it | stays the plan's, and the saved-post check still refuses it |
| figure-outside-facts by the slide's `fact` text | that text is empty in a draft | false alarm for drafts: they already compare with the cited rows |
| who, when the plan names no group | the words call could only invent one | false alarm for drafts: the plan check asks for it |
| missing-field, layout-repeat | the same fault in other words | told once |
| follow-field, next-market-day on the last slide | no words call writes that slide | stays with the saved-post check |

**Replay faults:** the draft check caught 9 of 17. It now catches 15. The other two are on the follow slide.

**Plan against saved-post check, 16 saved first plans, 95 slides.** 28 word faults were found by both. The plan alone found 17, mostly its own business: which fact belongs to which slide, and figures by its own wording. The saved-post check alone found 20. Of those, 5 say what did not happen, 2 leave a term unexplained, 1 copies a newspaper phrase and 1 tells another slide's story. The rest are figures, lengths and missing fields. Every line is in `benchmarks/saved-plans.txt`. Fact files may have changed after a plan was written, so its figure rows are not firm.
## Root cause
The second reader was added for repairs. The first one kept its own list.
## Reproduction
`python3 compare_checks.py <repo>`, `python3 compare_plans.py <repo>` and `python3 draft_faults.py <repo>`. No paid call.
## Recommendation
Apply `patch/one-word-check.diff`. `check_all` keeps its name and callers, and now asks `copy_contract`. Its own rules move to `own_checks`.

Leave the plan check as it is. Most of what it reads is not wording. When it is next changed, let it print the single check's lines on its headings and decks as notes, not as a reason for another planner call.
## Expected improvement
**Measured, offline:** 6 more replay faults caught in the draft. No line caught today is lost on any saved slide. The 11 saved sessions need the same number of requests as before. **Estimated:** fewer repairs after the picture is paid for. Not measured in tokens.
## Risks
A live answer the sessions do not cover may need one more round. A finished slide from an older post can be refused if its words are run again: 268 of 494 slides of older posts, which were written before these rules. Only 5 of the 125 slides of recent posts are newly refused.
## Offline test results
On 43fa35e6 with the patch: 1,773 engine tests pass, 19 of them new. `carousel_replay.py`: 17 of 17 faults, 76 of 76 cases, 11 of 11 sessions, no outside call. One reading of a six-slide post takes 0.54 s instead of 0.49 s; the newspaper pages are now read once per run.

On the earlier main c7e3bbcf two saved sessions of postmarket-2026-12-21-v2 failed without this patch, from E-387. Main has since repaired that.
## Related
A1-20261225-one-word-check-for-drafts-plans-and-saved-posts, E-169, E-214, E-310, E-387.
