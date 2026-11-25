# APL Apollo × Tata Steel: carousel storyboard (DRAFT v2)

**Format:** Instagram carousel · 4:5 (1080×1350) · 7 slides · silent-first.
**Status:** slot plan + copy draft. Cover = the editor's poster art (editor 2026-11-25: "i will share a poster art"), so the
poster-artist does not run for this post; slide 1 waits for that file (`studio/editor-assets/apl-apollo-tata-steel/`).
**Colour:** not chosen yet. The colorist runs `choose studio/carousels/apl-apollo-tata-steel` once the editor's poster is in, so the
carousel's palette is in step with the cover (iron gate: no hex in this file).
Facts: `notes.md` (storyteller, two sources each). Words: `script.md` (Nvidia v7/v8 voice). Rulebook: `## Structure` in notes.md.

## Slot plan (VISUAL-MATRIX §4)
| # | Rulebook | Slot · look | Source | One-line idea |
|---|---|---|---|---|
| 1 | HOOK | signature · editor poster | `editor-ref:poster` | The editor's poster art + the claim. Still frame. |
| 2 | LOCK-IN (densest) | data · `steel-tube-chart` | `data:steel-tube` | The price (`prices.json`, 24 Aug → 23 Nov) drawn as a hollow steel tube; a ₹2,100 rail runs above it; the tube kinks and drops on Monday 23 Nov (−21.3%, computed); a crack mark for Wednesday's 15% circuit. |
| 3 | BODY 1 → REHOOK 1 | explainer · `briefing-board` | `film-style:briefing-board` | The bill on one briefing wall: two unit cards (tubes · colour-coated) pinned under ₹28,000 crore, a "24.8×" tag, then a red string: debt → new shares → "each share's profit" shrinking. One lesson, one look. |
| 4 | BODY 2 → REHOOK 2 | proof · `money-flow-ledger` | `proof:deal-terms` | Two bars on a filing-style sheet: ₹28,000 crore in (to Tata Steel) vs up to ₹32,266 crore out (₹15,511 cr promoter + ₹16,756 cr open offer) on APL's own shares. The out bar overshoots: "control". |
| 5 | BODY 3 + CLOSING | **WILD** · `price-ladder-conveyor` | `editor-ref:ig-DYSR3Q_oWuy` × steel pipes | Pipes roll on a conveyor and stop by price: promoter ₹2,100 (rolls off the belt, out) · Nuvama ₹1,459 · Axis ₹1,420 · ICICI ₹1,345; one pipe labelled "you" stays on the belt. |
| 6 | MEME + CTA | meme · `jethalal-shock` | `meme:jethalal-shock` | Jethalal's four panels, Anton caps bar; the CTA pill at its foot (`cta`). |
| 7 | CLOSING (receipt) | data · `receipt-ledger` · end card | `data:ledger` | The whole deal in one savable frame (five lines), brand + Follow. `receipt: true`. |

**Why these picks:** briefing-board is the top film-style suggestion for a deal story (options on one wall, A vs B) and carries
the whole structure in one look. The wild comes from the editor's own note on ig-DYSR3Q_oWuy ("instead of fruits we can use logos
or face of CEOs"): the plate conveyor becomes a price ladder of steel pipes, a look no post has used (`wild-looks.json` holds
crt-phosphor and plinko-poster-print only). Runner-up wild: ig-DEuXgyHgsCO's mosaic cutout + stepped flood, the flood drowning a
giant "₹2,100". The meme is the only suggested format with a template on disk.
**Pattern interruption:** poster → light engineering chart → cork briefing wall → paper filing sheet → dark conveyor → photo meme → ledger end card.
Neighbours change ground and medium on every swipe.
**The thread:** the ₹2,100 rail (cover claim → chart rail → the promoter's pipe rolling off) and steel tube as the medium on slides 2, 5, 7.

## Cover test (slide 1, the editor's poster)
- Claim: "Tata Steel pays ₹2,100 a share, yet APL Apollo crashed." (10 words; tension: "yet … crashed"; a claim with a verb)
- One thing: a buyer paying a high price didn't save the stock.
- Gap: why would a deal at ₹2,100 crash the stock to ₹1,670? (slide 2 starts the answer)
- Focal point · claim type ≥ 120 px · contrast ≥ 7 · text ≥ 72 px from left/right edges: checked on the poster when it arrives
- 3-second test: scored on the poster (must be 5/5)

## Slide copy (script.md v2, script_check clean except the two VO-only gates)
| # | Words on the slide |
|---|---|
| 1 | Tata Steel pays ₹2,100 a share, yet APL Apollo crashed. |
| 2 | On Monday, APL Apollo closed **21% lower**, at ₹1,670. If you held ₹1 lakh of it on Friday, it was worth about ₹78,700 by the close. Then on Wednesday, it hit a 15% lower circuit. |
| 3 | The market didn't hate the steel. It hated the bill: **₹28,000 crore**, 24.8 times a year's operating profit, says Axis Capital. APL borrows first, then sells new shares, and both shrink each share's profit. So follow that money. |
| 4 | Tata Steel gets the ₹28,000 crore, but it spends up to **₹32,266 crore** buying APL's own shares. In effect, it swaps its tube business for control of APL. So who holds the rest? |
| 5 | The promoter sells at **₹2,100**, and the open offer takes only 26% of APL. The rest stays with holders like you. The promoter is out, but you're still in. (tags: Nuvama ₹1,459 · Axis ₹1,420 · ICICI ₹1,345) |
| 6 | WHEN TATA STEEL PAYS ₹2,100 A SHARE AND YOUR APL APOLLO STILL FALLS 21% · CTA: Follow Rupee Mechanics, and read the next deal before the crowd does. |
| 7 | Tata Steel's tube units go to APL for ₹28,000 crore. The promoter's 26.38% goes to Tata Steel at ₹2,100. Open offer: ₹2,301.40, up to 26%. Monday: APL −21.3% to ₹1,670, Tata Steel −8.4%. Brokers: ₹1,345 to ₹1,459. |

## Caption (draft)
Tata Steel is paying APL Apollo's promoter ₹2,100 a share. On Monday the stock closed at ₹1,670, and on Wednesday it hit a 15% lower circuit.

Swipe to see the ₹28,000 crore bill, where that money goes, and who is left holding the rest.

The promoter is out. You're still in.

Prices from NSE and Yahoo Finance, deal terms from exchange filings. Not investment advice. We explain; you decide.

## Gates
Colorist `choose` → build → `python3 engine/carousel.py apl-apollo-tata-steel` (rulebook · slot mix · look rotation · wild ·
cover test · contrast · cites · source never shown) → after the editor accepts: `python3 engine/meme.py record apl-apollo-tata-steel jethalal-shock`,
`python3 engine/film_style.py record apl-apollo-tata-steel briefing-board --carousel`.
