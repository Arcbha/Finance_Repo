# TRANSITIONS: house vocabulary (learned from 11 references: ig-DfSrDF-Riau, ig-DfbUZW6Cw1U, x-sol-launch-1m, ig-DfWHoQrDbSZ, ig-DfEBI1SFOQS, ig-DdwCXaQIHNU, ig-DZCwPojB6lI, ig-DUkha9OjG4K, ig-Dcs-MiOpO2V, ig-Cygo_jHLKMa, ig-DdEjvN9OvjX)

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Curves are `E.bez(x1,y1,x2,y2)`; durations in seconds. Source of truth for numbers: `studio/easing-library.json`
(spec.md fits outrank the automatic fit). Evidence is frame reads at 15 fps; the editor wants ease in-out, never robotic (T32).
Evidence: fits off the videos + sheets; ig-DfEBI1SFOQS has a motion/spec.md. Learned 2026-11-10.

## Principle
- Nothing moves at one speed. Default family is an expo/quint ease-OUT: leaves instantly, lands soft. Gentle ease-in-out only for moves that start and end at rest. [all three]
- Durations are not constant: chips/words 0.13-0.27, panels/cards 0.27-0.45, heroes/zooms 0.5-0.9, glides 0.7-1.5. Same-kind moves in a reel should still share one curve. [all three]
- Hold after landing: a still read of 0.5-1.2 s follows a move or zoom; ambient drift only (linear is allowed ONLY for ambient drift/rotate). [x-sol-launch-1m, ig-DfSrDF-Riau]

## Craft rules (editor carousel; 'remove the AI-ness')
- No named presets as defaults: the blanket `power3.out` / 0.6 s / `{y:24,opacity:0}` / 0.08 stagger is the AI look. No single global ease, duration or stagger in reel-local shots; each move names its own `E.bez`. [ig-DfWHoQrDbSZ]
- A curve per property on the same element: position gets `land`/`heavy`, scale a softer `E.bez(.2,0,0,1)` over +30 % time, opacity a short `E.bez(.4,0,.2,1)` at ~50 % of the position time (opacity finishes before position lands). [ig-DfWHoQrDbSZ]
- Three house curves (read off the carousel's slide 06 graph, by eye): `land` `E.bez(.08,.55,.2,1)` fast-out settle (default entrance, chips, cards); `heavy` `E.bez(.65,0,.3,1)` slow start, late acceleration, firm stop (big panels, hero, camera); `whip` `E.bez(.8,0,.2,1)` steep S (scene wipes, fast re-frames, 0.3-0.6 s). power3.out dotted on the same graph sits between land and linear: avoid as a blanket. [ig-DfWHoQrDbSZ]
- Duration from distance and weight: `dur = 0.18 + 0.00018 * px + 0.15 * size`, size 0 chip / 0.5 card / 1 hero-panel, clamp 0.13-1.0 s (80 px chip ~0.2 s; 500 px card ~0.36; 1200 px hero ~0.55 + lands slower). Heavier or farther = longer. [ig-DfWHoQrDbSZ, ig-DfbUZW6Cw1U, x-sol-launch-1m]
- Exits are quicker than entrances: 60-70 % of the matching entrance duration, ease-in. [ig-DfWHoQrDbSZ]
- A lead and its reactions at uneven offsets: the lead moves first, never an even `each`. Inside ONE group (the bars of one chart, the words of one line) followers trail by 0.04-0.14 s at irregular gaps (e.g. 0, .06, .13, .17); between SEPARATE elements (a card row reacting to a button) the delay is the pacer's: PACING.md rule 3, 0.2-0.8 s. [ig-DfWHoQrDbSZ]
- Holds stay alive: after landing, a 0.5-1.2 s hold keeps a 1-3 % drift/scale or ambient motion; never a frozen frame. [ig-DfWHoQrDbSZ]

## Named curves (write the `label` in notes; a vocabulary, not a template - invent a new one when the story asks)
| label | E.bez | for | dur |
|---|---|---|---|
| glide-settle | .2,0,0,1 | default entrance, word, card | .13-.6 |
| snap-land | .08,.55,.2,1 | chips, cards, fast-out soft landing | .2-.6 |
| whip-land | .16,1,.3,1 | whole-screen camera-whip landing after a cut | .13-.4 |
| edge-arrive | .24,.26,.18,1 | pieces from off-frame edges | .4-.45 |
| line-slide | .25,.8,.25,1 | masked line replaces line | .2-.3 |
| quick-standard | .4,0,.2,1 | strike/line draw, small wipes | .07-.3 |
| camera-dive | .54,0,.44,1 | symmetric camera/zoom | .5-.9 |
| heavy-stop | .65,0,.3,1 | big panels, hero; slow start, firm stop | .5-1.0 |
| whip-wipe | .8,0,.2,1 | scene wipes, fast re-frames | .3-.6 |
| launch-arc | .87,0,.13,1 | anything launched across the frame, expo in-out (curve only — a travelling dot/comet leader is a reference motif, off-limits) | .2-.3 |
| gather-exit | .5,0,.8,.4 / fit .625,.2,.775,.675 | exits | .1-.5 |
| accel-push | .32,0,.67,0 | an accelerating push into a cut | .13-.3 |
| impact-pop | .34,1.3,.64,1 | one impact element, 2 % overshoot | .1-.2 |
| soft-s / fast-out / quick-out / chip-out | fitted in easing-library.json | generic in-out / out; chips .13-.17 | see json |
[ig-DfEBI1SFOQS, ig-DfWHoQrDbSZ, x-sol-launch-1m, ig-DfbUZW6Cw1U and the auto fit over all 11]

## Hook timing grammar (measured from ig-DfEBI1SFOQS, ig-DdEjvN9OvjX, ig-Cygo_jHLKMa, ig-Dcs-MiOpO2V — timing only, never their moves)
- A hook beat steps every 0.07-0.13 s, peaks once (`impact-pop` or a hard stop, ≤ 0.2 s), then holds a live read of 0.3-0.5 s; the next beat is led by whatever the design language makes the leader (light, focus, a hand, a scroll) — never a travelling dot/comet, a splat or a slam-and-flash (those are the references' own moves; studio/hook-registry.json). [ig-DfEBI1SFOQS]
- Beat exits accelerate out (`accel-push`, 60-70 % of the entrance time) into the next scene; never a dissolve. [ig-DfEBI1SFOQS, ig-Cygo_jHLKMa]
- Letter reveals trail 0.035-0.05 s per letter, 2-3 letters per frame, clip-from-bottom with `E.bez(.25,.1,.25,1)`. [ig-DfEBI1SFOQS]
- Cut-cadence variant: a talking-head cut every ~1 s with a label + stacked asset collage popping in on the cut and no eased move at all; legal ONLY inside a kinetic beat, and each pop sits on a 0.3 s still. [ig-DdEjvN9OvjX]
- Short reels (7-15 s) are 0.07-0.2 s chip moves, median 0.15 s, mostly ease-out/ease-in, little in-out; hero stacks of decorative type slide on 0.4-0.9 s `heavy-stop` with a 0.6 s read. [ig-Dcs-MiOpO2V, ig-Cygo_jHLKMa, ig-DUkha9OjG4K, ig-DZCwPojB6lI]
- Overshoot: now evidenced (`impact-pop`; 23 % of moves in ig-DZCwPojB6lI): still one hero/impact per beat, max one soft bounce. [ig-DfEBI1SFOQS, ig-DZCwPojB6lI]

## Entrance (word, chip, card, plate)
- Curve `land` or `E.bez(.2,0,0,1)` (≈ expo-out). Duration 0.13 (word/blur-in) · 0.27 (card, scale .92→1) · up to 0.6 (hero). [ig-DfbUZW6Cw1U, ig-DfSrDF-Riau]
- Text lines that replace each other: slide from +-100% of the line inside a mask, `E.bez(.25,.8,.25,1)`, 0.20-0.27 s, old row leaves upward over 0.2 s as the new one arrives (overlap, not stop-start). [ig-DfbUZW6Cw1U]
- Clutter/asset pieces from off-frame edges: `E.bez(.24,.26,.18,1)`, 0.40-0.45 s, metronome stagger 0.33 s (or 0.06-0.1 s for kinetic stacks). [x-sol-launch-1m]
- Entrance never travels upward into place (AGENTS visual rule); enter from below the mask edge only inside a line mask.

## Exit
- Ease-IN, 60-70 % of the entrance: `E.bez(.5,0,.8,.4)` (rise-then-gather), 0.10-0.2 s. Rows that are replaced exit upward at 0.2 s. Clearing a whole text block may be an opacity 1→0 over 2 frames (0.13 s). [ig-DfbUZW6Cw1U, x-sol-launch-1m]

## Scene hand-off
- Primary: overlap, not stop-then-start. Outgoing and incoming share >= 0.1 s; `E.bez(.4,0,.2,1)` (standard) for position/wipe, `E.bez(.54,0,.44,1)` for symmetrical in-out camera moves 0.5-0.9 s. [ig-DfSrDF-Riau, x-sol-launch-1m]
- Hold the departing statement >= 0.7 s still, then hand off on one frame with typography continuing (same face, x0.77 size, white→yellow subtitle). [x-sol-launch-1m]

## Snap (kinetic, deliberate cut)
- A cut is allowed only inside kinetic beats, on a word, and followed by a 3-frame settle: scale 1.07→1.01→1.0 with `E.bez(.2,0,0,1)` over 0.13 s. [x-sol-launch-1m]
- Strike/line draws: `E.bez(.4,0,.2,1)`, 0.07-0.13 s. Pop in/out subtitles: no ease, but they sit on a still. [ig-DfbUZW6Cw1U]

## Zoom / camera push
- Zoom in ln(scale) space: `scale = exp(lnS * E.bez(...))`. Dive: `E.bez(.54,0,.44,1)` over 0.8-0.9 s then hold 1.2 s. Accelerating whole-line zoom into a cut: `E.bez(.60,0,1,.50)`, 0.5 s. Slow push on stills: `E.bez(.25,.1,.25,1)` (ease), <= 3%. [x-sol-launch-1m, ig-DfSrDF-Riau]
- Line glide while words append: `E.bez(.21,.99,.39,.86)` (long ease-out, 0.7-1.5 s) or `E.bez(.21,.18,.20,.87)` 0.67 s. [x-sol-launch-1m]

## B-roll in/out
- In: card fade+scale .92-1 `glide-settle` 0.27 s. Out: 0.13-0.2 s ease-in or a cut on a word in a kinetic beat. [ig-DfbUZW6Cw1U]

## Draw / wrap (ribbons, strokes)
- `E.bez(.25,.1,.25,1)` for the arc 0.27 s, then `E.bez(.4,0,.2,1)` for the continuation, starting with 0 ms gap. [ig-DfSrDF-Riau]

## Overshoot
- Allowed for one hero/badge/impact per reel: `impact-pop` .34,1.3,.64,1 over 0.13 s, or the icon hop (`E.bez(.2,0,.4,1)` up, `E.bez(.5,0,.8,.4)` down, 0.67 s) via E.eBack; max one soft bounce. [ig-DfEBI1SFOQS, x-sol-launch-1m]

## Gates (easing-library.json)
- linear share <= 15 %, cuts outside kinetic <= 3, duration CV >= 0.25 (refs 0.22-0.94), >= 2 curve classes, 60 % of moves within 0.08 of a library curve.

## Link-learned rules (hand-read from editor-linked skills; distilled, not copied; MIT licences; nothing installed)
- Exit = 65-75 % of the matching entrance, same curve family for the pair; the hand-off overlaps 100-150 ms. Matches our 60-70 % rule, keep. [link: https://github.com/LottieFiles/motion-design-skill]
- Duration scales with distance: 50 px 0.8x, 100 px 1.0x, 200 px 1.3x, 400 px 1.6x, full screen 1.8-2.0x of the base (check against `0.18 + 0.00018*px + 0.15*size`). [link: https://github.com/LottieFiles/motion-design-skill]
- Material sets overshoot and tempo: paper/cards 3-5 % at 1.0x, rubber 15-25 % at 0.8x, glass/rigid 0 %, fluid 5 % at 1.5x. Use for a hero's overshoot budget (success 5-10 %, feedback 2-5 %, celebration 15-25 %). [link: https://github.com/LottieFiles/motion-design-skill]
- Stagger: 3+ elements, only 1/3 moving at once; element 1 settles as element 3 starts; one easing family across the group, vary only start time. Whole stagger under 0.5 s (reels: 0.4 s for 6-8 items, at uneven gaps per the craft rule). [link: https://github.com/LottieFiles/motion-design-skill]
- Counter-motion: hero slides right, background drifts left at 20-30 % speed; depth by speed fg 1.0 / mid 0.5 / bg 0.2. No move travels more than 1/3 screen without an intermediate beat (direction/speed change). [link: https://github.com/LottieFiles/motion-design-skill]
- Stillness 0.1-0.2 s after a resolved move before new motion starts (inside a hold keep the 1-3 % drift). [link: https://github.com/LottieFiles/motion-design-skill]
- Built-in ease-out is too weak: use `quint-strong` `E.bez(.23,1,.32,1)` for entrances and `strong-in-out` `E.bez(.77,0,.175,1)` for on-screen moves; `drawer-settle` `E.bez(.32,.72,0,1)` for sliding sheets. [link: https://emilkowal.ski/skill]
- Never scale from 0: entrances start 0.92-0.97 + opacity 0 (we already use .92); transform-origin at the thing that caused it, centre only for hero panels. [link: https://emilkowal.ski/skill]
- Blur masks a crossfade that still reads as two objects: 2-6 px blur (under 20) across the overlap, opacity 0.7 at the midpoint. Try before lengthening a dissolve. [link: https://emilkowal.ski/skill]
- Asymmetric timing: slow on the deliberate phase, snappy on the response (reel: slow build to the number, 0.13-0.2 s hit). [link: https://emilkowal.ski/skill]
- Frequency gate does not transfer (video is seen once): his "under 300 ms, never ease-in" is for UI; for reels exits keep ease-in (gather) and heroes may run 0.5-1.0 s. [link: https://emilkowal.ski/skill]
- Springs (`duration 0.5, bounce 0.1-0.3` or stiffness 250-350/damping 18-24; bouncy 150-250/10-15) are physics, a pure function of t when solved analytically; until E.spring exists approximate with `paper-bounce`/`E.eBack`. See requests.md. [link: https://emilkowal.ski/skill, https://github.com/LottieFiles/motion-design-skill]
- Scrub = a function of t: GSAP ScrollTrigger `scrub` / `pin` map progress p=P(t,a,b) onto a timeline, which is how our shots already work. Transfers as grammar only: `scrub:1` lag = a trailing smoothing of the driver (follower reads p one beat late, 0.1-0.3 s), and `pin` = a section held still while a timeline plays (our long-hold + inner motion). Nothing to install. [link: https://gsap.com/scroll]
