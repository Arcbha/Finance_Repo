# evening-2026-11-28-cover — notes

## Brief
Cover of the evening deep dive (week ahead of the RBI's Fri 4 Dec decision). News in one line: October CPI 6.09% broke the RBI's 6% upper limit; the RBI answers on Friday.
Claim: "Inflation just broke the RBI's 6% ceiling" (7 words, tension word "broke") + the figure 6.09%.

## Facts (two sources each; full table studio/carousels/evening-2026-11-28/notes.md)
| On the poster | Source 1 | Source 2 |
|---|---|---|
| 6.09% (Oct 2026 CPI) | MoSPI release via policyedge.in | Reuters (kfgo.com, 12 Nov 2026); ThePrint |
| RBI 6% ceiling (band 2–6%, target 4%) | ThePrint | policyedge.in |
| Scale print 3% / 4% / 5% / 6% | thermometer scale (object print) around the F3 band | — |
The mercury tip sits 10 px above the 6 line on a 110 px-per-point scale: 6.09% drawn true, not exaggerated.

## Photo / picture
No photo. Everything is drawn in code (route own, build code, face code).
Bookmark: studio/editor-assets/evening-2026-11-28/cover-bm-20261128-191440-shots-15-evening-2026-11-28.jpg (512 px). None of its pixels and none of its brand word are used. Side-by-side: lineage.jpg.

## References and what each taught
- The editor's bookmark (startled creature-suit cartoon): the startled hands-up pose, hood with back spikes, square face window, arched outline bubble type over the head, the green suit against a pink face. Ours: the arched word is the figure 6.09% ("the number that scared him"), the pairing maps onto the colorist's sage + magenta, and the story's thermometer breaks the 6% line beside him.
- Bookmark note ("some news which is scaring investors"): **took it.** The startled suit is the scared investor.

## Concepts
A (chosen): thermometer pierces the ruled 6% ceiling, with a startled suit character · B: pressure cooker (moved to slide 3) · C: character pressed against a glass ceiling (wrong agent: it makes the investor the one breaking it).

## Loops
1. First render: the title box sat in the 110 px top band, and the gloves collided with the arched figure. Moved the title cap to 170, flattened the arc (R 380 → 600) and shrank the character (0.74 → 0.65).
2. The bloom's bright bands crept toward the title's last line. Moved the thermometer and ceiling to x 930 / y 720 and cut the upward lobes. Measured title contrast: 15.6 (95th percentile of the ground behind the title).
3. Lowered the arch 15 px off the ceiling line. Audit PASS.

## New move
posterised-isotherm-bloom: the heat drawn the way a thermal camera shows it, in stepped false-colour bands rather than a smooth glow (recipe `recipes/isotherm_bloom.py`).

## Open doubts
- The bright bloom (band 4+) covers 2.1% of the frame. The colorist's rule asks for 4–8%, but making it bigger pushes hot bands under the title's last line. The colorist should check this.
- The arched 6.09% inline highlight stroke is busy on the "6" and the "9" at 100% zoom.

## Lessons (proposals for POSTERS.md)
- A small bookmark cartoon carries over through its vocabulary (pose, costume, arched name type, colour pairing). Rebuilt in code, the arched name becomes the story's number.
- Unbounded's ascent is about 0.45 em above the cap. To keep the title box below the 110 px chrome band, set the cap top at 170 or lower.
- Draw a thermometer reading true to scale (here 10 px over the line). Make the break visible with cracks, shards and heat, not by bending the number.
