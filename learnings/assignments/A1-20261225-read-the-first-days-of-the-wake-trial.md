---
id: A1-20261225-read-the-first-days-of-the-wake-trial
title: Read the first days of the wake trial
area: tools/wake-trial/trial_report.py
severity: P2
main_commit: 0e16b149
status: open
created: 2026-12-25T18:16:47+00:00
---
## Problem
GitHub drops many timer events: on 25 Dec the hourly schedule fired 6 of 24 times and build-now's half-hourly retry 4 of 48. Overnight recovery of a request parked at a usage limit depends on those timers when nothing else is running. The wake trial (26 Dec to 1 Jan, log only) measures how reliably each timer fires.

## Context
.github/workflows/wake-trial.yml, tools/wake-trial/ (README, trial_report.py, trial_collect.py, conditions.json). Recovery code: engine/build_now.py waiting() and more; build-now chains to the next request at the end of each run; automerge re-checks the queue on every merge.

## Acceptance
From 27 Dec: a report from the trial's own logs of fired versus expected events per timer and hour, the longest gap, and the worst-case wait a parked request would have had each night given the actual build-now and automerge runs. A recommendation, with numbers, for the cheapest deterministic change (no recurring model chat) that keeps the worst-case wait under one hour.

## Limits
Read only. The live schedule and the trial itself stay unchanged.
