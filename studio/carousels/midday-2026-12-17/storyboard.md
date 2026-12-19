# Storyboard — midday-2026-12-17 (facts plan, edition explained, shape your-money)

Slot plan (no colours; the colorist writes color.json; no art written here):

| slide | slot | layout | look | motif | picture (kind) | idea | cite |
|---|---|---|---|---|---|---|---|
| 1 | signature | centered-poster | gold-loan-pledge-poster | object | gold coin on a loan form (metaphor) | cover: gold falls, the loan book shakes | — |
| 2 | data | split-horizontal | ledger-share-bars | bars | pledged gold bangle on a counter (literal) | lock-in: gold is most of the book at Muthoot and IIFL (92% / 53%) | muthoot_gold_share |
| 3 | signature-follow | stack-bottom | rbi-tier-ticket | ticket | pawn-style ticket + gold tray (metaphor) | RBI caps 85 / 80 / 75 % by loan size, held daily · follow3 line | rbi_ltv_tiers |
| 4 | explainer | stack-top-left | jeweller-scale-explainer | machine | jeweller's scale, gold vs banknotes (literal) | illustrative ₹75 on ₹100; 10% fall → 83 % of value, over the cap | rbi_ltv_definition |
| 5 | wild | diagonal | cracked-ledger-wild | table | cracked gold bar on a bank ledger (metaphor) | the lender's book takes the risk: top-up or auction | rbi_ltv_definition |
| 6 | proof | cards-grid | lender-cards-proof | file | sealed pledge files in trays (literal) | gold-loan AUM: Muthoot ₹1,93,212 cr +46 %, IIFL ₹65,729 cr +90 % | muthoot_gold_aum |
| 7 | explainer | split-vertical | watch-list-explainer | object | gold price board, unlit (literal) | when gold falls the lenders' books take the hit; RBI rule from 1 April 2026; no CTA | rbi_compliance_date |
| 8 | end | centered-poster | solo-follow-end | — | none (end card) | solo follow: "Gold is the collateral. The loan book is the bet." | — |

Checks run: `engine/edition.py midday-2026-12-17` → OK · `engine/grammar.py` plan rows ✓ · `engine/follow.py check` ✓ · `engine/caption.py check` ✓.

Notes for the planner and the desk:
- Cites use keys added at the foot of notes.md (rbi_ltv_tiers → F8 etc.); the rows themselves are unchanged.
- Slide 2 carries one comparison (gold share of loan book); both figures are VERIFIED computed rows.
- Single-source JPMorgan figures (F1–F4), MCX / spot gold (F5–F6), Manappuram gold-loan figures (M1–M4), IIFL standalone (I4) and all ratings or targets stay off the slides.
- Slide 5 names "top-up or auction" as the lender's remedy; the cited RBI row (F9) states the LTV must hold through the tenor but not the auction step. The desk should confirm the auction wording against the RBI directions before the copy draft.
- Slide 3 is the signature-follow; its follow line is own words (follow.py check ✓).
- No colour, palette, medium or art fields written here; the cover strategist adds `poster` and the colorist adds color.json.
