# gold-rebound-s3 · slide 3 (signature-follow) · learn mode

## Brief
Slide 3 of the gold-rebound carousel: the second signature art behind the slide's own story text, plus the slide-3 follow nudge
(top "Follow us here" + drawn arrow to Instagram's Follow; subtle accent footer). Complements the cover (marble statue in gold chains).

## Facts (two sources each, from studio/carousels/gold-rebound/notes.md)
| line | row | sources |
|---|---|---|
| US markets shut on Thursday for Thanksgiving | D1 | A para 3 · B 09:02:47 IST |
| The selloff in tech and AI shares paused | D2 | A para 3 + Maxwell · B 09:02:47 IST + synopsis |
| Selling of gold eased | D3 | A Maxwell · B 09:02:47 IST + synopsis |
| Silver rose nearly three times as much as gold | S2 | 4.6 ÷ 1.6 = 2.9 from G1 + S1 (two sources each) |

## Assets
None: all art drawn in canvas 2D in poster.html (seeded, deterministic). No photo, no AI image.

## References
- gold-rebound-cover (poster.html, in progress): the world (gold chains, marble, warm-black) — took the chain and the marble as props, new picture.
- trump-tariff-exporters-s3: the slide-3 pattern (for: post, open left text column, follow arrow from the label) — pattern only.

## Concepts
A held-breath hourglass (chosen) · B marble hand dropping the chain (repeats the statue; a code hand reads weak at slide size) · C stopped metronome (reads music, not money).
A: the news is a pause; gold sand stopped mid-fall says it in one look; the cover's chain lies slack over the plinth edge.

## Colour
color.json copied from studio/carousels/gold-rebound/color.json slides.3 (colorist): ground #4A2A1A, accent/follow #E0C068 + gold ramp, marble, rim, type.

## Loops
1. First render: footer crowded the rehook; speckle dust filled the empty glass; plinth shadow spilled off the plinth.
2. Tightened kicker/heading/body leading (rehook ends 1059, footer 1114); speckle clipped to the sand heaps; bigger frozen grains; bloom at the neck.
3. Plinth raised so the hourglass sits on it; chain path followed.

## New move
sand-frozen-mid-fall — the hourglass stream breaks into grains hanging apart with a gap above the mound (time held, the pause).

## Open doubts
- The cover is built in parallel; if its chain style differs (link shape), match the links here.
- Follow arrow tip [0.288, 0.081] sits in the top chrome band (y 110) by design (Instagram's Follow is above the post).

## Lessons
- A "pause" story reads fastest as a physical process stopped mid-motion (grains spaced apart, a gap before landing), not a stopped clock.
- On a dark slide-3 ground, tag-size accent footer at 28 px reads as a nudge; leave ≥ 48 px above it.

## Rework 2026-11-27 (editor: heading font + follow visuals, bad-taste vocabulary V-01 / T61)
- Headline: Boska rejected → Big Shoulders Display 800, sentence case, 96/102, no tracking; italic dropped (face has none).
- Follow kit removed (no "Follow us here" label, no swoosh arrow, no sentence footer). New follow = objects of the jeweller's window:
  a polished gold swing tag (gold ramp #F2D27A/#FFF1C2, engraved in #5C3D0A) tied by a gold thread to the cover's chain on the plinth,
  "Follow Rupee Mechanics" + "Markets move every day. / We explain why." at 28 px, y 1087–1193; pointer = a fine gold chain hanging
  from the top edge at x 384 (0.356) ending in a hallmark shield charm (struck triangle, no words) at y ≈ 140, above the kicker.
- Loop 1: black-lacquer tag with foil #E0C068 print → gate "Follow accent" failed (the rehook line shares the accent, so the body
  median ink read gold). Loop 2: tag line in #B9AE9A → same fail. Loop 3: gold tag, dark engraved ink → PASS (ink far from body, ~6.9:1).
- followArrowTip [0.356, 0.0], followArrow "up", followStyle "object".

## Lessons
- When the rehook line already wears the accent, a follow call in the same accent fails "Follow accent": put the follow on its own
  object with its own ink (dark engraving on metal) rather than a third accent sentence.
- A follow pointer can be an object hanging from the top edge (chain + charm) — the top end is the tip; no arrowhead, no label.
