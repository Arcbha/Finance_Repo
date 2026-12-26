---
id: A2-20261226-a-cover-line-a-few-pixels-too-wide-stops-the-post-though-cod
title: A cover line a few pixels too wide stops the post, though code can break it
area: engine/cover_build.py (fit_type)
severity: P1
category: repeated-spend
main_commit: 4e46695e601298fb129f169a15f768bde400da22
status: open
created: 2026-12-26T11:36:27+00:00
updated: 2026-12-26T11:36:27+00:00
revision: 1
---
## Problem
The second attempt of midday-2026-12-26-v5 stopped at its cover on 26 December, 16:41 IST. The second line of option a is a few pixels wider than the free width. The repair text asks for more width or a smaller size, but there is no width left and the type ladder allows only 44 px. Opus answered 40 px, the ladder refused it, and the post failed.

- **Affected posts:** midday-2026-12-26-v5.
- **Affected modules:** `cover_build.fit_type`.

## Evidence
Actual saved answers. Measured cost: 22,756 tokens for the first answer and 9,314 for the repair.

## Reproduction
`python3 replay_v5.py <checkout>` replays both saved answers. Main: two calls, one problem left. With the patch: one call, no problem.

## Root cause
Code tries a smaller size, then a wider box. It breaks only the headline again, never the line below it.

## Recommendation
Apply the patch. When both steps fail, the same words go on one line more at the same size, and only when the browser check and the cover check both pass.

## Expected improvement
**Measured on this post:** 9,314 tokens and one failed attempt at this stage. It is the only saved cover step that failed on a wrap; how often it returns is unknown.

## Risks
Three lines may reach the top of the picture. The present step for type on art handles that, but it was not seen on the real picture, because none was bought.
Before the retry, check whether the build reuses the saved first answer, whose status is "rejected" today.

## Offline test results
- In the combined set of sixteen on main 4e46695e601298fb129f169a15f768bde400da22: full suite 2,353 passed, 3 skipped, 0 failed; recorded cases 248 of 248.
- The saved first answer of v5 passes with one call in the combined set. No paid call was made.

## Related
E-136, E-520.
