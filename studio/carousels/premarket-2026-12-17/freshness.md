# Freshness · premarket-2026-12-17

Compared with the last post: **evening-2026-12-16**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | — | `None` #0F5285 / #F4B223 | ✓ |
| Slide 2 | `None` #EAF0FB / #B0142F | `2` #E7EFF3 / #B3242D | ✗ ground ΔE 4 · accent ΔE 5 |
| Slide 3 | `None` #FDE6EA / #1B44C2 | `3` #0F5285 / #F4B223 | ✓ ground ΔE 70 · accent ΔE 151 |
| Slide 4 | `None` #EAF0FB / #B0142F | `4` #E7EFF3 / #B3242D | ✗ ground ΔE 4 · accent ΔE 5 |
| Slide 5 | `None` #FDE6EA / #B0142F | `5` #F4B223 / #B3242D | ✓ ground ΔE 75 · accent ΔE 5 |
| Slide 6 | `None` #EAF0FB / #1B44C2 | `6` #E7EFF3 / #B3242D | ✓ ground ΔE 4 · accent ΔE 103 |
| Slide 7 | `None` #FDE6EA / #B0142F | `7` #D5E4EC / #B3242D | ✗ ground ΔE 14 · accent ΔE 5 |
| Slide 8 | `None` #EAF0FB / #1B44C2 | `8` #E7EFF3 / #B3242D | ✓ ground ΔE 4 · accent ΔE 103 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `2` | 68 | 71 |
| 2 → 3 | `2` | `3` | 68 | 71 |
| 3 → 4 | `3` | `4` | 68 | 71 |
| 4 → 5 | `4` | `5` | 80 | 0 |
| 5 → 6 | `5` | `6` | 80 | 0 |
| 6 → 7 | `6` | `7` | 5 | 0 |
| 7 → 8 | `7` | `8` | 5 | 0 |
