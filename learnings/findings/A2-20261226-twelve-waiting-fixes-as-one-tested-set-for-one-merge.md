---
id: A2-20261226-twelve-waiting-fixes-as-one-tested-set-for-one-merge
title: Sixteen waiting fixes as one tested set for one merge
area: engine (combined patch)
severity: P0
category: reliability
main_commit: 4e46695e601298fb129f169a15f768bde400da22
status: open
created: 2026-12-26T11:18:15+00:00
updated: 2026-12-26T11:36:41+00:00
revision: 2
---
## Problem
Sixteen tested fixes wait on this branch. Merged one at a time, they cost Account 1 sixteen reviews and sixteen test runs, and several touch the same files. This set puts them in one order that applies together.

- **Affected posts:** midday-2026-12-26-v5, midday-2026-12-26-v7, midday-2026-12-25-v2, evening-2026-12-19-v2, evening-2026-12-21-v5, evening-2026-12-24-v2, midday-2026-12-17-v3.
- **Affected modules:** see the list.

## Evidence
Each part has its own finding with evidence from actual saved posts. In merge order:

| # | Commit | Closes | Priority |
|---|---|---|---|
| 1 | plan-false-refusals | five-first-plans-went-back-to-sol-for-faults-that-were-none | P1 |
| 2 | last-slide-word-over | one-word-too-many-on-the-last-slide-sends-a-plan-back-to-sol | P2 |
| 3 | reason-lost | a-finished-carousel-never-says-why-its-story-happened-though | P1 |
| 4 | plural-capitals | pan-is-printed-pan-because-the-facts-say-pans | P2 |
| 5 | clip-only-look | a-clip-touch-up-turned-the-finished-phonepe-post-back-to-nee | P1 |
| 6 | siemens-repairs | two-checks-refused-every-repair-of-one-slide-and-siemens-end | P1 |
| 7 | reader-doubt-words | serious-reader-questions-in-new-words-get-past-the-code-s-ha | P1 |
| 8 | same-story | one-test-decides-whether-two-names-are-the-same-story | P2 |
| 9 | old-year-kept | urgent-the-running-karur-vysya-post-tells-last-year-s-low-as | P0 |
| 10 | desk-words-kept | right-corrections-were-thrown-away-after-a-review | P1 |
| 11 | share-in-its-clause | a-price-that-moved-to-a-level-can-be-told-the-wrong-way-roun (reopened: half of it) | P0 |
| 12 | undirected-move | five-looks-in-one-attempt-over-a-share-move-with-no-direction | P2 |
| 13 | name-first-headline | a-headline-that-opens-with-the-company-s-name | P1 |
| 14 | shorten-what-the-headline-says | a-repair-two-words-too-long | P2 |
| 15 | cover-dek-one-line-more | a-cover-line-a-few-pixels-too-wide | P1 |
| 16 | review-sends-twice | the-full-review-sends-the-same-picture-names-three-times | P3 |

This replaces the set of twelve. Three fixes were written twice by our threads and one of each is kept: the year of an old date (part 9), the move with no direction (part 12), and the desk's own words after a review (part 10, with the new half of the other version as part 14). The shorter cover request stays apart, because it needs one paid comparison first.

Left out because main already has its own version: a price moved to a level (first half), the unnamed source, one rule about the reader group, one fact told twice, the extra words beside a repeated figure.

## Reproduction
On a clean main: `git am combined-set.patch` gives sixteen commits; `git apply combined-set.patch` gives one change. To leave a part out, skip its commit. If only the urgent ones are wanted, take 9 and 11, and 15 for the retry of midday-2026-12-26-v5.

## Root cause
Not one fault: sixteen separate ones, each explained in its finding.

## Recommendation
Merge the set in one pull request. The error log needs its entries (E-542 onwards); they are not in the patch, because the numbers are Account 1's to give.
Before midday-2026-12-26-v7 is tried again, have its facts read again: the saved F04 still holds the 0.61% without a direction.

## Expected improvement
**Measured offline:** two rounds that still stop on main go on to their recheck, five first plans need no second planner call for a false fault, and three wrong lines about last year's low are put right.
**Unknown:** the effect on the average per finished carousel. No paid build has run with the set.

## Risks
- Parts 3, 6, 7 and 10 change what is asked or accepted after a review. Watch the first build for a repair that is accepted but read worse.
- Part 5 changes when a clip is looked at alone. It is tested only on saved states.

## Offline test results
On main 4e46695e601298fb129f169a15f768bde400da22 with all sixteen:
- full suite in a full checkout: 2,353 passed, 3 skipped, 0 failed;
- recorded cases 248 of 248, fault cases 17 of 17;
- 0 of 2,345 true saved lines refused by the direction checks (measured with parts 1 to 11; the later parts do not touch those checks).
- Saved sessions: 10 of 11 with parts 1 to 14. The one failure, postmarket-2026-12-21-v2, also fails on main (E-505). Not run again with parts 15 and 16.
Tests use synthetic lines modelled on saved ones; the scans use actual saved posts. No paid call was made.

## Related
Pull requests 762, 763, 765 and 766.
