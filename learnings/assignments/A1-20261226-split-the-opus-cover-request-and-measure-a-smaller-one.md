---
id: A1-20261226-split-the-opus-cover-request-and-measure-a-smaller-one
title: Split the Opus cover request and measure a smaller one
area: engine/creative_director.py
severity: P2
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:51+00:00
---
## Problem
The one Opus call for the cover uses 21,000 to 32,000 tokens a post, with one or two requests. The target per post is 110,000 tokens now and 75,000 later, so this call has to shrink without a weaker cover.

## Context
Example: midday-2026-12-24-v3, 31,451 tokens (20,682 of cache write, 10,116 of output, two requests). Over 21 requests since the evening of 25 December, about 58% was input and 41% output. An earlier try with lower effort cut nothing (backlog item B3 in CAROUSEL-OPTIMISATION-STATUS.md).

## Acceptance
A split of the request by part, measured from saved prompts: which parts never change between posts, which never change between attempts of one post, which the answer actually uses, and what the second request was for. Then a patch for a shorter request, with its measured size on at least five saved posts, and a list of every rule that was left out and where it is still enforced. The saved answers still pass the same checks.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Say plainly what only a paid comparison can show, such as cover quality; Account 1 decides on and runs that.
