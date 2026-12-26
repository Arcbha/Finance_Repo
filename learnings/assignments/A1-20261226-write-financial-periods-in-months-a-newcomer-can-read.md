---
id: A1-20261226-write-financial-periods-in-months-a-newcomer-can-read
title: Write financial periods in months a newcomer can read
area: engine/settle_words.py, engine/slide_build.py
severity: P2
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:20+00:00
---
## Problem
"H1FY27", "Q3 FY27" and "FY20" stand on slides without saying which months they mean. Readers stop on them, and each such question can cost another paid review.

## Context
Cases: evening-2026-12-24-v2 slide 4 and midday-2026-12-17-v2 slide 7. The Indian financial year runs from April to March, but a company can use another year. E-454 keeps the capitals of "FY2028-29".

## Acceptance
Code writes "April to September 2026" where the fact's own period allows it and the slide has room, and leaves the text alone otherwise. All claim checks still pass, no figure changes, no slide goes over its word limit. List every change over all saved posts.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Trade words are being changed by another thread (studio/glossary.json, engine/clear_copy.py), so leave those two files alone.
