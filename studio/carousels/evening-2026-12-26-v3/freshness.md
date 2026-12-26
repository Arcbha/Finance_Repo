# Freshness · evening-2026-12-26-v3

Compared with the last post: **evening-2026-12-24-v4**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #AFCFF0 / #E5533D | `None` #FFC4D6 / #1F3FB5 | ✓ ground ΔE 33 · accent ΔE 113 |
| Slide 2 | `None` #F8FAFD / #98290F | `None` #FAFBFD / #1F3FB5 | ✓ ground ΔE 1 · accent ΔE 107 |
| Slide 3 | `None` #F8FAFD / #0B5F4A | `None` #FFE9F0 / #1F3FB5 | ✓ ground ΔE 10 · accent ΔE 94 |
| Slide 4 | `None` #E1ECF9 / #98290F | `None` #E6EEFA / #0B6B57 | ✓ ground ΔE 1 · accent ΔE 85 |
| Slide 5 | `None` #F8FAFD / #98290F | `None` #FAFBFD / #1F3FB5 | ✓ ground ΔE 1 · accent ΔE 107 |
| Slide 6 | `None` #F8FAFD / #0B5F4A | `None` #FFE9F0 / #0B6B57 | ✗ ground ΔE 10 · accent ΔE 5 |
| Slide 7 | `None` #E1ECF9 / #98290F | `None` #E6EEFA / #1F3FB5 | ✓ ground ΔE 1 · accent ΔE 107 |
| Slide 8 | `None` #F8FAFD / #98290F | `None` #FAFBFD / #1F3FB5 | ✓ ground ΔE 1 · accent ΔE 107 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 27 | 0 |
| 2 → 3 | `None` | `None` | 10 | 0 |
| 3 → 4 | `None` | `None` | 11 | 95 |
| 4 → 5 | `None` | `None` | 7 | 95 |
| 5 → 6 | `None` | `None` | 10 | 95 |
| 6 → 7 | `None` | `None` | 11 | 95 |
| 7 → 8 | `None` | `None` | 7 | 0 |
