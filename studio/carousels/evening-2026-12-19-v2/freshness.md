# Freshness · evening-2026-12-19-v2

Compared with the last post: **postmarket-2026-12-16-v2**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #DCCBF5 / #E07CC4 | `None` #A9E6E8 / #F7894A | ✓ ground ΔE 34 · accent ΔE 73 |
| Slide 2 | `None` #FBF9FE / #A3174F | `None` #F7FCFC / #0B6B62 | ✓ ground ΔE 4 · accent ΔE 85 |
| Slide 3 | `None` #DCCBF5 / #E07CC4 | `None` #D9F3F3 / #F7894A | ✓ ground ΔE 29 · accent ΔE 73 |
| Slide 4 | `None` #F8E3F3 / #A3174F | `None` #F1E6F5 / #0B6B62 | ✓ ground ΔE 4 · accent ΔE 85 |
| Slide 5 | `None` #DDF1F1 / #0A6152 | `None` #F7FCFC / #A3195B | ✓ ground ΔE 7 · accent ΔE 85 |
| Slide 6 | `None` #FBF9FE / #0A6152 | `None` #F1E6F5 / #A3195B | ✓ ground ΔE 8 · accent ΔE 85 |
| Slide 7 | `None` #F8E3F3 / #A3174F | `None` #D9F3F3 / #0B6B62 | ✓ ground ΔE 19 · accent ΔE 85 |
| Slide 8 | `None` #DDF1F1 / #A3174F | `None` #F7FCFC / #A3195B | ✗ ground ΔE 7 · accent ΔE 7 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 21 | 88 |
| 2 → 3 | `None` | `None` | 9 | 88 |
| 3 → 4 | `None` | `None` | 15 | 88 |
| 4 → 5 | `None` | `None` | 11 | 85 |
| 5 → 6 | `None` | `None` | 11 | 0 |
| 6 → 7 | `None` | `None` | 15 | 85 |
| 7 → 8 | `None` | `None` | 9 | 85 |
