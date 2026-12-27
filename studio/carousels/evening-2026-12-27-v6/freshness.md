# Freshness · evening-2026-12-27-v6

Compared with the last post: **evening-2026-12-27-v7**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #FF9E80 / #7A0F4B | `None` #C4E6A6 / #0B5D3B | ✓ ground ΔE 57 · accent ΔE 83 |
| Slide 2 | `None` #FBFAFD / #7A0F4B | `None` #FAFCF8 / #0B5D3B | ✓ ground ΔE 4 · accent ΔE 83 |
| Slide 3 | `None` #FFDDD0 / #7A0F4B | `None` #E3F2D3 / #0B5D3B | ✓ ground ΔE 21 · accent ΔE 83 |
| Slide 4 | `None` #E9E2FA / #4B2FB0 | `None` #FAFCF8 / #0B5D3B | ✓ ground ΔE 17 · accent ΔE 110 |
| Slide 5 | `None` #FBFAFD / #A3163A | `None` #EDEFF2 / #A12A4B | ✗ ground ΔE 4 · accent ΔE 10 |
| Slide 6 | `None` #E9E2FA / #4B2FB0 | `None` #E3F2D3 / #0B5D3B | ✓ ground ΔE 30 · accent ΔE 110 |
| Slide 7 | `None` #FFDDD0 / #7A0F4B | `None` #FAFCF8 / #A12A4B | ✗ ground ΔE 16 · accent ΔE 20 |
| Slide 8 | `None` #FBFAFD / #7A0F4B | `None` #E3F2D3 / #0B5D3B | ✓ ground ΔE 19 · accent ΔE 83 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 35 | 0 |
| 2 → 3 | `None` | `None` | 16 | 0 |
| 3 → 4 | `None` | `None` | 16 | 0 |
| 4 → 5 | `None` | `None` | 6 | 83 |
| 5 → 6 | `None` | `None` | 18 | 83 |
| 6 → 7 | `None` | `None` | 16 | 83 |
| 7 → 8 | `None` | `None` | 16 | 83 |
