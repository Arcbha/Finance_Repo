---
id: A1-20261226-catch-a-changed-direction-and-a-possibility-told-as-certain
title: Catch a changed direction and a possibility told as certain
area: engine/meaning_words.py, engine/claims.py
severity: P1
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:14+00:00
---
## Problem
About half of the changed directions ("rose" for "fell") and nearly every "could" told as "will" still pass on finished slides.

## Context
Make the cases by altering facts of finished posts, such as midday-2026-12-21-v2 and midday-2026-12-24-v3. E-414 to E-419, E-440 to E-449 and E-493 changed these files recently. Keep some posts aside while you tune, and report them separately.

## Acceptance
At least 80% of the altered lines are refused, on the posts kept aside too. No true line of a finished post is refused, and no true line of a raw draft saved in .paid-calls.json. Give both counts before and after.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Prefer one structural comparison with the fact over a longer list of words.
