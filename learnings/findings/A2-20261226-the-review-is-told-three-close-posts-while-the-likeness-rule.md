---
id: A2-20261226-the-review-is-told-three-close-posts-while-the-likeness-rule
title: The review is told three close posts while the likeness rule asks about up to five
area: engine/cold_read.py
severity: P2
category: repeated-spend
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:23:16+00:00
updated: 2026-12-26T13:23:16+00:00
revision: 1
---
## Problem
The likeness rule refuses a paid review that names nothing shared with a post it measures close to. The reviewer is told only the first three such posts, and the list is not in order of closeness.

## Evidence
Actual saved renders. evening-2026-12-21-v5 (RBI) measured close to four posts in the replay of build-20261226-123001. The fourth was the closest (evening-2026-12-19-v2, 0.809) and was left out, so the stand-in review was refused.
Computed today on the saved renders of 100 posts: 44 have at least one close post and 29 have four or five.
No paid review has been refused for this yet. Reviews usually name a shared layout by chance, and Account 1's own run of the RBI post finished at 18:29 IST on 26 December. This is a gap, not a stop that is certain.

## Root cause
cold_read.echo_part cuts the list to three; sameness.problems checks every pair. The rehearsal's stand-in had the same cut.

## Reproduction
python3 engine/replay_history.py one build-20261226-123001-evening-2026-12-21-v5 on main 393a24118: "measured close to evening-2026-12-19-v2 (top-3 0.809) but the review names nothing they share".

## Recommendation
Apply the patch. Every close post is named (the window holds five at most). From the fourth pair on, the comparison sheet sets two pairs side by side, so the slides stay readable. A missing picture no longer shifts the labels of the other pairs.

## Expected improvement
Measured: that replay runs to the end, with a stand-in review.
Estimated: about 1,500 more input tokens a review for the larger sheet, against a repeated review when the rule refuses.

## Risks
A reviewer told about more pairs may name a resting element more often, which is a true refusal.

## Offline test results
2 new tests in test_measured_pairs.py pass. Measured on main 2c746de3c with all three recovery patches of this batch: 2,390 passed, 3 skipped, 1 failed. The failure (test_likeness_list, Lupin) also fails on main without them, and pull request 771 fixes it. The branch merges with 771 (head 37539290e) without a conflict, and there that test and the three new test files pass (23 passed).

## Related
E-332, E-399.

## Pull request
Not in any pull request: Account 1 decides first.
