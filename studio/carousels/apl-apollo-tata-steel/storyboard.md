# APL Apollo × Tata Steel: carousel storyboard (DRAFT v1)

**Format:** Instagram carousel · 4:5 (1080×1350) · 6 slides · silent-first.
**Status:** slot plan + copy draft. Cover = the editor's poster art (editor 2026-11-25: "i will share a poster art"), so the
poster-artist does not run for this post; slide 1 waits for that file (`studio/editor-assets/apl-apollo-tata-steel/`).
**Colour:** not chosen yet. The colorist runs `choose studio/carousels/apl-apollo-tata-steel` once the editor's poster is in, so the
carousel's palette is in step with the cover (iron gate: no hex in this file).
Facts: `notes.md` (storyteller, two sources each). Words: `script.md` (Nvidia v7/v8 voice). Rulebook: `## Structure` in notes.md.

## Slot plan (VISUAL-MATRIX §4)
| # | Rulebook | Slot · look | Source | One-line idea |
|---|---|---|---|---|
| 1 | HOOK | signature · editor poster | `editor-ref:poster` | The editor's poster art + our claim line (storyteller). Still frame. |
| 2 | LOCK-IN (densest) | data · `steel-tube-chart` | `data:steel-tube` | The price drawn as a hollow steel tube: 52-week high (Mon 16 Nov) → 52-week low (Wed 25 Nov), the tube kinks at the deal day and cracks at the lower circuit. One number: the week's fall. |
| 3 | BODY 1 | explainer · `briefing-board` | `film-style:briefing-board` | The deal on one briefing wall, one lesson one look: Tata Steel buys the promoter's 26.38% at ₹2,100 + open offer for 26% at ₹2,300 → APL pays ₹28,000 Cr for Tata's tubes + colour-coated units, on debt first, ₹18,000 Cr equity later. |
| 4 | BODY 2 (insight) | **WILD** · `price-ladder-conveyor` | `editor-ref:ig-DYSR3Q_oWuy` × steel pipes | Who gets which price. Pipes roll on a conveyor, each stops centred with its tag: open offer ₹2,300 · promoter ₹2,100 · Nuvama ₹1,459 · Axis ₹1,420 · ICICI ₹1,345 · today's low ₹1,334. The promoter's pipe rolls off the belt; yours stays. |
| 5 | REHOOK + CTA | meme · `jethalal-shock` | `meme:jethalal-shock` | Jethalal's four panels on the three downgrades (Sell, Sell, Hold), the CTA at its foot (`cta`). |
| 6 | CLOSING (receipt) | data · `receipt-ledger` · end card | `data:ledger` | The whole story in one savable frame: the deal, the three targets vs ₹2,100, today's low, the closing line, brand + Follow. `receipt: true`. |

**Why these picks:** briefing-board is the top film-style suggestion for a deal story (options on one wall, A vs B) and carries
the whole structure in one look. The wild comes from the editor's own note on ig-DYSR3Q_oWuy ("instead of fruits we can use logos
or face of CEOs"): the plate conveyor becomes a price ladder of steel pipes, a look no post has used (`wild-looks.json` holds
crt-phosphor and plinko-poster-print only). Runner-up wild: ig-DEuXgyHgsCO's mosaic cutout + stepped flood, the flood drowning a
giant "₹2,100". The meme is the only suggested format with a template on disk.
**Pattern interruption:** poster → light engineering chart → paper briefing wall → dark conveyor → photo meme → paper ledger.
Neighbours change ground and medium on every swipe.
**The thread:** steel tube on slides 2, 4, 6 (chart line, conveyor pipes, the ledger's rule line).

## Cover test (slide 1, the editor's poster)
- Claim (≤ 10 words, tension word): from the storyteller → pending
- Focal point: the editor's poster art → pending the file
- Claim type ≥ 120 px · contrast ≥ 7 · text ≥ 72 px from left/right edges: checked on the poster when it arrives
- Gap: why would the market hate a deal that makes APL bigger?
- 3-second test: scored when the poster is in (must be 5/5)

## Slide copy
Pending `script.md` (storyteller), pasted here once it passes script_check.

## Gates
Colorist `choose` → build → `python3 engine/carousel.py apl-apollo-tata-steel` (rulebook · slot mix · look rotation · wild ·
cover test · contrast · cites · source never shown) → after the editor accepts: `python3 engine/meme.py record apl-apollo-tata-steel jethalal-shock`,
`python3 engine/film_style.py record apl-apollo-tata-steel briefing-board --carousel`.
