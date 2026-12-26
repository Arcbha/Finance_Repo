---
id: A1-20261226-catch-paid-stops-with-a-free-check-before-anything-is-bought
title: Catch paid stops with a free check before anything is bought
area: engine/rehearse.py, engine/dry_run.py, engine/produce.py
severity: P1
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:46+00:00
---
## Problem
Builds still stop after pictures or a review have been paid for. Since the evening of 25 December, stopped attempts used about 530,000 tokens at the review stage and 529,000 at the clip stage (whole attempts, from studio/post-tokens.json). The target is at most 7 attempts for five posts.

## Context
Examples: evening-2026-12-25-v2 (Straive, 4 attempts, $0.207) and evening-2026-12-24-v2 (PhonePe, 6 attempts, 184,551 tokens). Count every failed attempt, also those of stories that finished later.

## Acceptance
First a list: for every build that failed since 25 December after paying for pictures or a review, the stop, whether a free check could have seen it, and the earliest free stage that could. Then the patch for the one or two largest groups, with a test from a real saved stop in each. The finished posts still pass every free stage. Give the attempts and tokens it would have avoided, counted only on real saved stops.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Clip stops caused by a box behind the cover words belong to the assignment on cover words; refer to it. No check may refuse something that a finished post was allowed to have.
