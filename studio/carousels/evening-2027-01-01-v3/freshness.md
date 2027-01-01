# Freshness · evening-2027-01-01-v3

Compared with the last post: **evening-2027-01-01-v6**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #9BE0DA / #FFC62E | `None` #FFC9A8 / #E8384F | ✓ ground ΔE 47 · accent ΔE 82 |
| Slide 2 | `None` #F8FBFB / #A32A0C | `None` #FBFAFC / #A3123A | ✓ ground ΔE 2 · accent ΔE 29 |
| Slide 3 | `None` #FFF0A8 / #A32A0C | `None` #FBFAFC / #0F5A43 | ✓ ground ΔE 38 · accent ΔE 85 |
| Slide 4 | `None` #DDF3F1 / #0B5F59 | `None` #E3EEF6 / #A3123A | ✓ ground ΔE 7 · accent ΔE 84 |
| Slide 5 | `None` #F8FBFB / #A32A0C | `None` #FBFAFC / #A3123A | ✓ ground ΔE 2 · accent ΔE 29 |
| Slide 6 | `None` #DDF3F1 / #0B5F59 | `None` #FBFAFC / #0F5A43 | ✗ ground ΔE 9 · accent ΔE 11 |
| Slide 7 | `None` #FFF0A8 / #0B5F59 | `None` #E3EEF6 / #A3123A | ✓ ground ΔE 42 · accent ΔE 84 |
| Slide 8 | `None` #DDF3F1 / #A32A0C | `None` #FBFAFC / #A3123A | ✓ ground ΔE 9 · accent ΔE 29 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 31 | 24 |
| 2 → 3 | `None` | `None` | 0 | 85 |
| 3 → 4 | `None` | `None` | 7 | 85 |
| 4 → 5 | `None` | `None` | 7 | 0 |
| 5 → 6 | `None` | `None` | 0 | 85 |
| 6 → 7 | `None` | `None` | 7 | 85 |
| 7 → 8 | `None` | `None` | 7 | 0 |
