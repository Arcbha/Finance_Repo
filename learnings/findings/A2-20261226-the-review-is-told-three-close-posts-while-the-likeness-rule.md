---
id: A2-20261226-the-review-is-told-three-close-posts-while-the-likeness-rule
title: The review is told three close posts while the likeness rule asks about up to five
area: engine/cold_read.py, engine/sameness.py, engine/rehearse.py
severity: P2
category: paid-retry
main_commit: f5b3f0ea3190800ebf8973cb7b40cd87f8249426
status: open
created: 2026-12-26T13:23:16+00:00
updated: 2026-12-26T16:43:19+00:00
revision: 2
---
## Problem
The likeness rule refuses a paid review that names nothing shared with a post it measures close to. The reviewer is told only the first three such posts, and the list is not in order of closeness.

## Evidence
Actual saved renders. evening-2026-12-21-v5 (RBI) measured close to four posts; the fourth was the closest and was left out. New: midday-2026-12-25-v2 (Sebi) measures close to five, and its free rehearsal stops at the review for the two that were left out. No paid review has been refused for this yet: in 15 of 18 finished posts from 21 to 26 December more posts were close than the review was shown, and each answer named something shared by itself.

## Root cause
cold_read.echo_part cut the list to three; sameness.problems checks every pair. The rehearsal's stand-in had the same cut.

## Reproduction
`python3 engine/rehearse.py midday-2026-12-25-v2 --redo=art,loop` with and without the patch.

## Recommendation
This is the cheaper version you asked for: every close post is named in words, the closest first, and only the closest three are shown side by side. The others stand in the sheet of the last posts that the reviewer has anyway. Merge pull request 779, commit E-576.

## Expected improvement
Measured: the Sebi rehearsal passes the review, with a stand-in answer. Estimated: about 40 tokens for each extra post, instead of about 1,500 for the larger sheet of the first version.

## Risks
A reviewer told about more posts may name a resting element more often, which is a true refusal.

## Offline test results
engine/test_measured_pairs.py. All commits of pull request 779 on main f5b3f0ea: 2,483 passed, 0 failed.

## Related
E-332, E-399, E-576.
