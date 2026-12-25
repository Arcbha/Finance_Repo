---
id: A1-20261225-rehearse-later-stages-for-a-post-that-was-never-rendered
title: Rehearse later stages for a post that was never rendered
area: engine/rehearse.py
severity: P1
main_commit: 0e16b149
status: open
created: 2026-12-25T18:16:36+00:00
---
## Problem
`rehearse.py <slug> --redo <stages>` is the free run of the exact next build request, required before every paid build. For a post that stopped before render (for example at facts or slides), it ends with "no exports in out/ — render first" (raised in engine/cold_read.py), so the later stages, where most paid stops happen, cannot be rehearsed until money has been spent on pictures.

## Context
Seen on postmarket-2026-12-16-v2 (25 Dec): `--redo slides` crashed there; copy_contract.py was used instead and only checks words. engine/dry_run.py already renders with stand-in pictures before any purchase. The stand-ins for Opus, Seedream, Seedance and Sonnet live in rehearse.py.

## Acceptance
For a saved post with no out/ exports, `rehearse.py <slug> --redo slides` (and `--redo facts` where saved facts exist) runs through render, review stand-in and certify to done or to the first real stop, using stand-in pictures, and buys nothing (network blocked in the test). A test on one saved post that has no exports, and the existing rehearsal suite still passing.

## Limits
Stand-in exports never leave the rehearsal's scratch copy and never reach studio/carousels or previews. The real render path and its checks are unchanged.
