---
id: A2-20261226-one-test-decides-whether-two-names-are-the-same-story
title: One test decides whether two names are the same story
area: engine/carousel.py, engine/sameness.py, engine/motif.py, engine/follow.py, engine/post_cost.py, engine/jobs.py
severity: P2
category: measurement
main_commit: ceb7d5185672b05d2c08330085e7eb61beb2a059
status: open
created: 2026-12-26T08:21:37+00:00
updated: 2026-12-26T08:21:37+00:00
revision: 1
related: A1-20261226-tell-a-rebuild-from-another-story-of-the-same-day-everywhere
---
## Problem
Stories of one day are numbered -v2, -v3 and -v4, and six places read any such number as a rebuild. Different stories of a day are never compared for repeated looks, and their costs are added together. This answers the assignment on rebuilds and stories.

## Evidence
Actual saved posts and receipts. 172 of 395 build receipts are filed under the day's first story.

| Story | Cost shown before | Its own |
|---|---|---|
| Lupin, midday-2026-12-20-v2 | $0.569, 16 builds | $0.203, 8 builds, 128,982 tokens |
| 14 crore investors, midday-2026-12-20-v3 | $0.569, 16 builds | $0.176, 6 builds, 118,354 tokens |
| Scripbox, midday-2026-12-24-v3 | $0.450, 5 builds | $0.247, 2 builds, 110,025 tokens |
| PhonePe, evening-2026-12-24-v2 | $0.504, 12 builds | $0.301, 7 builds, 193,832 tokens |

- **All posts:** 25 stories finished of 79 started, where the list said 16 of 59. A finished post costs $1.313, not $1.559.
- **Price rule:** a post that only test builds made has no production price, so it is counted as finished but left out of the division. Without that rule the figure would read $0.998.

**Freshness.** Five posts are now also held against another story of their day: evening-2026-12-24-v4, midday-2026-12-19-v2, midday-2026-12-20-v2, midday-2026-12-24-v2 and midday-2026-12-25-v3. I ran the audit before and after on the first four: no check turns from pass to fail. One advisory line is new and is a real repeat: evening-2026-12-24-v4 has the "versus" shape that evening-2026-12-24-v2 used.

## Reproduction
`python3 engine/post_cost.py midday-2026-12-20-v3` before and after same-story.patch; `bench/same_story.py out.json` writes every window and cost.

## Root cause
Each place cut the number off the name for itself.

**Changed to the shared test:** carousel.same_post and artwork_share, sameness.base, motif.previous, follow.post_id, post_cost.cost, unmetered and per_finished, jobs.held. edition_plan.earlier follows through same_post.
**Left alone, because they ask for the date or the reel:** previews.family (reels only since E-422), morning, readiness, rehearse, second_source and flow_build. token_ledger splits by exact name already and post_budget.past reads the exact name.

## Recommendation
Apply the patch. engine/story.py decides: the same story when a post "replaces" the other, when both have the same story link, or when they share a company. Pre-market and post-market posts are always one post per day. With no evidence two names stay one story, as before.

## Expected improvement
Correct cost figures, measured above. No token saving is claimed.

## Risks
- evening-2026-12-19 (Essar Ports) and its -v2 (Patanjali) stay joined, because the first saved neither link nor company.
- Two different stories about one company on one day count as a rebuild.
- A held post now also holds back only rebuilds of its own story, no longer another story of that day.

## Offline test results
Seven new tests. The full engine suite ran once with the patch. Five failures came from it; I fixed them and re-ran those files, which pass. test_filing_is_an_event also fails on main without the patch.
