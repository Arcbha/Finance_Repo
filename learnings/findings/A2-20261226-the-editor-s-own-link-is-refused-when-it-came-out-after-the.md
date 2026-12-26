---
id: A2-20261226-the-editor-s-own-link-is-refused-when-it-came-out-after-the
title: The editor's own link is refused when it came out after the midday edition's hour
area: engine/edition_clock.py
severity: P0
category: failed-build
main_commit: 5985070164efa2ebbf73061075215b573f8dc63a
status: withdrawn
created: 2026-12-26T15:57:20+00:00
updated: 2026-12-26T17:01:44+00:00
revision: 1
---
## Problem
midday-2026-12-26-v8 (RBI weighs relief for gold loan lenders) and midday-2026-12-26-v9 (India-EU trade deal) stop at the facts stage on main. Their only article is refused before it is read. The stop costs no model call but counts as an attempt.

## Evidence
Actual links, no model call.
| Post | Article came out | Cutoff, built 26 Dec | Cutoff, built 27 Dec | Main |
|---|---|---|---|---|
| midday-2026-12-26-v8 | 26 Dec 17:55 IST | 15:29 | 12:30 | refused on both days |
| midday-2026-12-26-v9 | 26 Dec 16:05 IST | 15:29 | 12:30 | refused on both days |

v5, v6 and v7 link to articles from 10:13 to 11:35 IST, so they were let through.

## Root cause
`edition_clock.too_new` refuses every article later than the edition's hour. That is right for feeds, prices and closes. For a story the editor hands over, on a Saturday, there is no session the post could run ahead of. The build then printed "the editor's link could not be read", which hides the reason.

## Recommendation
Merge pull request 779, second commit. `edition_clock.editors_link` lets this one link through when all three hold: the market is shut that day or the edition stands after the close, the article came out on the post's own day, and it is the link the editor gave. The context file keeps its cutoff and gains `editors_link` and `link_published`.
- A trading-day midday or pre-market post stays as strict as now.
- Feed stories keep the edition's hour, also in a later replay of the same post.
- `moment()` (prices, today's close) is unchanged.
- The dates line told to the models names the one exception.
- The stop now gives the real reason, and a refusal kept from a first attempt no longer blocks the retry.

## Reproduction
From the repository root: tests/read_late_links.py. It reads the two actual links and runs the real subject and source step on both dates, with the fact answers stubbed.

## Expected improvement
Measured: both links are read on both dates. Estimated: one attempt saved on each of the two posts.

## Risks
The article may name something that happened after the edition's hour. Only the editor's own link can do that, never on a day whose close is still ahead.

## Offline test results
Both commits of 779 merged with main 756b35c3: 2,448 passed, 3 skipped, 0 failed.
Main 59850701 plus PR 779 with this patch: 2,435 passed, 0 failed, 10 skipped (`engine` and `tools`), 7 of them new. The patch also applies to main without PR 779.
The four rows above with the patch: both links are read on both dates (547 and 886 words).

## Related
E-571, pull request 779.

## Not known
Whether v8 passes the rest of the build. That test goes on.
