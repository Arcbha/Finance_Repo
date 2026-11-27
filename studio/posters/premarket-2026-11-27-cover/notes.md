# premarket-2026-11-27-cover

Brief: carousel cover, Fri 27 Nov 2026 pre-market. Claim: "Nifty's best month in 6 years hits $95 oil" (9 words, tension "hits"). Mode mix: literal candles + metaphor sliver.

## Facts
| figure | source 1 | source 2 |
|---|---|---|
| Nifty +12.3% Nov, best since Apr 2020 | Mint pm-lead 26 Nov (news/inbox/premarket-2026-11-27/article.md) | NOT FETCHED (no market-data access in this run) |
| Brent above $95 (Thu: above $96) | Mint pm-lead2 26 Nov | NOT FETCHED |

## References
Editor's saved art (motion-blur car, glowing title, black top): took diagonal long-exposure streaks, bloom on type, dark sky over hot ground. Ours: citron streaks, candle run, rose sliver.

## Concepts
A (chosen) rally candles at speed + oil sliver; B bell-ring dawn (not the news); C barrel blocks candle (static).

## Loops
1. Recipe used ctx.W as CSS px, scene half-scale: fixed (ctx.W is device px).
2. Title box top at 102 tripped chrome zone: capTop 160 -> 205.

New move: strobe-candle-run. Recipe: recipes/speed_trails.py.

## Open doubts
- Second source for both figures still to be checked by the caller.
- Hero trail reads blocky at full size; could be softened.

## Lessons
- ctx.W/ctx.H are device px; multiply CSS coords by ctx.scale only.
- On a cover the title box (not the cap) is measured against the 110 px bar: put capTop >= ~200 for 3 lines at 124 px.
