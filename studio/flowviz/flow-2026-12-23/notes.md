# flow-2026-12-23 — Tata Consumer Products, Sep 2026 consolidated quarter

Look A · where ₹100 of revenue goes. Every figure on screen is derived from the primary filing and tied to an independent source.

## Sources

1. **Primary — company filing.** Tata Consumer Products Limited, *Unaudited Consolidated Financial Results for the quarter and six
   months ended September 30, 2026* (listed on the company's investors-information page):
   https://www.tataconsumer.com/sites/g/files/gfwrlq316/files/2026-10/Sebi%20Results_Sep2026_q2.pdf
   - Mirror (same statement reproduced, table headed "Unaudited Consolidated Financial Results for the quarter and six months ended
     September 30, 2026"): https://financialfilings.com/filings/tata-consumer-products-limited/interim-quarterly-report/2026/74754828/
2. **Independent — screener.in**, TATACONSUM consolidated quarterly results (Sep 2026 column):
   https://www.screener.in/company/TATACONSUM/consolidated/#quarters
   Sales 5,661 · expenses 4,878 · operating profit 783 · other income 31 · interest 26 · depreciation 164 · PBT 625 · net profit
   470. Sep 2025: sales 4,966 · expenses 4,294 · operating profit 672 · net profit 407. Ties to the filing at ₹ crore rounding.

Both are listed in `flow.json` → `sources`. The news source is not named anywhere.

## Sep 2026 quarter (consolidated), ₹ crore → per ₹100 of revenue

Revenue from operations = **5,661.13**. Scale factor: divide by 5,661.13 and multiply by 100.

| Line | ₹ crore | arithmetic | per ₹100 |
|---|---|---|---|
| Materials & goods | 3,301.98 | materials consumed 2,032.29 + purchases of stock-in-trade 1,274.59 − change in inventory 4.90 | **58.33** |
| Other running costs | 1,100.17 | other expenses | **19.43** |
| Staff | 475.76 | employee benefit expense | **8.40** |
| Operating profit (residual) | 783.22 | 5,661.13 − 3,301.98 − 1,100.17 − 475.76 | **13.84** |
| **Sum** | 5,661.13 | | **100.00** |

Per-₹100 values are rounded to two decimals so the four bands sum to exactly 100.00 (a one-decimal split reads 99.9). Band values in
`flow.json`: rev 100, mat 58.33, oth 19.43, stf 8.40, op 13.84 — labels equal bands (tolerance 0.03).

**What ₹13.84 means:** operating surplus *before* depreciation, interest and tax — not profit and not a company-defined EBITDA line.
The company's own **adjusted EBITDA of 794** is excluded: it is a distinct definition (adds back other items) and is not comparable to
this residual. Below operating profit, the group reports other income 31, interest 26 and depreciation 164, giving PBT 625 and
**net profit 470.14 → ₹8.3 per ₹100** (470.14 / 5,661.13 × 100 = 8.30). Shown in the takeaway line, not as a fifth band.

## Prior year — Sep 2025 quarter, same basis

Revenue 4,965.90. Materials 1,984.40 + 957.46 − 65.53 = 2,876.33 (57.92). Staff 406.70 (8.19). Other expenses 1,011.09 (20.36).
Operating profit residual 4,965.90 − 2,876.33 − 406.70 − 1,011.09 = **671.78 → ₹13.53 per ₹100**. Group net profit 406.51 → **₹8.2**
per ₹100 (8.19).

So the operating surplus per ₹100 rose from ₹13.53 to ₹13.84; net profit per ₹100 rose from ₹8.2 to ₹8.3. Both comparisons appear in
the takeaway.

## Build

Look A palette and code renderer only; no runtime edits, no external assets, no image models. Brand: The Rupee Magazine mark
(bottom-right). Check: `python3 engine/flowviz.py check flow-2026-12-23` → 0 errors; stills frame 60 inspected and readable.
