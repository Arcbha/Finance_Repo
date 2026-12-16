# flow-2026-12-16 — Of every ₹100 you order on Zomato, ₹10 is what Eternal keeps

Look B (lora, split grammar, vertical). Subject chosen from the candidate list: **candidate 1, Eternal
(Zomato) food-delivery per-order economics** — the look-B brief. Figures verified from the company's own
Q2 FY27 shareholder letter (NSE filing) and two independent write-ups; no numbers carried over.

The 100% is **food-delivery order value (NOV) for Q2 FY27 (Jul–Sep 2026): ₹11,445 crore**, net of
discounts, as disclosed in Annexure A of the shareholder letter. Within that ₹100:
**₹10.3 is Eternal's contribution** (revenue less direct costs) and **₹89.7 is everything the
order costs outside that line** — restaurant, rider, and other direct costs. Adjusted EBITDA
(₹627 crore, 5.5% of NOV) is the after-overheads number, so it is a note, not a band.

## Arithmetic (₹ per ₹100 of NOV)

| Band | ₹ per ₹100 | working |
|---|---|---|
| Contribution (kept) | 10.3 | 1,180 / 11,445 × 100 = 10.310 → 10.3 |
| Restaurants, rider & other order costs | 89.7 | 100 − 10.3 = 89.7 |
| **Total** | **100** | 10.3 + 89.7 = 100 ✓ |

Cross-check on the same ₹100 (not bands, printed as notes):
- Adjusted EBITDA 627 / 11,445 = 5.48% → 5.5% of NOV (Q2 FY26: 503 / 9,848 = 5.11% → 5.3% as filed).
- Contribution % by quarter, as filed in Annexure A: 10.4% (Q2 FY26) · 10.4% (Q3 FY26) ·
  10.2% (Q4 FY26) · 10.2% (Q1 FY27) · 10.3% (Q2 FY27). The year-ago comparison on screen is therefore
  **10.3% vs 10.4%**; the Q1 FY27 10.2% figure is not the year-ago base.
- NOV growth: 11,445 vs 9,848 = +16.2% on the crore figures; the letter prints +21.5% YoY on its own
  restated basis. The reel quotes no growth rate, so no conflict is shown on screen.

## Sources (both per figure)

**Primary — Eternal Ltd, Q2 FY27 shareholder letter + Annexure A (NSE filing, 21 Oct 2026)**
https://nsearchives.nseindia.in/corporate/ZOMATO_21102026152512_SHLsigned.pdf
Food delivery NOV ₹11,445 cr (Q2 FY27), ₹9,848 cr (Q2 FY26), ₹9,423 cr (Q1 FY27); contribution
₹1,180 cr / 10.3% (Q2 FY27), ₹1,023 cr / 10.4% (Q2 FY26); Adjusted EBITDA ₹627 cr / 5.5% (FY27),
₹503 cr / 5.3% (FY26).

**Second source — Moneycontrol, Motilal Oswal note on Eternal Q2 FY27 (21 Oct 2026)**
https://www.moneycontrol.com/news/business/stocks/buy-eternal-target-of-rs-420-motilal-oswal-14057511.html
Food delivery NOV ₹114.5 bn (₹11,450 cr); food-delivery adjusted EBITDA 5.5% of NOV, down 10 bp QoQ.

**Second source — Business Today, "Eternal Q2 earnings: net profit rises 92%" (21 Oct 2026)**
https://www.businesstoday.in/latest/corporate/story/eternal-q2-net-profit-rises-92-to-rs-125-crore-revenue-jumps-77-6-562828-2026-10-21
Food delivery NOV ₹11,445 crore, up 21%; consolidated revenue ₹24,138 cr; net profit ₹125 cr.

**Second source — Deccan Herald, same results (21 Oct 2026)**
https://www.deccanherald.com/business/companies/eternal-q2-net-profit-rises-92-to-rs-125-crore-revenue-up-776-4190565
Confirms the ₹11,445 crore food-delivery NOV line.

## Who this affects (two lines, plain language)

Every time you tap "place order" on Zomato, ₹100 of your bill is booked as an order — and Eternal keeps
about a tenner of it as contribution, while the restaurant, the rider and the cost of the trip take the
other ₹90. So a small slice of your bill decides whether the delivery business makes money at all.

## Caption

For every ₹100 you spend on a Zomato order, about ₹10 stays with Eternal — and that slice has barely
budged in a year. Order value ₹11,445 crore, contribution ₹1,180 crore (10.3%), Adjusted EBITDA 5.5%,
Jul–Sep 2026. Source: Eternal Q2 FY27 shareholder letter (NSE, 21 Oct 2026) · corroborated by
Moneycontrol and Business Today.

## Checks

- `python3 engine/flowviz.py check flow-2026-12-16` → 0 errors (bands balance, printed numbers equal bars)
- `python3 engine/flowviz.py stills flow-2026-12-16 60` → layout gate: 21 text blocks, 0 problems
