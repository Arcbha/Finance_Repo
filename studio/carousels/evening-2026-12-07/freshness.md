# Freshness · evening-2026-12-07

Compared with the last post: **carousel-20261205**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | Fraunces | Antonio | ✓ new |
| Body face | Satoshi | Satoshi | = fixed by the editor (roster.fixed.body) |
| Slide 1 | — | `editorial engraving` #F4ECD6 / #E06A1B | ✓ |
| Slide 2 | `gold-on-ink-playbill` #14224A / #F2B33D | `Two engraved racers haul a girder and groceries along separate lanes.` #F4ECD6 / #E06A1B | ✓ ground ΔE 89 · accent ΔE 35 |
| Slide 3 | `painted-rehearsal-wing` #FFFFFF / #C2321F | `The returning racers compare a girder with a larger heap of household baskets.` #F4ECD6 / #E06A1B | ✓ ground ΔE 13 · accent ΔE 25 |
| Slide 4 | `painted-tightrope-contact-print` #14224A / #F07A5E | `A worksite cutaway shows the step from winning a project to installing equipment.` #E3D4B0 / #9A3F0B | ✓ ground ΔE 85 · accent ΔE 28 |
| Slide 5 | `installation-foldout` #FFFFFF / #C2321F | `An inverted close-up engraving shows unbranded soaps and tea packets as units on a shelf.` #1F2D21 / #FF8A3D | ✓ ground ΔE 84 · accent ΔE 33 |
| Slide 6 | `opening-night-rail` #14224A / #F2B33D | `An engraved diptych pairs a boring machine wheel with a shelf of packaged goods.` #E3D4B0 / #8C2141 | ✓ ground ΔE 85 · accent ΔE 81 |
| Slide 7 | `marigold-type-imprint` #F2B33D / #14224A | `The tortoise and the hare walk on the same road with the distance between them closing.` #F4ECD6 / #9A3F0B | ✓ ground ΔE 58 · accent ΔE 81 |
| Slide 8 | — | `An orange finish ribbon holds an engraved plaque for the follow line.` #F4ECD6 / #E06A1B | ✓ |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `editorial engraving` | `Two engraved racers haul a girder and groceries along separate lanes.` | 0 | 0 |
| 2 → 3 | `Two engraved racers haul a girder and groceries along separate lanes.` | `The returning racers compare a girder with a larger heap of household baskets.` | 0 | 0 |
| 3 → 4 | `The returning racers compare a girder with a larger heap of household baskets.` | `A worksite cutaway shows the step from winning a project to installing equipment.` | 12 | 25 |
| 4 → 5 | `A worksite cutaway shows the step from winning a project to installing equipment.` | `An inverted close-up engraving shows unbranded soaps and tea packets as units on a shelf.` | 70 | 33 |
| 5 → 6 | `An inverted close-up engraving shows unbranded soaps and tea packets as units on a shelf.` | `An engraved diptych pairs a boring machine wheel with a shelf of packaged goods.` | 70 | 64 |
| 6 → 7 | `An engraved diptych pairs a boring machine wheel with a shelf of packaged goods.` | `The tortoise and the hare walk on the same road with the distance between them closing.` | 12 | 40 |
| 7 → 8 | `The tortoise and the hare walk on the same road with the distance between them closing.` | `An orange finish ribbon holds an engraved plaque for the follow line.` | 0 | 25 |
