# Freshness · evening-2026-12-25-v2

Compared with the last post: **midday-2026-12-19-v3**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | — | — | ✗ same |
| Body face | — | — | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `None` #D3E6A8 / #2F62C9 | `None` #BFE3FA / #F7A823 | ✓ ground ΔE 44 · accent ΔE 135 |
| Slide 2 | `None` #F9FBF7 / #1F4FA8 | `None` #F8FBFF / #0C5A36 | ✓ ground ΔE 4 · accent ΔE 83 |
| Slide 3 | `None` #EAF3DA / #1F4FA8 | `None` #EDF6D9 / #0C5A36 | ✓ ground ΔE 2 · accent ΔE 83 |
| Slide 4 | `None` #E3ECFA / #1F4FA8 | `None` #E3F1FC / #0C5A36 | ✓ ground ΔE 3 · accent ΔE 83 |
| Slide 5 | `None` #F9FBF7 / #1F6B45 | `None` #F8FBFF / #1F5FBF | ✓ ground ΔE 4 · accent ΔE 86 |
| Slide 6 | `None` #EAF3DA / #1F6B45 | `None` #EDF6D9 / #0C5A36 | ✗ ground ΔE 2 · accent ΔE 7 |
| Slide 7 | `None` #E3ECFA / #1F4FA8 | `None` #E3F1FC / #1F5FBF | ✗ ground ΔE 3 · accent ΔE 7 |
| Slide 8 | `None` #EAF3DA / #1F4FA8 | `None` #F8FBFF / #0C5A36 | ✓ ground ΔE 16 · accent ΔE 83 |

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
