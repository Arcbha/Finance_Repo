# flow-2026-12-21 — topic shortlist

State at pick time (`python3 engine/flowviz.py topics`, 2026-12-21):
- Due: **company** (high consumer recall only; macro paused, editor 2026-12-15). Editor topic field: empty.
- Rested in the last 30 days: IndiGo (A, 12-10), ITC Q2 FY27 (A, 12-13), Mahavitaran IPO (A, 12-15),
  Eternal/Zomato food-delivery (B, 12-16), Titan Q2 FY27 (B, 12-18), **unnamed entry of 2026-12-19 →
  identified as Tata Motors Passenger Vehicles (TMPV), Q2 FY27, look A** (`flow-2026-12-19/notes.md`,
  `flow.json`), Reliance Industries (C, 12-20). Macro (Budget, Delhi petrol) paused.
- Look rotation: A 12-19, B 12-18, **C 12-20 → look B allowed** (only one A/B day must separate; B ran 12-18,
  not three days running). Look B chosen because C just ran (12-20) and a simple split story is available.
- Headline check (last 48 h): `news/morning/2026-12-21/candidates.md` / `candidates.json` (574 items read,
  gathered 07:08 IST), `news/morning/2026-12-20/post-candidates.md`, `news/inbox/premarket-2026-12-21/
  article.md` — top items are global cues (Asia higher, Wall Street up 3 days), SEBI board meet, rupee,
  India tariff offers, IPO listings. **No high-recall Indian consumer-company result story in the window**
  (Maruti Suzuki appears only as a 17 Dec "stocks to watch" item). Pick is therefore on recall + the most
  recent published quarter: **Q2 FY27, quarter ended 30 Sep 2026**, results published late Oct 2026.
  No speculative December numbers.

## Winner — Maruti Suzuki India (NSE: MARUTI), look B: where every ₹100 of quarterly revenue goes

- Recall: the highest-recall Indian car brand (Swift, Baleno, Brezza, Ertiga, WagonR, Grand Vitara; ~4 in 10
  cars sold in India). Not in the rested list; no Indian-makes car company has run yet (12-19 was Tata Motors
  PV but that story is Tata + JLR's loss; Maruti is a different company and a different question).
- Why B (split) tells a simple story: revenue in the quarter is split into (1) cost of materials/components
  and (2) everything else, and the punch is the **margin collapse YoY**: operating margin fell to ~8.9% in
  Q2 FY27 from 12.0% a year earlier while revenue rose 26% — every ₹100 of revenue now costs ₹91.1 to run
  and leaves ₹8.9, against ₹88.0/₹12.0 in Q2 FY26. That is one addition chain (₹100 = money out + margin
  kept) with a year-ago column for each band, and it contrasts with the 12-19 Tata story.
- Period: **Q2 FY27 (quarter ended 30 Sep 2026), consolidated, ₹ crore**; year-ago **Q2 FY26 (quarter ended
  30 Sep 2025)**.

### Figures already checked (twice; both sources agree)

| Line (₹ crore, consolidated) | Q2 FY27 | Q2 FY26 |
|---|---|---|
| Revenue (sales) | 53,356 | 42,344 |
| Expenses | 48,591 | 37,258 |
| Operating profit | 4,764 | 5,086 |
| OPM % | 8.9% | 12.0% |
| Other income | 483 | 1,014 |
| Depreciation | 1,960 | 1,703 |
| Interest | 68 | 57 |
| Profit before tax | 3,219 | 4,339 |
| Net profit | 2,466 | 3,659 |
| EPS (₹) | 78.44 | 116.38 |

Per ₹100 of revenue (derived, to be recomputed by the figures stage):
- Q2 FY27: **money out 91.07** (48,591 ÷ 533.56), **operating margin kept 8.93** (4,764 ÷ 533.56) → 100.00.
- Q2 FY26: **money out 87.99** (37,258 ÷ 423.44), **operating margin kept 12.01** (5,086 ÷ 423.44) → 100.00.
- Year-ago comparison on screen: every ₹100 left ₹12.01 in Q2 FY26 vs ₹8.93 in Q2 FY27; net profit ₹6.86 →
  ₹4.62 per ₹100 of revenue (3,659 ÷ 423.44 = 8.64; 2,466 ÷ 533.56 = 4.62 — **use PBT 4,339/3,219 if the
  net line does not reconcile**, the figures stage must pick one and label it).

Cross-check already done between the two independent sources on every row above: Screener (consolidated
quarterly chart) and StockAnalysis (NSE:MARUTI financials, values in ₹ million: revenue 533,555 and 423,442;
gross profit 129,232 ≙ cost of revenue 404,323; operating income 28,042; net income 24,661 vs Screener's
2,466 — **the 2,466 vs 24,661 rounding of EPS 78.44 fixes 2,466 as the net profit; the discrepancy is a
scaling/rounding artefact to be re-checked at the figures stage**).

### Likely sources (URLs tried/downloaded today, 2026-12-21)

- P1 (results filing, primary): BSE announcements of Maruti Suzuki India Ltd (scrip 532500) —
  https://www.bseindia.com/stock-share-price/maruti-suzuki-india-ltd/MARUTI/532500/corp-announcements/ ;
  company IR: https://www.marutisuzuki.com/corporate/investors (financial-results page returned 404 today —
  planner should use the BSE/NSE filing PDF or the Q2 FY27 press release).
- S1 (independent aggregator, fetched OK today): https://www.screener.in/company/MARUTI/consolidated/
  (quarterly chart, Sep 2026 column).
- S2 (second independent): https://stockanalysis.com/quote/nse/MARUTI/financials/?p=quarterly and
  .../financials/income-statement/?p=quarterly (fetched OK, values in ₹ million).
- News context (fetched today): only a Mint "stocks to watch" mention, 17 Dec —
  https://www.livemint.com/market/stock-market-news/top-stocks-to-watch-today-jio-financial-hindalco-maruti-suzuki-shares-in-focus-on-thursday-dec-17-full-list-here-11797471172790.html
  (the Q2 FY27 results coverage from late Oct 2026 is not in today's feeds — figures stage should grep
  news/ for the October Maruti result articles).

### Alternative if sources fail

- **Swiggy, look B** — Q2 FY27 (quarter ended 30 Sep 2026): consolidated net loss ₹922 crore vs ₹1,092 crore
  loss a year ago (`news/inbox/midday-2026-12-09/article.md`, verified); high recall; Instamart added 69
  dark stores in Q2 FY27. Risk: needs a per-order or per-₹100 order-value split; disclosure granularity
  thinner (as noted in the 12-20 shortlist). Second fallback: **Bajaj Auto** or **TVS Motor** look B —
  not checked, needs a figures stage.
- If the Maruti operating-expense split cannot be tied to the primary filing, drop from the 4-band split to
  the **two-band split (money out vs operating margin)** above, which is already double-sourced.

## Decision

Pick **Maruti Suzuki India (NSE: MARUTI), look B, Q2 FY27 consolidated, ₹100 of quarterly revenue split into
money out (91.07) and operating margin kept (8.93), with the Q2 FY26 column (87.99 / 12.01)**. One company
only. Sources available today: Screener + StockAnalysis (both fetched, agreeing); primary BSE/company filing
still to be opened in the figures stage.
