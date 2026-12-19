# trump-tariff-exporters-s2

## Brief
Lock-in data slide: a halftone heat scale. India 17% (with a deal) and 25% (no deal) bracket the rivals 18% / 20%. Part of one light editorial system with the cover (cream, red-ink halftone, Sofia Sans Extra Condensed 860 + Satoshi); follow-on slides lean white.

## Facts (two sources each; full rows in studio/carousels/trump-tariff-exporters/notes.md)
| Figure | Source 1 | Source 2 |
|---|---|---|
| 25% | R-F2 USTR India notice S11 | Wiley S2 |
| 17% | R-F3 S11 | S1, S4 |
| 18% Bangladesh, Cambodia, Thailand · 20% China, Vietnam (with a deal) | R-F5 S1 | S4 |

## Photo / assets
None: all art is code (recipes/, numpy halftone screen in recipes/_inkkit.py). No third-party marks.

## References
- trump-tariff-exporters-cover/poster.jpg: took the ink system (single red ink + shadow ink, two-pass screen) and the paper; ours moves it onto white and onto data/objects.
- editor cover-inspiration images: the printed, single-ink poster grammar only.

## Concepts
See poster.json concepts[]; chose A.

## Loops
- loop 1: China label sat on the bar → bar moved down 28 px, labels staggered with leaders.
- loop 2: flat 57% (> 55) → light falloff 0.16→0.24, glow 0.09→0.12 → flat 39%, cinema 2.1.

## New move
halftone-heat-scale

## Open doubts
- poster.py has no "carousel-slide" mode: rendered as for:"post" (no cover gates apply); house ladder kept by hand: tag 28 · body 44 · heading 96 · one hero size.
- Depth checked with engine/carousel.py depth_of (flat ≤ 55 %, cinema ≥ 1.6).

## Lessons
- A shared _inkkit (lit paper + AM screen) keeps five slides one system while each slide changes medium (bar, stamps, bruise, ticket, sun).
