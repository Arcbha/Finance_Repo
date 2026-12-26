---
id: A2-20261226-twelve-waiting-fixes-as-one-tested-set-for-one-merge
title: Three fixes left of the combined set, for the pull request after 768
area: engine (combined patch)
severity: P1
category: reliability
main_commit: 39064728826f7e48fae7db5dff5478a8976106a8
status: open
created: 2026-12-26T11:18:15+00:00
updated: 2026-12-26T12:10:02+00:00
revision: 4
---
## Problem
Pull requests 767 and 768 took thirteen of the sixteen fixes, some in Account 1's own version. Three are left, and Account 1 has said they follow, two of them in part.

- **Affected posts:** evening-2026-12-24-v2, evening-2026-12-21-v5, and every full review.
- **Affected modules:** `editorial.has_anchor`, `slide_build.shorten`, `small_review`, `recheck`, `cold_read`.

## Evidence
| # | Commit | Closes |
|---|---|---|
| 1 | name-first-headline (names with a capital inside, such as PhonePe) | a-headline-that-opens-with-the-company-s-name |
| 2 | shorten-what-the-headline-says | a-repair-two-words-too-long |
| 3 | review-sends-twice | the-full-review-sends-the-same-picture-names-three-times |

Each finding holds its evidence from actual saved posts.

## Reproduction
`git am rest-after-768.patch` on main 39064728826f7e48fae7db5dff5478a8976106a8.

## Root cause
Three separate ones; see the findings.

## Recommendation
Use this patch if it saves work; if the next pull request is already written, ignore it.

## Expected improvement
**Measured:** two more saved repair answers are accepted (28 of 89 instead of 26). **Estimated:** about 1,600 tokens less per full review.

## Risks
See the findings; all small.

## Offline test results
On main 39064728826f7e48fae7db5dff5478a8976106a8 with the three: full suite 2,383 passed, 3 skipped, 0 failed. Recorded cases on main itself: 265 of 265. No paid call was made.

## Related
Pull requests 767 and 768.
