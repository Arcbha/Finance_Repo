# ig-DfbUZW6Cw1U motion spec (15 fps, 480x854 frames; source 30 fps). Beat windows read from motion/sheets/{caps,strike}.
Colours: green #133126 · cream card #FBFAF6 · strike/accent red-orange ~#B5483A · gold ~#B08D4F (eyeballed).
Easings below are estimates fitted from 2-4 frame moves (66 ms resolution); treat as E.bez approximations, not exact.

## Beat A: caps word-replace on PiP card (0.00–2.93 s)
| element/prop | trigger | start | dur | from -> to | easing | stagger | cadence | still read |
|---|---|---|---|---|---|---|---|---|
| card ground | cut-in at t=0 | 0.00 | 0.27 | video-only tile (transparent ground) -> green #133126 fills tile | E.bez(0.2,0,0,1) | - | - | - |
| card position | static | - | - | x 4%, y 15% of frame, ~40% W x 41% H, radius ~3% W | - | - | - | holds whole beat |
| line "EDIT" (swap 2) | word | 0.27 | 0.27 | y +100% of line (below mask) -> 0, opacity 0->1 | E.bez(0.25,0.8,0.25,1) | - | - | 0.27 hold then next |
| lines "A SINGLE" | word | 0.67 | 0.27 | y -100% -> 0 (slides down from top), replaces I DIDN'T/EDIT, old row exits up 0.2s | E.bez(0.25,0.8,0.25,1) | - | +0.40 s | held 0.53 s |
| line "SECOND" | word | 1.20 | 0.27 | y +100% -> 0 (rises) 2nd row | E.bez(0.25,0.8,0.25,1) | - | +0.53 s | 0.27 |
| line "OF THIS" | word | 1.47 | 0.20 | top row replaced in place (A SINGLE out up, OF THIS in from top) | E.bez(0.25,0.8,0.25,1) | 0.0 | +0.27 s | 0.26 |
| line "VIDEO." | word | 1.73 | 0.27 | bottom row replaced (SECOND out up, VIDEO. in from below) | E.bez(0.25,0.8,0.25,1) | - | +0.26 s | held 0.34 |
| "Claude" serif italic cream | word | 2.07 | 0.13 | both caps rows clear (opacity 1->0 in 2 frames) -> serif at card top, scale 0.96->1 | E.bez(0.2,0,0,1) | - | +0.34 s | 0.33 |
| "did." serif italic gold | word | 2.40 | 0.13 | opacity 0->1, same baseline, inline after Claude | E.bez(0.2,0,0,1) | - | +0.33 s | holds to 4.2 |
Type: caps = heavy condensed grotesk, cap-height ~4% frame H, row width ~31% frame W (~80% of card); serif line ~7% W per em, ~35% frame W wide. Card video inside plays under text with 55% green scrim.

## Beat B: price-strike receipt (4.27–6.00 s)
| element/prop | trigger | start | dur | from -> to | easing | stagger | cadence | still read |
|---|---|---|---|---|---|---|---|---|
| receipt card | word "for/this" (spoken "selling this") | 4.27 | 0.27 | opacity 0->1, scale 0.92->1, anchored over card's lower half (x 5-43% W, y 33-47% H) | E.bez(0.2,0,0,1) | - | - | holds 0.8 s |
| "$97" serif cream-on-card | with card | 4.27 | 0.27 | same as card | same | 0.07 s after card | - | - |
| gold "97" kinetic subtitle | word "97 bucks" | 4.4 | 0.13 | pops at caption baseline (y 66% H), gold serif italic | E.bez(0.2,0,0,1) | - | - | to 5.2 |
| strike line | word "giving" | 5.20 | 0.07-0.13 | scaleX 0 -> 1 left to right across $97, red-orange ~2px at 480 W | E.bez(0.4,0,0.2,1) | - | - | 0.13 |
| "free" overprint | word "free" cadence | 5.33 | 0.07 | opacity 0->1 over struck digits, slight y -2%, same serif italic | E.bez(0.2,0,0,1) | 0.13 s after strike | - | holds to 5.9 |
| card exit | hard cut at 6.0 s (camera reframes) | 5.93 | 0.27 | opacity 1->0 with the poster card | linear | - | - | - |
Read: two quick moves 0.13 s apart (strike, free) after a 0.8 s still, i.e. the number sits calm, then the verdict lands in 2-3 frames.
