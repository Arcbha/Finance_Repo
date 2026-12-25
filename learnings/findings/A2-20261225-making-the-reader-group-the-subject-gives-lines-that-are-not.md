---
id: A2-20261225-making-the-reader-group-the-subject-gives-lines-that-are-not
title: Making the reader group the subject gives lines that are not true of it
area: engine/slide_build.py, planner prompt
severity: P3
category: editorial
main_commit: 4f4f59f7
status: open
created: 2026-12-25T20:43:37+00:00
updated: 2026-12-25T20:43:37+00:00
revision: 1
---
## Problem
Every slide should say who is affected. Writers often do this by making the group the subject of what the company or the index did. The line then reads oddly, or says something false.

- **Affected posts:** evening-2026-12-19-v2 (twice), postmarket-2026-12-16-v2, premarket-2026-12-21, midday-2026-12-21-v2.
- **Affected modules:** the "who" rule in the plan and slide prompts, and its check.
## Evidence
Actual saved paid reviews. The reader stopped on:

- "Its shareholders had a proposed spending limit": the company had the limit.
- "Shareholders' shares fell 0.51%": it is the company's share price.
- "Indian retail investors finish below the open": indices do, investors do not.
- "For Nifty investors, technology shares outpaced …": an odd phrase.
- "For retail investors, an unlock allows selling": earlier slides say founders can sell.

These are 5 of 326 different reader questions in the December posts I hold, in 4 posts. I searched by words and read the hits, so some may be missed. "What matters to …:" or "For …:" opens 12 of 215 recent deks.
## Root cause
The rule asks for the group's name and does not ask whether the verb fits it.
## Reproduction
Search the `review` rows of the posts' `steps.jsonl` for the quoted lines.
## Recommendation
Let the group be named once on the slide, in the sentence that says what changes for it, and not as the subject of the company's or index's act. A cheap check can refuse two shapes: a group that falls, rises, closes or finishes, and "[group]'s shares fell" where the fact names the company.
## Expected improvement
Not measured. One or two reader questions fewer on such posts.
## Risks
Small reach. A looser rule may bring back slides that never say who is affected, which readers also complained about.
## Offline test results
Search only. No patch.
## Related
E-319, E-342.
