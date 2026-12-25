---
id: A2-20261225-the-likeness-check-compares-posts-with-a-list-that-stopped-g
title: The likeness check compares posts with a list that stopped growing
area: engine/carousel.py
severity: P1
main_commit: 43fa35e6
status: open
created: 2026-12-25T18:28:06+00:00
updated: 2026-12-25T19:26:15+00:00
revision: 2
---
## Problem
The likeness check should compare a post with the last posts that passed. The list it reads, `studio/carousels/palettes.json`, still ends at evening-2026-12-16. New posts are never compared with each other, and are stopped for looking like older ones.

- **Affected posts:** every post since 16 December. Passed but missing from the list when first checked: midday-2026-12-21-v2, premarket-2026-12-23, premarket-2026-12-24, evening-2026-12-21-v3.
- **Affected modules:** `carousel.py` (the block that writes the list), `certify`, `sameness.recent`, `sameness.record`.
## Evidence
Actual saved posts and the actual ledger. Adding posts to the list is simulated in memory. "Main" is the old rule, on 7549b726. PR 685 is head 6f8f4443, read with its own `window_ids` and `pictured`.

| Posts refused for resting elements | Main | PR 685 | PR 685 with the change below |
|---|---|---|---|
| Each post against the five before it | 6 of 11 | 5 of 11 | 1 of 11 |
| Today's window | 0 of 14 | 0 of 14 | 0 of 14 |
| 1 more finished post in it | 7 of 13 | 0 of 9 | 0 of 9 |
| 2 more | 8 of 12 | 2 of 9 | 2 of 9 |
| 3 more | 7 of 11 | 1 of 9 | 1 of 9 |
| 4 more | 7 of 10 | 5 of 9 | 1 of 9 |

The denominators differ because PR 685 also changes which posts are in the window. Compare the shares, not the counts.
## Root cause
1. The list was written only by a full render whose audit passes. A new post passes later, in `certify`, and that path never wrote. PR 685 repairs this.
2. "Band" counted as "streak", and `record` added every element that shares one shape: the Lupin post's 6 described elements became 73. PR 685 stops new links of that kind.
3. **Still open in PR 685:** the links saved before the repair stay in each post. `window_ids` drops one only when no post in the window used that element itself. Once premarket-2026-12-21, with its three trail pictures, is in the window, posts that show no streak, ribbon or trail count as showing them. midday-2026-12-21-v2, evening-2026-12-21-v4, premarket-2026-12-23 and premarket-2026-12-24 are refused for that alone.
## Reproduction
`python3 resting_refusals.py <repo>` for the old rule. `python3 resting_new_rule.py <repo>` for PR 685, and with `--links` for the change below. Three seconds each, no paid call.
## Recommendation
Keep PR 685 and add one rule: a saved link counts only when one of the post's own phrases names that element's defining shape, `anchor(name) in concepts(phrase)`. It fits in `window_ids`, or once in `unzone`.
## Expected improvement
**Measured, offline:** the table above. **Estimated:** fewer refusals after the pictures and the review are paid for.
## Risks
A real repeat that a reviewer describes without naming its shape would no longer be linked. The post's own elements and the editor's flags still count. The one refusal left, postmarket-2026-12-21-v2, shows a ribbon, and "trail" is read as the same shape. Whether that is a repeat is a judgement call.
## Offline test results
Counting only; the added rule is applied to the ledger in memory by the script, not as a patch to the engine. Suggested test: with premarket-2026-12-21 and premarket-2026-12-23 in the window, midday-2026-12-21-v2 is not refused.
## Related
E-077, E-078, E-332, E-336, PR 685.
