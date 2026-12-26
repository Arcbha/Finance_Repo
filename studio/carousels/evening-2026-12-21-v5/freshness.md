# Freshness · evening-2026-12-21-v5

Compared with the last post: **evening-2026-12-19-v2**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #A9E6E8 / #F7894A | `None` #DCD5F7 / #F47B3C | ✓ ground ΔE 29 · accent ΔE 7 |
| Slide 2 | `None` #F7FCFC / #0B6B62 | `None` #F6F4FD / #9A3412 | ✓ ground ΔE 6 · accent ΔE 82 |
| Slide 3 | `None` #D9F3F3 / #F7894A | `None` #E9E4FA / #F47B3C | ✗ ground ΔE 16 · accent ΔE 7 |
| Slide 4 | `None` #F1E6F5 / #0B6B62 | `None` #DDF1F1 / #0B5D5A | ✗ ground ΔE 13 · accent ΔE 7 |
| Slide 5 | `None` #F7FCFC / #A3195B | `None` #F6F4FD / #9A3412 | ✓ ground ΔE 6 · accent ΔE 47 |
| Slide 6 | `None` #F1E6F5 / #A3195B | `None` #E9E4FA / #9A3412 | ✓ ground ΔE 4 · accent ΔE 47 |
| Slide 7 | `None` #D9F3F3 / #0B6B62 | `None` #DDF1F1 / #0B5D5A | ✗ ground ΔE 2 · accent ΔE 7 |
| Slide 8 | `None` #F7FCFC / #A3195B | `None` #F6F4FD / #0B5D5A | ✓ ground ΔE 6 · accent ΔE 81 |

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
