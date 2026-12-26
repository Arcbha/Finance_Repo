---
id: A2-20261226-the-review-s-finished-body-line-was-refused-and-the-line-its
title: The review's finished body line was refused, and the line its reader had asked about stayed
area: engine/repair_round.py
severity: P1
category: recovery
main_commit: 4a2f74b783ef1652e4f802230a4f11fe16f5003d
status: open
created: 2026-12-26T20:03:11+00:00
updated: 2026-12-26T20:03:11+00:00
revision: 1
---
## Problem
evening-2026-12-24-v4 (rupee), slide 7, review of 27 December 00:07 IST: the review's headline and dek were printed, its body was not, and the build failed on "next year (one year ahead) has no confirmed fact: remove it", a line that was already gone. Account 1 asked for both causes.

## Evidence
Inputs: the actual saved review answer and the slide as it stood (commit 8f7607db), replayed offline.

## Root cause
Three faults.
1. The new body, "That extra over today's rate fell below 4% Thursday", names the level its own headline prints ("cost under 4% extra") and was refused as a figure told twice.
2. A body refused for that reason alone counts as settled by the old line beside it (E-405). Here the old line was the very one the reader could not follow.
3. The refused figure was searched for with the review's own note in brackets, and against the old headline, because the review calls that field "headline" and the code "heading". It never counted as gone.

## Reproduction
`pytest engine/test_that_level.py`

## Recommendation
Merge 792 (E-582). A crossed level that the same answer's headline or dek prints is told as "that level". An old line settles nothing when a finding names it. The bracketed note is dropped before the search, and all the lines the review wrote are read.

## Expected improvement
Measured: the saved answer is now printed whole. 1 of 39 saved review answers with a new body was refused for this.
Estimated: that build's review would have led to one short second look instead of a failed build.

## Risks
"Below that level" needs the figure in the headline or dek above it; it is written only then. "Rose 4%", "over 4% of the shares" and a figure told twice in one line stay as they are.

## Offline test results
2,547 passed, 3 skipped, full suite on the tree of 792.

## Related
Pull request 792; E-582; E-405; E-409.
