---
id: A2-20261225-merging-pr-683-and-pr-688-together-undoes-part-of-pr-683-and
title: Merging PR 683 and PR 688 together undoes part of PR 683, and a refused plan is bought again
area: engine/editorial_coordinator.py
severity: P1
category: repeated expenditure
main_commit: ed020ec8
status: open
created: 2026-12-25T19:09:50+00:00
updated: 2026-12-25T19:09:50+00:00
revision: 1
---
Both pull requests are still open, at 92db6c53 (PR 683) and e88dc04b (PR 688). **Affected posts:** evening-2026-12-21-v5 and premarket-2026-12-17-v2.

## Problem
Each branch is right alone. PR 683 leaves wording to the slide words call after any plan answer, also a second or a reused one. PR 688 changes the check after the merge step to `if calls == 1`. Git merges those lines without a conflict, so the wording left after a second or reused answer is refused again.

## Evidence
Actual saved Sol answers and facts, replayed with every provider blocked. Nothing synthetic.

| Checkout | First plans that pass alone, of 19 | Builds whose saved answers pass, of 19 |
|---|---|---|
| main ed020ec8 | 3 | 9 |
| PR 688 alone | 8 | 10 |
| PR 683 alone | 4 | 13 |
| both merged | 9 | 11 |
| both, with the patch | 9 | 13 |

The first column is the replay that gave 10 of 18 with my own two patches. On today's 19 plans my patches also give 9, and the same nine plans pass. The list has one new plan (evening-2026-12-21-v5 at 00:15 IST on 26 December), and that post's earlier plan no longer passes because its facts were drafted again since.

The next attempt on evening-2026-12-21-v5: PR 683 alone reuses the two refused answers and needs no call. With both branches merged it reuses them, refuses slide 6's 18-word dek and asks Sol again. The refused pair cost 20,485 tokens.

**Checked again by a second replay** on the newest heads, b1453a94 (PR 683) and e88dc04b (PR 688), merged without a conflict: evening-2026-12-21-v5 asks for a new Sol call without the patch, and none with it.

## Reproduction
Merge both branches into main. Only the error log conflicts, and both sets of entries stay. Then, from the repository's root: `python3 next_attempt.py evening-2026-12-21-v5`, `python3 replay_plan.py .` and `python3 pairs.py`. The scripts work on a throwaway copy of each post and restore it.

## Root cause
`calls == 1` stands for "this plan left wording to the slide words call". That was true until PR 683 allowed it after a second answer, and after a reused one, which counts as no call.

## Recommendation
`after-merging-both.patch`, four lines: always run `still_open` and `terms_to_words` after the merge step. `still_open` changes nothing when no line was left to the words call. Whichever branch merges second should carry it, with a test for wording left after a second and after a reused answer: the tests of both branches pass with the fault in place.

## Expected improvement
Measured by replay: two more saved builds pass (13 instead of 11), and no new plan is bought for evening-2026-12-21-v5.
Estimated: up to two Sol calls each time a refused plan is tried again, about 20,000 tokens on that post.

## Risks
The wording left open goes to the slide words call, as both branches already intend. Its checks still stop a slide it cannot put right. No replay shows what that call would write, so whether those posts finish is not proven.

## Offline test results
The tests of both branches, test_assurance and test_repair_round pass with the patch. Two tests fail with and without my work because files are missing from my partial copy: test_ledger_reconciles_batch_a and one rate-move case in test_carousel_replay.

## Related
A2-20261225-a-figure-the-fact-spells-out-cannot-pass-the-plan-in-words-o, A2-20261225-most-second-planner-calls-fix-faults-that-code-or-the-slide, and the two-line correction, which these branches implement in their own way.
