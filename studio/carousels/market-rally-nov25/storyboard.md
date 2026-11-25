# Market rally, 25 Nov 2026: carousel storyboard (v1, 9 slides)

**Format:** Instagram carousel · 4:5 (1080×1350) · 9 still slides · day-end post.
**Editor brief (2026-11-25):** "make a carousal of a day end post of market events … title around why the stock market went up with a cover art in the front and then white based slides coming next for reasons … visually stricking accent … predominantly as base colour and one-two colours as separate" · cover: "use the last visual language to make a coverart … in a way it drives the context today's market news" (reference: `studio/editor-assets/market-rally-nov25/cover-inspiration.png`).
**Colour:** colorist `color.json` (paper-riso-green: paper base, emerald riso ink for gains, vermilion spark for falls). No hex in this file.
**Type:** Zodiak (headline face, serif: the last post used a sans) · Satoshi body · JetBrains Mono only as the wild board's flap face.
**Facts:** `notes.md` (two sources each). Single-source items (FII sector split, $13.2 bn, rupee paise, 96.4%) are left off.
**Stills only.** Slides 2–6, 8, 9 are bespoke pages (`build/slides.html` → `tools/render_slides.py … --still 99`).

## Slot plan
| # | Rulebook | Slot · look | Source | One-line idea |
|---|---|---|---|---|
| 1 | HOOK | signature · poster-artist (replicate of the cover reference's print language) | `editor-ref:cover-inspiration.png` | Geometric riso bull's head charging out of frame; a vermilion chip (AI money) flicked off. "AI money got scared. Sensex jumped 1,502." |
| 2 | LOCK-IN | data · `riso-session-bars` | `data:riso-bars` | Fri / Mon (vermilion) / Tue holiday (dashed) / Wed (emerald) Nifty closes; hero +1.85%. Rehook: "Five forces did it. The biggest began in America." |
| 3 | BODY 1 | explainer · `bauhaus-weight-waffle` | `film-style:bauhaus-shapes` | 10×10 waffle, one square ≈ 1% of the Nifty: emerald squares HDFC Bank 9.95%, ink circles ICICI, quarter-circles Reliance. |
| 4 | BODY 2 → REHOOK 1 | **WILD** · `riso-splitflap-departures` | `claude:MoneyDepartures × editor-ref:cover-inspiration (riso print)` | A split-flap departures board on paper: Nvidia −6%, Micron −11%, Kospi −6% "Departed"; arrivals "India big banks ✓". "Traders now call India the anti-AI trade." |
| 5 | BODY 3 | data · `riso-coin-stacks` | `data:coin-stacks` | Two coin stacks: Nov 2020 old record ₹70,896 cr vs Nov 2026 (1–17 Nov) ₹99,158 crore. |
| 6 | BODY 3 → REHOOK 2 | data · `riso-oil-line` | `data:ink-line` | Brent 30 Oct → 24 Nov, % computed (−24.5%); "India imports most of its oil…" Rehook: "So is this rally safe?" |
| 7 | REHOOK 2 (meme) | meme · `jethalal-shock` | `meme:jethalal-shock` | FIIs finally pick India, and Nvidia's CEO walks back in. |
| 8 | CLOSING (receipt) | data · `printed-ledger-slip` | `data:ledger` | "The AI scare paid India." Five ticks + the catch (Nvidia +31.5% the day Huang came back) + "Now keep one eye on Nvidia." |
| 9 | CTA | signature-return · `riso-follow-stamp` | `follow:foresight-risk` | "Spot the risk before the price does." Follow Rupee Mechanics. |

Explainer: `film_style.py suggest` → bauhaus-shapes (rank 4; the 3D map / satellite styles need three.js video, and this post is stills).
Meme: `meme.py suggest` → jethalal-shock (template on file).
Wild: no editor asset beyond the cover reference → fusion of an airport split-flap board × the riso print language of the cover.

## Cover test
- Claim: "AI money got scared. Sensex jumped 1,502." (tension word: scared)
- Focal point: one geometric riso bull's head charging out of the right edge.
- Claim type ≥ 120 px · contrast ≥ 7 (near-black green on pale, 13.8:1).
- Gap: why would scared AI money lift India? (slides 2–6 answer).
- Style learned from: the editor's LUGA poster reference (riso single-ink cut-out creature, scattered grotesque type).
- 3-second test: 5/5 (the poster's own coverTest in `studio/posters/market-rally-nov25-cover/poster.json` is inherited).

**v2 (editor 2026-11-25):** "dont write what didnt happen, esp the headlines or subheadlines. Write clearly what happened and be creative in writing that" → receipt heading "India didn't change today." → "The AI scare paid India."; slide 2 rehook → "The biggest began in America."; close → "Now keep one eye on Nvidia." Gate: "Say what happened" (E-048).
