# Freshness · evening-2026-12-24-v2

Compared with the last post: **midday-2026-12-19-v3**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #D3E6A8 / #2F62C9 | `None` #DDEFA8 / #F4735E | ✓ ground ΔE 5 · accent ΔE 100 |
| Slide 2 | `None` #F9FBF7 / #1F4FA8 | `None` #FAFCF7 / #14603A | ✓ ground ΔE 1 · accent ΔE 84 |
| Slide 3 | `None` #EAF3DA / #1F4FA8 | `None` #EDF6D2 / #14603A | ✓ ground ΔE 6 · accent ΔE 84 |
| Slide 4 | `None` #E3ECFA / #1F4FA8 | `None` #FFE3D8 / #14603A | ✓ ground ΔE 19 · accent ΔE 84 |
| Slide 5 | `None` #F9FBF7 / #1F6B45 | `None` #FAFCF7 / #1D469F | ✓ ground ΔE 1 · accent ΔE 86 |
| Slide 6 | `None` #EAF3DA / #1F6B45 | `None` #EDF6D2 / #1D469F | ✓ ground ΔE 6 · accent ΔE 86 |
| Slide 7 | `None` #E3ECFA / #1F4FA8 | `None` #FFE3D8 / #1D469F | ✗ ground ΔE 19 · accent ΔE 4 |
| Slide 8 | `None` #EAF3DA / #1F4FA8 | `None` #EDF6D2 / #14603A | ✓ ground ΔE 6 · accent ΔE 84 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `None` | `None` | 35 | 87 |
| 2 → 3 | `None` | `None` | 16 | 0 |
| 3 → 4 | `None` | `None` | 19 | 0 |
| 4 → 5 | `None` | `None` | 13 | 86 |
| 5 → 6 | `None` | `None` | 16 | 0 |
| 6 → 7 | `None` | `None` | 19 | 0 |
| 7 → 8 | `None` | `None` | 19 | 86 |
