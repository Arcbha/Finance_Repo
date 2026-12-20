# flow-2026-12-20 — topic shortlist

State at pick time (`python3 engine/flowviz.py topics`, 2026-12-20):
- Due: **company** (high consumer recall only; macro paused, editor 2026-12-15).
- Rested in last 30 days: IndiGo (look A, 12-10), ITC (A, 12-13), Mahavitaran (A, 12-15),
  Eternal/Zomato food-delivery (B, 12-16), Titan (B, 12-18), Tata Motors PV (A, 12-19); macro:
  Union Budget, Delhi petrol (paused).
- **Look A ran last (12-19); B ran 12-18 → look C (rank, two dated columns) is cleanest; B is second choice.**
- Headline check: ET/Mint morning candidate files (`news/morning/2026-12-19/*candidates.md`,
  2026-12-18) carry no high-recall Indian consumer company story in the 48 h window; items are
  global cues, gold, Kotak–IndusInd, IOC dividend, Patanjali Foods buyback. So the pick is made on
  recall first, and a recent **published quarterly period** (Q2 FY27, quarter ended 30 Sep 2026) is used.
  No speculative December 2026 figures.

## Winner — Reliance Industries (RIL), look C: segment ranking 2016 vs 2026

Why: the most-recalled Indian consumer name (Jio, Reliance Retail, Reliance Digital, Campa). Not rested.
Look C hasn't run for a company yet (all company runs were A/B) and the story is a real order change:
in FY16 (2015-16) refining/petrochemicals (O2C) was ~86% of revenue and no retail or digital line existed at
scale; in FY26 (2025-26) RIL reports four segments — **O2C, Retail, Digital Services (Jio), Oil & Gas** —
and Digital Services + Retail together are now 42% of segment revenue (1,402,030 of 3,306,010 in Q2 FY27);
in FY16 they were zero — Jio launched Sep 2016. Rank table by revenue (two dated columns, bands cross), FY16 vs FY26, is a clean
"rank" flow; a Q2 FY27 vs Q2 FY26 segment cut is the same story at quarter granularity.

Verified already accessible from this sandbox (for figures stage, not built yet):
- **Primary/aggregate 1:** StockAnalysis NSE:RELIANCE quarterly (Q2 FY27, ₹mn): revenue 3,306,010 (= ₹3,30,601 cr);
  segments Q2 FY27: O2C 2,316,010, Retail 917,170, Digital Services 484,860, Oil & Gas 60,200, Other 253,170;
  Q2 FY26 revenue 2,546,230. https://stockanalysis.com/quote/nse/RELIANCE/financials/?p=quarterly
  (segments shown on the same quarterly page, metrics view)
- **Primary/aggregate 2:** Screener.in RELIANCE consolidated (₹cr): Sep 2026 Sales 3,30,601, Expenses 2,73,985,
  Operating Profit 56,616, Other Income 5,793, Interest 8,481, Depreciation 15,315, PBT 38,613, Net Profit 29,550;
  Jun 2026 Sales 3,09,468, NP 23,196. https://www.screener.in/company/RELIANCE/consolidated/
- **Company filing to pull in figures stage:** RIL Q2 FY27 unaudited results (NSE/BSE, ~Oct 2026) and the
  investor presentation with segment revenue/EBITDA tables; RIL annual report FY26 for FY16 segment restatement
  (Jio launched Sep 2016 — FY16 has no Digital Services line, so rank table uses Oil & Gas / O2C / Retail vs
  4 segments, or FY17 vs FY26 to keep a 3-to-4 line comparison). Confirm exact FY16/FY17 segment figures then.
- **Independent corroboration to pull:** Mint/ET/Business Standard RIL Q2 FY27 results coverage, and RIL
  FY26 annual report segment note. Every on-screen number will need two sources in notes.md.

Comparison proposed: revenue rank **FY16 (2015-16) vs FY26 (2025-26)** segments (two dated columns);
fallback **Q2 FY26 vs Q2 FY27** if FY16 split can't be double-sourced. Takeaway: Jio (Digital Services) went
from 0 to ~15% of revenue.

## Backup 1 — Maruti Suzuki, look C: India carmaker revenue ranking (top listed carmakers, two dated years)
High recall (Alto, Swift, Brezza, Ertiga; every Indian knows a Maruti). Look C = rank column change.
March-quarter results are recent (Q4 FY26, Mar 2026) — no FY27 yet. Data: StockAnalysis NSE:MARUTI
Q2 FY27 revenue 533,555 mn (₹53,356 cr), Q1 FY27 524,698; ranking table vs Tata Motors PV, M&M, Hyundai
needs official Q4 FY26 filings — more work, lower story punch than RIL's Jio shift.

## Backup 2 — Swiggy, look B: of every ₹100 of order value on Swiggy Instamart/food, where does it go
High recall (Swiggy, Instamart, IPL sponsor). Look B ran 12-18 (Titan) → allowed (not three in a row since
12-19 was A). StockAnalysis NSE:SWIGGY Q2 FY27 revenue 75,710 mn (₹7,571 cr), net profit –9,220 mn
(₹–922 cr, loss); Q2 FY26 data to confirm. Risk: Swiggy's loss + heavy NV/ESO disclosure — fewer public
granular lines than Eternal's letter; prefer only if RIL numbers fail to double-source.

## Decision
Pick **Reliance Industries, look C (rank, two dated columns)**. If the FY16 segment split cannot be
double-sourced in the figures stage, fall back to two dated-quarter columns (Q2 FY26 → Q2 FY27) which are
already double-sourced above.
