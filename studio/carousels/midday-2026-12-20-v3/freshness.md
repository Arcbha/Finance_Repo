# Freshness · midday-2026-12-20-v3

Compared with the last post: **evening-2026-12-19-v2**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #A9E6E8 / #F7894A | `None` #9EDDDC / #F9743A | ✗ ground ΔE 4 · accent ΔE 12 |
| Slide 2 | `None` #F7FCFC / #0B6B62 | `None` #F8FAFA / #8A1550 | ✓ ground ΔE 1 · accent ΔE 79 |
| Slide 3 | `None` #D9F3F3 / #F7894A | `None` #CDEDEB / #F9743A | ✗ ground ΔE 3 · accent ΔE 12 |
| Slide 4 | `None` #F1E6F5 / #0B6B62 | `None` #F8FAFA / #8A1550 | ✓ ground ΔE 11 · accent ΔE 79 |
| Slide 5 | `None` #F7FCFC / #A3195B | `None` #E0F4F3 / #075C4B | ✓ ground ΔE 6 · accent ΔE 85 |
| Slide 6 | `None` #F1E6F5 / #A3195B | `None` #F8FAFA / #075C4B | ✓ ground ΔE 11 · accent ΔE 85 |
| Slide 7 | `None` #D9F3F3 / #0B6B62 | `None` #CDEDEB / #F9743A | ✓ ground ΔE 3 · accent ΔE 97 |
| Slide 8 | `None` #F7FCFC / #A3195B | `None` #E0F4F3 / #8A1550 | ✗ ground ΔE 6 · accent ΔE 9 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 25 | 68 |
| 2 → 3 | `None` | `None` | 12 | 68 |
| 3 → 4 | `None` | `None` | 12 | 68 |
| 4 → 5 | `None` | `None` | 7 | 79 |
| 5 → 6 | `None` | `None` | 7 | 0 |
| 6 → 7 | `None` | `None` | 12 | 96 |
| 7 → 8 | `None` | `None` | 5 | 68 |
