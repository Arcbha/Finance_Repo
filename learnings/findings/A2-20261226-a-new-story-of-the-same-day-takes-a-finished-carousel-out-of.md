---
id: A2-20261226-a-new-story-of-the-same-day-takes-a-finished-carousel-out-of
title: A new story of the same day takes a finished carousel out of RM Inbox
area: engine/previews.py (prune_index)
severity: P1
category: reliability
main_commit: 9a825cc6
status: open
created: 2026-12-26T06:59:13+00:00
updated: 2026-12-26T06:59:13+00:00
revision: 1
---
## Problem
Two certified carousels are no longer in RM Inbox: Lupin and Scripbox. Each was removed when a different story of the same date was rendered. Scripbox had to make way for Bosch, which still needs repair. The owner cannot see, rate or publish a post that is finished and paid for, and any count taken from the list is too low.

- **Affected posts:** midday-2026-12-20-v2 (Lupin, removed 01:05 IST 26 December by midday-2026-12-20-v3), midday-2026-12-24-v3 (Scripbox, removed 11:50 IST by midday-2026-12-24-v2). Also the unfinished PhonePe post (evening-2026-12-24-v2, by -v4).
- **Next in line:** midday-2026-12-19-v3, midday-2026-12-20-v3, midday-2026-12-17-v2 and midday-2026-12-25-v4 are listed as ready; midday-2026-12-17-v3 and midday-2026-12-25-v7 are other stories in the queue for two of those dates.
- **Affected modules:** `previews.prune_index`, called after every carousel, poster and reel preview.
## Evidence
Actual commits on main: 55046df1 deletes Lupin's preview pictures and e34ac16c deletes Scripbox's. Both posts still have their finished files under `studio/carousels`, so nothing has to be made or bought again.
## Root cause
The list keeps one entry per post name without its -v number. That was right while -v2 meant a rebuild. The production queue now numbers different stories of one day -v2, -v3, -v4.
## Reproduction
Give `prune_index` the saved list from before e34ac16c plus the Bosch entry: it drops midday-2026-12-24-v3, state ready.
## Recommendation
Patch attached: an entry replaces an older one only when both come from the same article (first link in `subject.json`), or when one of them names no article, as today. Then run the preview step once for Lupin and Scripbox to bring them back; it costs nothing. The same assumption sits in `carousel.same_post`, `sameness.base`, `motif.previous` and `post_cost.family`: different stories of one day are not compared for repeated looks, and `post_cost.cost` adds their costs together. Those need the same test, with care for what the freshness check would newly refuse; no patch for them here.
## Expected improvement
Measured on the saved list: Scripbox stays, nothing else changes. Two finished carousels come back into view with no tokens.
## Risks
The list grows by a few entries. A rebuild made from another link to the same story would stand beside its draft instead of replacing it.
## Offline test results
Four new tests: other story kept (fails before the patch), rebuild replaced, posts without an article unchanged, covers unchanged. The other test files that touch previews pass, apart from one that needs git history, which my copy lacks.
## Related
None found on the branch.
