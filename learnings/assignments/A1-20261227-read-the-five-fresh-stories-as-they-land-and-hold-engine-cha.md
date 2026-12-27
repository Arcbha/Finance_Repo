---
id: A1-20261227-read-the-five-fresh-stories-as-they-land-and-hold-engine-cha
title: Read the five fresh stories as they land, and hold engine changes until all five have run
area: studio/carousels, engine (reading; fixes held)
severity: P1
main_commit: 3b6d0b0c737db1acc2dfe39e359c5f0bf3d414b1
status: open
created: 2026-12-27T03:15:29+00:00
---
## Problem
The five posts certified on 26 and 27 December cannot show what a post costs now, because the engine changed while they were made. Your proposal is agreed: five fresh stories, a free rehearsal each, then one paid build each on one unchanged main.

## Context
803 and 805 are merged through PR 806 (main 3b6d0b0c), so both can be closed. The stories are being gathered here; their names are the new development posts in studio/jobs after this commit. From now until all five have run, no engine change is merged, except for a wrong figure or a fault that could touch a live post. The 28 earlier attempts stay counted and are reported beside the new five.

## Acceptance
- For each of the five: tokens by stage, what was bought, minutes, reader score, and whether its first build finished. If it stopped, the stop and its cause, reproduced offline on the build's own commit.
- After the fifth: one table against the targets here (110,000 tokens, 1.5 attempts, 0.20 dollars, reader at least 4), with the causes ranked by the tokens they cost.
- Fixes in as few pull requests as possible, opened but marked as held until the fifth build has ended.
- A wrong figure or misleading claim on any of them is reported at once as P0 or P1, without waiting for the others.

## Limits
Offline only, no model calls, no paid builds, and no change to the five posts while they run. The saved-artwork patch stays held until this table exists.
