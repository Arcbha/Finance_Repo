---
id: A2-20261225-a-words-only-read-before-the-artwork-is-not-worth-building
title: A words-only read before the artwork is not worth building
area: engine/cold_read.py
severity: P3
category: efficiency
main_commit: 7549b726
status: open
created: 2026-12-25T18:28:24+00:00
updated: 2026-12-25T18:28:24+00:00
revision: 1
---
## Problem
PR 634 tried a cheap read of the words before the pictures are bought. The question is whether it should become a build step.

- **Affected posts:** the four posts of the trial. **Affected modules:** the copy bench only; production is unchanged.
## Evidence
Actual saved answers (16) and the actual first paid review of the same four posts. 165 points matched by hand; one person's labels, all in `trial-labels.csv`.

| | Right | Found, of the review's 46 word findings |
|---|---|---|
| Quick mode | 46% | 43% |
| Thinking mode | 50% | 53% |
| All | 48% | 48% |
## Root cause
The read has no facts to compare with, and it scored all four posts 2 or 3 out of 5, so it does not show that it would leave a good post alone.
## Reproduction
`count_labels.py` counts the share that was right from `trial-labels.csv`. The share found was scored by hand-matching to the review and is given above. Compare with the first review in `steps.jsonl`. `cold-read.json` holds a later look.
## Recommendation
Do not build it in. One test could change this: quick mode on words a reviewer has already accepted. It is a paid call and needs the owner's approval.
## Expected improvement
None claimed. It avoids a step that sends about as many good lines as bad ones to be rewritten.
## Risks
Four posts are a small sample.
## Offline test results
Scoring only.
## Related
PR 634.
