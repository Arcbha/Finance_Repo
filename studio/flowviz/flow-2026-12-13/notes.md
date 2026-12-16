# flow-2026-12-13 — ITC, Q2 FY27: where every ₹100 of revenue goes

Subject: ITC Ltd, consolidated, quarter ended 30 September 2026 (Q2 FY27). Look A (revenue → costs → profit).
All figures ₹ crore unless stated. On-screen numbers are per ₹100 of "money in" (see base below).

## Base (why the divisor is what it is)

The quarterly statement books revenue gross of duties and then deducts them as an expense line:

- Revenue from operations 30,578.40 = products 30,431.01 + other operating revenue 147.39
- less Excise duty (incl. GST compensation cess) 10,309.77 → **net sales 20,268.63**

Look A works on what the company actually kept to spend, i.e. net sales:

- Net sales 20,268.63
- + other income 507.36 + share of associates 96.96 − exceptional item 25.66 = **other income, net 578.66**
- **Base = 20,268.63 + 578.66 = ₹20,847.29 crore → "₹100 ITC took in"**

Cross-check of the base: costs + tax + profit = 9,214.91 + 3,522.37 + 1,886.52 + 528.87 + 1,465.29 + 4,229.33 = 20,847.29 ✅ (identical to the base, so the flow needs no plug).

Divisor = 208.4729 (₹ crore per 1 point of the ₹100 scale).

## Per-₹100 arithmetic (each on-screen node)

| Node | ₹ crore | ÷ 208.4729 | one source | second source |
|---|---|---|---|---|
| Net sales | 20,268.63 | 97.22 | ITC stmt: 30,578.40 − 10,309.77 | Screener Sales 20,269; StockAnalysis revenue 202,686mn = 20,268.6 |
| Other income, net | 578.66 | 2.78 | ITC stmt: 507.36 + 96.96 − 25.66 | Screener "Other income" 579 |
| Raw materials & goods | 9,214.91 (7,729.01 + 1,666.59 − 180.69) | 44.20 | ITC stmt lines as shown | StockAnalysis gross profit 110,537mn ⇒ cost of revenue 92,149mn = 9,214.9 |
| Running costs (other expenses) | 3,522.37 | 16.90 | ITC stmt | Screener Expenses 14,624 = 9,215 + 1,887 + 3,522 (same three lines) |
| Employees | 1,886.52 | 9.05 | ITC stmt | same Screener identity (14,624 − 9,215 − 3,522 = 1,887) |
| Depreciation & interest | 528.87 (490.60 + 38.27) | 2.54 | ITC stmt | Screener Depreciation 491 + Interest 38 |
| Tax | 1,465.29 | 7.03 | ITC stmt | Screener PBT 5,695 − Net profit 4,229 = 1,466; tax rate 26% |
| Profit | 4,229.33 (owners 4,168.40 + NCI 60.93) | 20.28 | ITC stmt | Screener Net profit 4,229, EPS 3.33; StockAnalysis net income 41,684mn = 4,168.4 |

Node sum 44.20 + 16.90 + 9.05 + 2.54 + 7.03 + 20.28 = 100.00 ✅. Left column 97.22 + 2.78 = 100.00 ✅.

## Context / caveats (not all on screen)

- Excise duty in the quarter was 10,309.77 against 1,754.23 a year earlier, and gross revenue 30,431.01 against 21,046.9 — the duty change grosses up reported revenue, so net sales (20,268.63 vs 19,501.6, +3.9%) is the comparable line. This is why the flow is built on net sales and the excise line is only in the sales node's note.
- Profit fell year on year (4,229.33 vs 5,186.55, −18.5%) on higher other expenses and a one-off of −25.66; the flow is a mix snapshot, not a growth story.
- "Other income, net" is bundled (treasury income + associates − one-off) so the flow closes exactly to 100.
- Everything is consolidated. Never a buy/sell call; no news source named on screen.

## Sources

1. ITC Ltd, Q2 FY2027 consolidated financial results statement (quarter ended 30 Sep 2026), fetched from itcportal.com quarterly-results page:
   https://www.itcportal.com/content/dam/itc-corporate/pdfs/financial-result/quarterly-results-2026-2027/september-2026/ITC-Financial-Result-Q2-FY2027-cfs.xlsx
   (press release PDF in the same folder: ITC-Press-Release-Q2-FY2027.pdf)
2. Screener.in, ITC consolidated quarterly results: https://www.screener.in/company/ITC/consolidated/
3. StockAnalysis, ITC quarterly income statement (NSE): https://stockanalysis.com/quote/nse/ITC/financials/?p=quarterly

Primary for every line item is (1); (2) and (3) are independent checks. ITC's own site was the only filing host used — BSE/NSE API endpoints returned no data from here.
