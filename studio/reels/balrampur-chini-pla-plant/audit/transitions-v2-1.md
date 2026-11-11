# transitions v2 · section 1 (0-11.05 s) · loop 1 · PASS

Gates (--video): 13 moves, linear 2 (17%, over the 15% floor, both waived below), cuts outside kinetic 1 (4.2, waived below), dur CV 0.59, 5 classes. All real moves are ease-out / in-out / overshoot.

## The turn at 4.16 s: designed hand-off, not a swap
Strip 4.0-4.5 s at 30 fps: the last molasses frames are still moving (pile collapsing, a pink streak), then a white line draws across at the nozzle height (fl = quick E.bez(.4,0,.2,1), 0.07 s), then the dark world splits along it and the lab-white bed opens out of the line (open = glide E.bez(.2,0,0,1), T+0.03 to T+0.31, 0.28 s, a strong ease-out: leaves fast, lands soft). PLASTIC prints into the opened bed as the split settles. Colour thread (pink filament, nozzle) runs through both worlds. Overlap: the two worlds share about 6 frames, so it is a mask reveal, not stop-start.
Why the check says "cut 0.03 s": the detector reads the luminance jump (dark to white) over the clip-path as a step. It is a measuring artefact of dark-to-light, not a pop. Waived.

## The linears at 8.83 and 9.13
Strip 8.6-9.5 s at 20 fps: the head travels the plant outline with trapezoid velocity (accelerates, cruises, brakes into each corner, reading as a machine). The fits at 8.83 (0.20 s) and 9.13 (0.57 s) are the cruise plateaus of single segments, where velocity is flat by design. The ease sits at the corners, which the detector does not split out. Not robotic: the bed slide before it (8.60, 0.17 s) is sine-in-out and the head eases in and out per segment. Waived; changing them to eased curves would remove the printer physicality.

## Fixes
none required.

Note for ledger: hand-off curve = glide E.bez(.2,0,0,1) through a clip-path split (hook exit family: light-line split, new).
