# v2 vs reference (@anugrahthegoat "Launch videos should look like Netflix Trailers", 13.4 s) — 2026-11-23

Measured with engine/pacing_check.py --video and engine/transition_check.py --video on all three files.

| metric | reference | v1 | v2 | house gate | v2 |
|---|---|---|---|---|---|
| hits per 10 s | 20.1 | 22.0 | 17.3 | — | ≈ ref |
| hook energy (0–3 s ÷ median) | 1.45 | 1.12 | 2.37 | ≥ 0.51 | ✓ |
| energy contrast (p80/p20) | 26.0 | 1.85 | 4.15 | 2–15 (ref is above the house ceiling: stop-start) | ✓ |
| still seconds | 29 % | 0 % | 7 % | ≤ 20 % | ✓ |
| calm reads | 1 | 0 | 2 (3.8 s, 14.1 s) | ≥ 1 | ✓ |
| longest gap between hits | 1.75 s | 0.87 s | 1.53 s | ≤ 1.5 s | ≈ (frame-0 hold of the hook) |
| median move | 0.54 s | 0.20 s | 0.30 s | — | closer |
| hard cuts outside kinetic beats | 8 (+ datamosh) | 1 | 1 (5.83, on the beat) | — | ✓ |
| linear moves | 0 | 1 | 1 (the 4.42 datamosh, 3 frames) | 0 | glitch, by design |
| curve mix | ease-in 62 % · in-out 12 % · out 25 % | — | in 21 % · in-out 43 % · out 29 % | — | pushes ease-in into cuts |
| energy arc | front-loaded, decays to a still end | flat | front-loaded (7.0 at frame 0, peaks 13 / 25 at the turn and the drop), decays to 0.2 | — | ✓ |

## Learned from the reference (grammar, not shots)
- Real, naturally lit footage under the type; every shot has a camera move (push / pull / truck / whip).
- Small upper line + big lower line (here Inter Tight 600 lowercase + Zodiak italic, mint), revealed word by word / letter by letter.
- A selection bracket that locks on and types (here on Huang, with a block cursor).
- A tilted perspective chart with a lens flare at its head (here a 3D floor with camera crane/dolly/swing).
- 2–3-frame datamosh cuts (two), one white flash on the drop, the rest eased hand-offs (push-through, dolly-through, whip, light wipe, dissolve).

## Fixed from v1 (editor 2026-11-23)
pacing (front-loaded arc, reads), kinetic type (two-font pair, staggered reveals), easing (bezier set: quint-out entries, in-out cameras,
ease-in pushes into cuts, 0.6–0.8 s entrances), camera angles (3D chart crane/dolly/swing, dutch slam-zoom hook, truck, pull-back),
B-roll (real footage + Commons photos, no duotone), lighting (no glow on type, no grain, no scanlines; natural grade + soft vignette).

## Not verified here
Listen test (music mix at −14 LUFS) — needs the editor's ears.
