---
id: A2-20261226-five-first-plans-went-back-to-sol-for-faults-that-were-none
title: Five first plans went back to Sol for faults that were none, and closing lines are compared with the wrong posts
area: engine/follow.py, engine/editorial_coordinator.py, engine/edition.py
severity: P1
category: token-efficiency
main_commit: c831bb7b1f655ee72dfba99d393924616850ad5c
status: open
created: 2026-12-26T10:57:48+00:00
updated: 2026-12-26T10:57:48+00:00
revision: 1
---
## Problem
Two things, found while listing why first plans still buy a second Sol call on pull request 765.
1. The list of "last posts" that a closing line may not repeat is wrong on GitHub. A post without `postDate` takes the time of its file, and a fresh checkout stamps every file with today. 53 of 107 posts have no `postDate`, so posts from November fill the 15 places and recent ones fall out. This refuses good lines, lets repeated ones through, and shows Sol the wrong list to avoid.
2. Right figures and a cover line that the cover call rewrites are refused.

## Evidence
- Let through: midday-2026-12-26-v5 closes on "Follow The Rupee Magazine for where IPO money goes." The day before, midday-2026-12-25-v4 closed on "… to see where IPO money goes.", word for word the line of evening-2026-12-24-v2. Those last two are finished posts.
- Refused: premarket-2026-12-24-v2 "for the next market open" echoed trump-tariff-exporters of 26 November. premarket-2026-12-18-v2 echoed a post that had died before any reader saw it.
- "₹92.93 per dollar" was refused because the fact writes "92.93 per dollar" (evening-2026-12-24-v4).
- "a record ₹1.93 lakh crore" was refused because the fact also names "the previous record of ₹1.76 lakh crore" (midday-2026-12-26-v6).
- "Back pay could cost 0.3% of GDP" was refused because "0.2% of GDP annualised plus 0.3% from arrears" was read as GDP owning the 0.3% (midday-2026-12-19-v3).

## Reproduction
`OMP_NUM_THREADS=1 python3 replay_first_plans.py <repository copy>`. No calls. before-pr765.txt and after.txt hold both runs.

## Root cause
follow.history() sorted by file time when `postDate` is missing. The owner check ties a figure to the nearest word without reading "previous" or "plus". The number check compares a rate with and without its sign as two numbers. The plan's cover headline is held to a rule that the cover call's own headline is held to again (E-228).

## Recommendation
Apply plan-false-refusals.patch, alone or after last-slide-word-over.patch.
- A post's day comes from postDate, else its name, else the follow ledger, else its job's start. A dead post takes no line.
- The three figure readings above are put right.
- "The headline names nothing a reader can check" on slide 1 becomes a note, as a long cover dek already is. A wrong figure on the cover still goes back.

## Expected improvement
Measured offline on pull request 765 with both patches: 28 of 33 saved first plans need no second call, 22 before and 23 with last-slide-word-over alone. Freed here: evening-2026-12-24-v4, midday-2026-12-19-v3, midday-2026-12-26-v6, premarket-2026-12-18-v2, premarket-2026-12-24-v2. A second call costs 7,251 to 12,511 tokens.
Estimate: 6 of 33 plans at about 9,000 tokens is about 1,600 tokens a post on average. Unproven in a paid build.
Still sent back, 5: two real repeats of the IPO closing line, two with a date or figure no cited fact holds, one without a picture plan.

## Risks
- The echo check now sees recent posts, so a line that used to slip through can cost a call or fail at the render. Sol now gets the right list to avoid, which should make that rare. None of the 12 finished "ready" posts changes its verdict.
- Opus gets a vaguer cover line on some posts. Its own headline is still held to the rule.
- A freed plan leaves its long deks to the slide words call. The replay does not show that this call then passes, because its answers would be new.

## Offline test results
Actual inputs: 33 saved first plans, 12 finished posts. Synthetic inputs: 7 new tests, among them figures that must still be refused. Full engine tests on pull request 765 with both patches: 2,205 passed, 10 skipped, none failed.

## Related
E-228, E-263, E-464, E-515, E-524, A2-20261225-most-second-planner-calls-fix-faults-that-code-or-the-slide
