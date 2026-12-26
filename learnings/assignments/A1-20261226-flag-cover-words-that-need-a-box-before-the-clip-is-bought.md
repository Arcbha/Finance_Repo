---
id: A1-20261226-flag-cover-words-that-need-a-box-before-the-clip-is-bought
title: Flag cover words that need a box before the clip is bought
area: engine/poster.py, engine/compose.py
severity: P1
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:09+00:00
---
## Problem
A cover whose words need a box behind them usually gets its paid clip refused: 3 of 4 such covers, against 1 of 14 without a box. Since the evening of 25 December, 7 builds stopped at the clip stage, after about 100,000 tokens each.

## Context
Files: engine/poster.py, engine/compose.py, and the saved covers in studio/posters. The stop is the `loop` stage in studio/post-tokens.json. E-483 to E-485, E-489 and E-494 changed nearby code on 26 December, so start from current main.

## Acceptance
Code flags those covers from the still picture alone, before a clip is bought, and names a layout already in the engine that avoids the box. The verdict on the other 14 saved covers doesn't change. Also list the cause of each of the 7 clip stops, and say which of them this flag would have caught.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. No colour of your own and no drawn illustration; no cover rule gets looser.
