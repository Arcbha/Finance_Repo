---
id: A2-20261226-github-fired-29-of-247-timers-on-26-december-a-parked-build
title: GitHub fired 29 of 247 timers on 26 December; a parked build needs its own waiting timer, and its turn when due (wake trial, first day)
area: .github/workflows/cover-timer.yml, .github/workflows/build-now.yml, engine/build_now.py
severity: P2
category: scheduling
main_commit: 09f10bdf0c5c0e9a52beb0e76fee2912771755b5
status: open
created: 2026-12-26T22:25:17+00:00
updated: 2026-12-26T22:25:17+00:00
revision: 1
related: A1-20261225-read-the-first-days-of-the-wake-trial
---
## Problem
A build parked at a usage limit is continued by GitHub's timers when nothing else is running. They rarely fire, so a quiet night can leave it waiting for hours.

## Evidence
Inputs: actual. GitHub's own list of runs from 26 December 00:00 IST to 27 December 04:00 IST, and the trial's 16 log rows. One full day only, a Saturday; the trial goes on to 1 January.

**Fired and expected, 26 December, 00:00 to 24:00 IST (measured)**

| Timer | Fired | Expected | Longest gap |
|---|---|---|---|
| build-now, twice an hour and at 02:00 | 5 | 49 | 6 h 51 min |
| schedule, hourly and the day's posts | 7 | 27 | 6 h 09 min |
| wake-trial, every ten minutes | 4 | 144 | 6 h 38 min |
| usage | 6 | 10 | 8 h 58 min |
| failure-replay | 3 | 8 | 8 h 49 min |
| learnings-check | 3 | 8 | 7 h 27 min |
| readiness, 18:00 | 1 | 1 | came at 23:19, 5 h 19 min late |

- By hour, all timers together: none fired from 08:00 to 12:00, nor in the hours starting 01:00, 13:00, 21:00 and 22:00. The most in one hour was three.

**What a parked build would have waited (measured on those runs)**

| Night | With the builds and merges that really ran | build-now and schedule timers alone | If all seven timers checked the queue |
|---|---|---|---|
| 26 Dec, 00:00 to 07:00 | 12 min | 2 h 44 min | 1 h 21 min |
| 27 Dec, 00:00 to 04:00 | 44 min | 2 h 47 min, still open at 04:00 | 2 h 20 min |

The first column was short only because the queue was full of test builds. By day the timers alone left 5 h 38 min.

**The order of the queue adds its own wait (measured, one case).** build-20261226-015109-midday-2026-12-25-v2 was due at 07:30 and was set to wait by hand; that was saved at 09:25. It started at 15:23, while builds ran one after another all day. waiting() puts every pending request before a parked one whose time has come, even a newer one from the same kind of sender.

- The trial's 16 rows show no difference from the engine's own view.

## Root cause
GitHub drops most timer events. No number of them gives a limit on the wait. And a parked request goes to the back when its time comes.

## Reproduction
The list of runs since 25 December 18:30 UTC, counted by workflow and event; numbers in the benchmark file.

## Recommendation
Two small changes, no model and no recurring chat:
1. **Let the timer you already have wait for parked builds too.** cover-timer.yml sleeps until a cover pick falls due and then starts build-now. When a run ends with a request that has a future retry_at, start that same timer, and let it sleep until the earliest of the two times. Its job limit is 150 minutes now. Raise it to 350, sleep 330 minutes at most, then start itself again if the time is further off. GitHub stops a job at six hours.
2. **In waiting(), rank a parked request whose time has come with the pending ones, oldest first.** The day's scheduled posts still go before those a chat queued.
Keep the timers as the second line. Do not add more of them: even all seven together left 2 h 20 min.

## Expected improvement
Estimated: the wait falls to a few minutes after the retry time, plus the build that is running then (most took 5 to 25 minutes). No tokens. The sleeping job costs nothing while the repository is public.

## Risks
If the start of the timer fails or its machine dies, the wait is as today. A private repository would pay for the sleeping minutes. This day had far more builds than usual, so other days need reading too: a second report after 1 January.

## Offline test results
None: nothing was changed. The two changes are described, not built. Say so here if Account 2 should build them; a workflow file is outside what we may change ourselves.

## Related
A1-20261225-read-the-first-days-of-the-wake-trial.
