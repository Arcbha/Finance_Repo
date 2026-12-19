# Freshness · carousel-20261205

Compared with the last post: **postmarket-2026-12-04**. Written by engine/carousel.py on every render.

## Post vs last post
| | last post | this post | fresh? |
|---|---|---|---|
| Headline face | Geist | Fraunces | ✓ new |
| Body face | Satoshi | Satoshi | = fixed by the editor (roster.fixed.body) |
| Slide 1 | `photographed-keycap-legend-swap` #072E2A / #FFD23F | `painted-theatre-bill` (Editor artwork) | ✓  |
| Slide 2 | `keycap-row-on-glacier-sweep` #E9F3EC / #0E7A66 | `gold-on-ink-playbill` #14224A / #F2B33D | ✓ ground ΔE 87 · accent ΔE 84 |
| Slide 3 | `keycap-strobe-exposure` #072E2A / #FFD23F | `painted-rehearsal-wing` #FFFFFF / #C2321F | ✓ ground ΔE 85 · accent ΔE 74 |
| Slide 4 | `sector-close-split-ledger` #F1F5F6 / #0E7A66 | `painted-tightrope-contact-print` #14224A / #F07A5E | ✓ ground ΔE 87 · accent ΔE 85 |
| Slide 5 | `transformer-assembly-through-spruce` #0A3530 / #FFD23F | `installation-foldout` #FFFFFF / #C2321F | ✓ ground ΔE 82 · accent ΔE 74 |
| Slide 6 | `company-filing-rail` #E9F3EC / #0E7A66 | `opening-night-rail` #14224A / #F2B33D | ✓ ground ΔE 87 · accent ΔE 84 |
| Slide 7 | `market-close-type-stack` #072E2A / #FFD23F | `marigold-type-imprint` #F2B33D / #14224A | ✓ ground ΔE 94 · accent ΔE 124 |

## Slide to slide (the swipe must change ground, medium or scale)
| swipe | from | to | ground ΔE | accent ΔE |
|---|---|---|---|---|
| 1 → 2 | `painted-theatre-bill` | `gold-on-ink-playbill` | photo | — |
| 2 → 3 | `gold-on-ink-playbill` | `painted-rehearsal-wing` | 90 | 58 |
| 3 → 4 | `painted-rehearsal-wing` | `painted-tightrope-contact-print` | 90 | 26 |
| 4 → 5 | `painted-tightrope-contact-print` | `installation-foldout` | 90 | 26 |
| 5 → 6 | `installation-foldout` | `opening-night-rail` | 90 | 58 |
| 6 → 7 | `opening-night-rail` | `marigold-type-imprint` | 112 | 112 |
