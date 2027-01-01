# Freshness · evening-2026-12-27-v3

Compared with the last post: **evening-2026-12-27-v7**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #FF9E80 / #7A0F4B | `None` #CDE6A0 / #E8408F | ✓ ground ΔE 55 · accent ΔE 36 |
| Slide 2 | `None` #FBFAFD / #7A0F4B | `None` #FAFCF8 / #176B3A | ✓ ground ΔE 4 · accent ΔE 90 |
| Slide 3 | `None` #FFDDD0 / #7A0F4B | `None` #EAF4D6 / #A3195B | ✗ ground ΔE 19 · accent ΔE 15 |
| Slide 4 | `None` #E9E2FA / #4B2FB0 | `None` #FAFCF8 / #A3195B | ✓ ground ΔE 17 · accent ΔE 63 |
| Slide 5 | `None` #FBFAFD / #A3163A | `None` #DCEBC0 / #A3195B | ✓ ground ΔE 26 · accent ΔE 20 |
| Slide 6 | `None` #E9E2FA / #4B2FB0 | `None` #FAFCF8 / #176B3A | ✓ ground ΔE 17 · accent ΔE 119 |
| Slide 7 | `None` #FFDDD0 / #7A0F4B | `None` #EAF4D6 / #A3195B | ✗ ground ΔE 19 · accent ΔE 15 |
| Slide 8 | `None` #FBFAFD / #7A0F4B | `None` #DCEBC0 / #A3195B | ✓ ground ΔE 26 · accent ΔE 15 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 37 | 110 |
| 2 → 3 | `None` | `None` | 14 | 97 |
| 3 → 4 | `None` | `None` | 14 | 0 |
| 4 → 5 | `None` | `None` | 22 | 0 |
| 5 → 6 | `None` | `None` | 22 | 97 |
| 6 → 7 | `None` | `None` | 14 | 97 |
| 7 → 8 | `None` | `None` | 8 | 0 |
