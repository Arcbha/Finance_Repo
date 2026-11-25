# APL Apollo × Tata Steel: carousel storyboard (FINAL v4, 5 slides)

**Format:** Instagram carousel · 4:5 (1080×1350) · 5 slides · silent-first.
**Status:** slot plan + copy. Cover = poster-artist in replicate mode on the editor's reference (`studio/editor-assets/apl-apollo-tata-steel/cover-ref.png`).
**Slides 2–7 (editor 2026-11-25):** follow on from the cover: its type style and font, and glass bento boxes (slight background blur) as a visual inventory item, not on every slide (`bento-ref.png`). Price cutoff: Wednesday 25 Nov, 12 PM IST (₹1,478).
**Colour:** not chosen yet. The colorist runs `choose studio/carousels/apl-apollo-tata-steel` once the editor's poster is in, so the
carousel's palette is in step with the cover (iron gate: no hex in this file).
Facts: `notes.md` (storyteller, two sources each). Words: `script.md` (Nvidia v7/v8 voice). Rulebook: `## Structure` in notes.md.

## Slot plan (v4, editor 2026-11-25: meme removed, slide 2 white, ladder explains the holder's loss, last slide = existing shareholders + follow CTA)
| # | Rulebook | Slot · look | Source | One-line idea |
|---|---|---|---|---|
| 1 | HOOK | signature · poster-artist (replicate of cover-ref) | `editor-ref:cover-ref.png` | Hand drawing a glowing arrow that rises then plunges; claim ₹2,100 vs ₹1,478. Still. |
| 2 | LOCK-IN | data · `arrow-trail-chart` on WHITE · 2 light glass cards | `data:light-trail` | The price line (orange → crimson trail) to Wed 12 PM, ₹2,100 rail; warm and frosted cards: 15% lower circuit · ₹1 lakh → ₹69,700. |
| 3 | BODY 1 → REHOOK 1 | explainer · `glass-briefing-bento` | `film-style:briefing-board` | ₹28,000 crore bill · 24.8× · debt first, then new shares · each share earns less. |
| 4 | BODY 2 | **WILD** · `steel-pipe-price-ladder` | `claude:SteelPipeLadder × editor-ref:ig-DYSR3Q_oWuy` | Gold rung ₹2,301 open offer (26% only) · promoter steps off at ₹2,100 · "You" stand on the ₹1,478 market rung · red bracket = the ₹823 gap · brokers ₹1,345–₹1,459 below. |
| 5 | CLOSING + CTA (receipt) | data · `glass-receipt-bento` · end card | `data:ledger` | "The promoter is out, but existing shareholders are still in." · 4 glass tiles · gold CTA tile "Follow Rupee Mechanics for such foresights in advance." |

**Visual inventory (editor 2026-11-25):** glass bento (frosted cards, slight background blur, thin light rim) on slides 2, 3 and 5, "don't over do": slide 4 is the 3D wild ladder. Type: the cover's headline face and treatment
(sentence case, one bold phrase) carries through every heading; body in the bento ref's clean sans. Every colour from color.json.

**Why these picks:** briefing-board is the top film-style suggestion for a deal story (options on one wall, A vs B) and carries
the whole structure in one look. The wild comes from the editor's own note on ig-DYSR3Q_oWuy ("instead of fruits we can use logos
or face of CEOs"): the plate conveyor becomes a price ladder of steel pipes, a look no post has used (`wild-looks.json` holds
crt-phosphor and plinko-poster-print only). Runner-up wild: ig-DEuXgyHgsCO's mosaic cutout + stepped flood, the flood drowning a
giant "₹2,100". The meme is the only suggested format with a template on disk.
**Pattern interruption:** red-gold poster → dark chart + 2 glass cards → glass bento board → 3D steel conveyor → photo meme → glass receipt. Each swipe changes medium or scale; the colour thread holds.
Neighbours change ground and medium on every swipe.
**The thread:** the cover's light-trail arrow (it becomes the chart line on 2 and the string on 3) and the ₹2,100 rail (cover claim → chart rail → the promoter's pipe rolling off).

## Cover test (slide 1, the editor's poster)
- Claim: "Tata Steel pays ₹2,100. APL Apollo crashed to ₹1,478." (9 words; tension: "crashed"; price against price, COVER-PLAYBOOK §2, editor 2026-11-25; the ₹1,478 carries "NSE, Wed 25 Nov, 12 PM" in small type)
- Anchor: ₹2,100 (Tata Steel to the promoter) vs ₹1,478 (NSE, Wed 12 PM)
- One thing: a buyer is paying far above the market price, and the market isn't following.
- Gap: why is the market ₹622 below what Tata Steel pays? (slide 2 starts the answer)
- Look (editor, replicate-based): the cover-ref poster: red-gold ground, a hand drawing a glowing arrow, but the arrow goes UP then DOWN; big bold sentence-case type top-left with one bold word; our brand mark replaces theirs. Colour = the reference's red-gold palette and arrow colour (editor's palette by reference → colorist extracts it, `chosen_by: editor`).
- Focal point · claim type ≥ 120 px · contrast ≥ 7 · text ≥ 72 px from left/right edges: checked on the poster when it arrives
- 3-second test: scored on the poster (must be 5/5)

## Slide copy
See `script.md` v4 → `## Slides` (the on-screen words, slide by slide).

## Caption (draft)
Tata Steel is paying APL Apollo's promoter ₹2,100 a share. At noon on Wednesday, the market price was ₹1,478.

Swipe to see the ₹28,000 crore bill, and who is left holding the rest.

The promoter is out. You're still in.

Prices from NSE and Yahoo Finance, deal terms from exchange filings. Not investment advice. We explain; you decide.

## Gates
Colorist `choose` → build → `python3 engine/carousel.py apl-apollo-tata-steel` (rulebook · slot mix · look rotation · wild ·
cover test · contrast · cites · source never shown) → after the editor accepts: `python3 engine/meme.py record apl-apollo-tata-steel jethalal-shock`,
`python3 engine/film_style.py record apl-apollo-tata-steel briefing-board --carousel`.
