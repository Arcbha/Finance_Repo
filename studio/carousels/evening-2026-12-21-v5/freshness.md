# Freshness · evening-2026-12-21-v5

Compared with the last post: **midday-2026-12-26-v5**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #D3BDF5 / #FF9F1C | `None` #DCD5F7 / #F47B3C | ✓ ground ΔE 15 · accent ΔE 26 |
| Slide 2 | `None` #FAFAFD / #7A1266 | `None` #F6F4FD / #9A3412 | ✓ ground ΔE 4 · accent ΔE 65 |
| Slide 3 | `None` #F0E9FC / #FF9F1C | `None` #E9E4FA / #F47B3C | ✓ ground ΔE 3 · accent ΔE 26 |
| Slide 4 | `None` #DDF5F2 / #7A1266 | `None` #DDF1F1 / #0B5D5A | ✓ ground ΔE 2 · accent ΔE 76 |
| Slide 5 | `None` #FAFAFD / #0E6B5A | `None` #F6F4FD / #9A3412 | ✓ ground ΔE 4 · accent ΔE 81 |
| Slide 6 | `None` #F0E9FC / #7A1266 | `None` #E9E4FA / #9A3412 | ✓ ground ΔE 3 · accent ΔE 65 |
| Slide 7 | `None` #DDF5F2 / #0E6B5A | `None` #DDF1F1 / #0B5D5A | ✗ ground ΔE 2 · accent ΔE 11 |
| Slide 8 | `None` #F0E9FC / #7A1266 | `None` #F6F4FD / #0B5D5A | ✓ ground ΔE 6 · accent ΔE 76 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 17 | 31 |
| 2 → 3 | `None` | `None` | 9 | 31 |
| 3 → 4 | `None` | `None` | 15 | 93 |
| 4 → 5 | `None` | `None` | 9 | 79 |
| 5 → 6 | `None` | `None` | 9 | 0 |
| 6 → 7 | `None` | `None` | 15 | 79 |
| 7 → 8 | `None` | `None` | 9 | 0 |
