# TRANSITIONS: house vocabulary (learned from ig-DfSrDF-Riau, ig-DfbUZW6Cw1U, x-sol-launch-1m)

Curves are `E.bez(x1,y1,x2,y2)`; durations in seconds. Source of truth for numbers: `studio/easing-library.json`
(spec.md fits outrank the automatic fit). Evidence is frame reads at 15 fps; the editor wants ease in-out, never robotic (T32).
Note: the clip.mp4 files were LFS pointers when this was learned, so hand-off strips were not viewed; sheets + motion/spec.md only.

## Principle
- Nothing moves at one speed. Default family is an expo/quint ease-OUT: leaves instantly, lands soft. Gentle ease-in-out only for moves that start and end at rest. [all three]
- Durations are not constant: chips/words 0.13-0.27, panels/cards 0.27-0.45, heroes/zooms 0.5-0.9, glides 0.7-1.5. Same-kind moves in a reel should still share one curve. [all three]
- Hold after landing: a still read of 0.5-1.2 s follows a move or zoom; ambient drift only (linear is allowed ONLY for ambient drift/rotate). [x-sol-launch-1m, ig-DfSrDF-Riau]

## Entrance (word, chip, card, plate)
- Curve `E.bez(.2,0,0,1)` (≈ expo-out). Duration 0.13 (word/blur-in) · 0.27 (card, scale .92→1) · up to 0.6 (hero). [ig-DfbUZW6Cw1U, ig-DfSrDF-Riau]
- Text lines that replace each other: slide from +-100% of the line inside a mask, `E.bez(.25,.8,.25,1)`, 0.20-0.27 s, old row leaves upward over 0.2 s as the new one arrives (overlap, not stop-start). [ig-DfbUZW6Cw1U]
- Clutter/asset pieces from off-frame edges: `E.bez(.24,.26,.18,1)`, 0.40-0.45 s, metronome stagger 0.33 s (or 0.06-0.1 s for kinetic stacks). [x-sol-launch-1m]
- Add blur 12 px → 0 on 0.13 s with `E.bez(.5,1,.89,1)` for word arrival. [ig-DfSrDF-Riau]
- Entrance never travels upward into place (AGENTS visual rule); enter from below the mask edge only inside a line mask.

## Exit
- Ease-IN, shorter than the entrance: `E.bez(.5,0,.8,.4)` (rise-then-gather), 0.10-0.2 s. Rows that are replaced exit upward at 0.2 s. Clearing a whole text block may be an opacity 1→0 over 2 frames (0.13 s). [ig-DfbUZW6Cw1U, x-sol-launch-1m]

## Scene hand-off
- Primary: overlap, not stop-then-start. Outgoing and incoming share >= 0.1 s; `E.bez(.4,0,.2,1)` (standard) for position/wipe, `E.bez(.54,0,.44,1)` for symmetrical in-out camera moves 0.5-0.9 s. [ig-DfSrDF-Riau, x-sol-launch-1m]
- Ground change between very different scenes: a 1-frame silhouette/mask flash (colour inverse of the next ground), never a dissolve. [ig-DfSrDF-Riau]
- Hold the departing statement >= 0.7 s still, then hand off on one frame with typography continuing (same face, x0.77 size, white→yellow subtitle). [x-sol-launch-1m]

## Snap (kinetic, deliberate cut)
- A cut is allowed only inside kinetic beats, on a word, and followed by a 3-frame settle: scale 1.07→1.01→1.0 with `E.bez(.2,0,0,1)` over 0.13 s. [x-sol-launch-1m]
- Strike/line draws: `E.bez(.4,0,.2,1)`, 0.07-0.13 s. Pop in/out subtitles: no ease, but they sit on a still. [ig-DfbUZW6Cw1U]

## Zoom / camera push
- Zoom in ln(scale) space: `scale = exp(lnS * E.bez(...))`. Dive: `E.bez(.54,0,.44,1)` over 0.8-0.9 s then hold 1.2 s. Accelerating whole-line zoom into a cut: `E.bez(.60,0,1,.50)`, 0.5 s. Slow push on stills: `E.bez(.25,.1,.25,1)` (ease), <= 3%. [x-sol-launch-1m, ig-DfSrDF-Riau]
- Line glide while words append: `E.bez(.21,.99,.39,.86)` (long ease-out, 0.7-1.5 s) or `E.bez(.21,.18,.20,.87)` 0.67 s. [x-sol-launch-1m]
- Camera jitter or stepped-15Hz zoom only as a deliberate flicker burst. [x-sol-launch-1m]

## B-roll in/out
- In: card fade+scale .92→1 `E.bez(.2,0,0,1)` 0.27 s; ground fill 0.27 s. Out: 0.13-0.2 s ease-in, or hard cut on a word inside a kinetic beat. [ig-DfbUZW6Cw1U]

## Draw / wrap (ribbons, strokes)
- `E.bez(.25,.1,.25,1)` for the arc 0.27 s, then `E.bez(.4,0,.2,1)` for the continuation, starting with 0 ms gap. [ig-DfSrDF-Riau]

## Overshoot
- No learned reference actually overshoots in the fits; allowed only for one hero/badge per reel (icon hop: `E.bez(.2,0,.4,1)` up, `E.bez(.5,0,.8,.4)` down, 0.67 s) via E.eBack, max one soft bounce. [x-sol-launch-1m]

## Gates (easing-library.json)
- linear share <= 15 %, cuts outside kinetic <= 3, duration CV >= 0.25 (refs 0.54-0.94), >= 2 curve classes, 60 % of moves within 0.08 of a library curve.
