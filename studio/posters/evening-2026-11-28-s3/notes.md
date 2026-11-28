# evening-2026-11-28-s3 — slide-3 signature art (remade 2026-11-28, COVER-PLAYBOOK §9)

Editor: "Stop showing arrow in 3rd slide now onwards esp this long" · "the 3rd slide visual rule needs to be better like cover art … a character or signature thing shown on cover art comes back in 3rd slide not in the same pose … maintaining the contextual manner."

- Slide 3's point: the RBI already warned (repo 5.50% on 7 Oct; next a hike or a pause); festive demand may add more.
- Art: the cover's dino-suit investor (cover poster.html drawing reused: hood, spikes, face window, gloves, tail), now crouched in a wide brace with gritted teeth, holding the RBI's 7 Oct notice over his head as a shield. Mercury drips through the cracked sage 6% ceiling (the cover's line, same y) and splashes on the notice. Notice print: RBI · 7 Oct stamp · Repo 5.50% · Next: hike / pause, both unticked (F11, F12). The 6% chip (F3).
- Ground: the cover's recipe `isotherm-bloom` (copied into recipes/), a slide-3 ground (mid/bottom #24102A → #2A0E46), small bloom at the crack (0.9% band 4+), upper left dark and open for the text.
- Colour: carousel color.json tokens only. The cover's spike magenta #C42EF0 is retired in the carousel file, so the spikes use #D63CFF.
- Follow: no arrow. On the slide (slides.html) a tear-off slip of the notice: a dotted perforation rule with two punched holes, the sage follow line (40 px) and its sub-line (28 px) under it.
- Facts: F11 repo 5.50% on 7 Oct, F12 "hike or pause", F3 RBI band 2–6%; both sources in studio/carousels/evening-2026-11-28/notes.md.
- Loops: 1) first pose, but the right glove covered "pause" and the notice was clipped at the right; 2) notice wider and less tilted, gloves gripping its lower corners, bent arms, character moved left, crack and bloom moved to x 880; 3) "7 Oct" stamp shrunk to fit its ring, rule shortened. Slide: removed the plate, the generic contour rings, the ruler arrow and the tab; tried a left scrim (it left a hard edge at y 120, so it was removed); footer raised for the 32 px body→tag gap.
- Engine fix: poster.py "Rotation" crashed when `palette` was a note string. It now compares the lead layer's ground stops.
- Old version (pressure cooker): replaced. thermal_cooker.py is left in recipes/ unused.

## Lessons
- Slide 3 is the cover's character acting out the slide's sentence: give him a prop from the slide's text (here the RBI's notice), not a background texture.
- Keep the cover's world furniture at the same coordinates (the 6% ceiling at y 700/720) so the swipe reads as the same place, a moment later.
