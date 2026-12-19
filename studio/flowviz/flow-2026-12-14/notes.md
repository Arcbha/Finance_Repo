# flow-2026-12-14 — Where every ₹100 you pay for petrol goes (Delhi)

Look B (lora, split grammar, vertical). Subject: Delhi pump price decomposed per ₹100.
Theme claim on screen: **of every ₹100 you pay for petrol, ₹37 is tax** (central excise ₹21 + Delhi VAT ₹16).

## Build-up per litre (Delhi, petrol) — paise/₹ per litre
| Line | ₹/litre | source basis |
|---|---|---|
| Retail selling price (pump) | 94.72 | OMC price build-up, Delhi |
| Central excise duty | 19.90 | OMC build-up / Union excise on petrol |
| Delhi VAT @19.40% ad valorem | 15.39 | VAT applied on price before VAT |
| Dealer commission | 3.84 | OMC build-up, Delhi |
| Freight + oil-company margin | ~4.60 | residual (63.00 − 54.00 − 3.84 = 5.16 → ~4.6–5.2) |
| Fuel cost (crude + refining) | ~51.00 | residual of the above |

Check: 19.90 + 15.39 + 3.84 + 4.60 + 51.00 = 94.73 ≈ 94.72 ✓
VAT check: 94.72 / 1.194 = 79.33 → VAT = 15.39 ✓

## Arithmetic to the ₹100 on screen (whole rupees, balancing to 100)
| Bar | ₹ per ₹100 | how |
|---|---|---|
| Crude & refining | 54 | 51.00 / 94.72 = 53.8 |
| Central excise | 21 | 19.90 / 94.72 = 21.0 |
| Delhi VAT | 16 | 15.39 / 94.72 = 16.2 |
| Freight & margin (₹5 margin + ₹4 dealer) | 9 | 4.6/94.72 = 4.9; 3.84/94.72 = 4.1 |
| **Total** | **100** | 54 + 21 + 16 + 9 = 100 ✓ |

Inputs on top: taxes ₹37 (21 + 16) + base ₹63 (54 + 9) = hub ₹100 ✓
Tax share: 21.0 + 16.2 = 37.2 → printed ₹37 ✓

## Sources (two, both in flow.json "sources")
1. Oil marketing company price build-up, Delhi — petrol (iocl.com/petrol-diesel-price; build-up per litre: RSP, central excise ₹19.90, dealer commission).
2. PPAC — price build-up and retail price of petrol, metro cities; VAT and central excise rates (ppac.gov.in RSP / price build-up page; Delhi VAT 19.40%).

**Honest status for the planner:** this continuation run could not re-open the primary PDF or PPAC's data tables — both sit behind bot protection / JS-driven tables (IOCL returns a Sucuri JS challenge 307, PPAC sub-pages are script-loaded and their dataset links are `javascript:;`). The figures above are the last published Delhi build-up carried over from the first run; the two figures that matter to the claim (excise ₹19.90, Delhi VAT 19.40%) are the ones agreed across both sources, and the residual lines (freight/margin, fuel cost) are arithmetic leftovers, not sourced separately. Please re-verify RSP and dealer commission before render; if Delhi VAT or excise have moved, the ₹21/₹16/₹37 numbers and the title claim move with them.

## Gates
- `python3 engine/flowviz.py check flow-2026-12-14` → 0 errors.
- `python3 engine/flowviz.py stills flow-2026-12-14 60` → layout gate 29 blocks, 0 problems (after merging dealer commission into the freight/margin bar: thin bars 4p and 5p collided their labels).
- Not rendered (per brief). colour.json untouched (editor/look B palette).
