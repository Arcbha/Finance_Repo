---
id: A1-20261226-tell-a-rebuild-from-another-story-of-the-same-day-everywhere
title: Tell a rebuild from another story of the same day everywhere
area: engine/carousel.py, engine/sameness.py, engine/motif.py, engine/post_cost.py
severity: P2
main_commit: 6ef2ca63
status: open
created: 2026-12-26T07:08:40+00:00
---
## Problem
The queue numbers different stories of one day -v2, -v3 and -v4, but some code still reads a -v number as another version of the same post. Different stories of one day are then never compared for repeated looks, and post_cost.cost adds their costs together.

## Context
This is the part left open by the finding that a new story takes a finished carousel out of RM Inbox. The list itself is fixed separately (E-422, PR 751). Places named there: carousel.same_post, sameness.base, motif.previous and post_cost.family. token_ledger.post already keeps a -v post to its own builds.

## Acceptance
One shared test decides whether two slugs are the same story, and every place uses it. List every place that reads the -v number. Over all saved posts, list what the freshness, palette and cover rotation checks would newly refuse or allow, and what each cost figure becomes. A rebuild of the same story is still never compared with its own draft. No finished post of the last week is newly refused without a real repeat, named.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Don't loosen a freshness rule to make the numbers fit.
