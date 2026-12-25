---
id: A1-20261225-name-invented-text-or-scenery-in-a-bought-cover-clip
title: Name invented text or scenery in a bought cover clip
area: engine/poster.py
severity: P1
main_commit: 0e16b149
status: open
created: 2026-12-25T18:16:34+00:00
---
## Problem
A bought cover clip (Seedance) can add things the approved still never had: fake lettering, a sky, a meadow. The motion checks (loop cuts, share of frames moving, motion under the words) judge only movement, so such a take is refused for the wrong reason or, if its motion happens to pass, accepted. No check names the invented content itself.

## Context
Saved case: studio/posters/evening-2026-12-21-v4-cover/ (poster.png is the approved still, loop.mp4 the bought take, loop.json the cut measurements, loop-strip.jpg a strip). That take invented a meadow, a sky and nonsense lettering behind the headline; both loop cuts were refused on motion grounds and the post ended with a still cover. Cut logic: poster.py composite_clip / loop_cut. Tesseract is available on the GitHub runner and in the rehearsal environment.

## Acceptance
A free, deterministic function (no model call) that, given the approved still and a clip, reports (a) text-like regions in clip frames that are absent from the still (OCR words or text-shaped components), and (b) large regions whose content departs from the still outside the subject's expected motion (for example a structural similarity or colour-histogram map per tile). On the saved Pernod take it flags both the lettering and the new scenery; on at least three accepted clips from other saved posters under studio/posters/*/loop.mp4 it flags nothing. Tests with those cases, run time under 30 s.

## Limits
No change to existing motion thresholds or to which cuts are accepted until the measurement is reviewed here. No paid call, no new dependency beyond what the engine already installs. The verdict is reported beside the motion checks, not wired into a stop.
