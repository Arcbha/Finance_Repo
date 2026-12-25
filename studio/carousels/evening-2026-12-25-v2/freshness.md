# Freshness · evening-2026-12-25-v2

Compared with the last post: **postmarket-2026-12-16-v2**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #DCCBF5 / #E07CC4 | `None` #BFE3FA / #F7A823 | ✓ ground ΔE 21 · accent ΔE 98 |
| Slide 2 | `None` #FBF9FE / #A3174F | `None` #F8FBFF / #0C5A36 | ✓ ground ΔE 2 · accent ΔE 89 |
| Slide 3 | `None` #DCCBF5 / #E07CC4 | `None` #EDF6D9 / #0C5A36 | ✓ ground ΔE 40 · accent ΔE 93 |
| Slide 4 | `None` #F8E3F3 / #A3174F | `None` #E3F1FC / #0C5A36 | ✓ ground ΔE 13 · accent ΔE 89 |
| Slide 5 | `None` #DDF1F1 / #0A6152 | `None` #F8FBFF / #1F5FBF | ✓ ground ΔE 8 · accent ΔE 73 |
| Slide 6 | `None` #FBF9FE / #0A6152 | `None` #EDF6D9 / #0C5A36 | ✗ ground ΔE 18 · accent ΔE 14 |
| Slide 7 | `None` #F8E3F3 / #A3174F | `None` #E3F1FC / #1F5FBF | ✓ ground ΔE 13 · accent ΔE 73 |
| Slide 8 | `None` #DDF1F1 / #A3174F | `None` #F8FBFF / #0C5A36 | ✓ ground ΔE 8 · accent ΔE 89 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 18 | 88 |
| 2 → 3 | `None` | `None` | 17 | 0 |
| 3 → 4 | `None` | `None` | 21 | 0 |
| 4 → 5 | `None` | `None` | 7 | 86 |
| 5 → 6 | `None` | `None` | 17 | 86 |
| 6 → 7 | `None` | `None` | 21 | 86 |
| 7 → 8 | `None` | `None` | 7 | 86 |
