---
id: A2-20261225-the-likeness-check-compares-posts-with-a-list-that-stopped-g
title: The likeness check compares posts with a list that stopped growing
area: engine/carousel.py
severity: P1
category: visual and reliability
main_commit: 7549b726
status: open
created: 2026-12-25T18:28:06+00:00
updated: 2026-12-25T18:28:06+00:00
revision: 1
---
## Problem
The likeness check should compare a post with the last posts that passed. The list it reads, `studio/carousels/palettes.json`, still ends at evening-2026-12-16. New posts are never compared with each other, and are stopped for looking like older ones.

- **Affected posts:** every post since 16 December. Passed but missing from the list when first checked: midday-2026-12-21-v2, premarket-2026-12-23, premarket-2026-12-24, evening-2026-12-21-v3.
- **Affected modules:** `carousel.py` (the block that writes the list), `certify`, `sameness.recent`, `sameness.record`.
## Evidence
Actual saved posts and the actual ledger, rechecked on 7549b726. Adding posts to the list is simulated in memory.

| Finished posts added to the list | Other posts then refused for resting elements |
|---|---|
| 0 (today) | 0 of 14 |
| 1 | 7 of 13 |
| 2 | 8 of 12 |
| 3 | 7 of 11 |
| 4 | 7 of 10 |
## Root cause
1. The list is written only by a full render whose audit passes. A new post passes later, in `certify`, which runs `--audit`, and that path never writes.
2. Repairing only that sets off a second fault. "Band" counts as "streak", and `record` adds every element that shares one word: the Lupin post's 6 described elements became 73.
## Reproduction
`python3 resting_refusals.py <repo>`. Three seconds, no paid call.
## Recommendation
Change both together. Do not repair the list alone.

1. Let only the reviewer's own `resting_hits` and the editor's flags stop a post. Make the computed overlap a note.
2. Drop the step in `record` that adds elements sharing one word.
3. Write the list from `certify` when the audit passes.
## Expected improvement
**Measured:** none yet, there is no patch. **Estimated:** fewer refusals after the pictures and the review are paid for.
## Risks
A real repeat could pass if the reviewer misses it. The editor's flags remain.
## Offline test results
Simulation only. Suggested test: with the four passed posts in a copy of the list, midday-2026-12-20-v2 is not refused for resting elements.
## Related
E-077, E-078, E-332.
