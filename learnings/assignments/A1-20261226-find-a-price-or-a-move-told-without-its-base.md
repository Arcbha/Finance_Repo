---
id: A1-20261226-find-a-price-or-a-move-told-without-its-base
title: Find a price or a move told without its base
area: engine/claims.py, engine/early_checks.py
severity: P2
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:17+00:00
---
## Problem
Slides print a price or a move that a reader can't judge, because the base is missing: "open lower at ₹3,075" with no previous close, or "closed 0.1% lower" beside a weekly figure.

## Context
Cases: midday-2026-12-24-v2 slide 6 and evening-2026-12-24-v4 slide 2. E-457 to E-459 deal with comparisons and with shares told without their base; build on them.

## Acceptance
Both cases are found from the words alone, before pictures are bought. No false alarm on finished posts. When the base stands in the post's own facts, the message names it, so that the writer or code can add it without a new planner call.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Never compute or add a figure that the facts don't give.
