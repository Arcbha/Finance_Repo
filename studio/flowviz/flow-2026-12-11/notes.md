# flow-2026-12-11 — Union Budget 2026-27, the Centre's rupee (look B, macro)
Sources: (1) Budget at a Glance 2026-27 pp.2-3 "Rupee Comes From / Goes To" (indiabudget.gov.in/doc/Budget_at_Glance/bag1.pdf); (2) Union Budget speech 2026-27 (indiabudget.gov.in/doc/Budget_Speech.pdf) for fiscal deficit / borrowing.
In (paise per ₹1): corp tax 18 + income tax 21 + customs 4 + excise 6 + GST & other 15 + non-tax 10 + non-debt capital 2 = 76; borrowings & other liabilities 24; total 100.
Out: interest 20; states' share 22 + FC/other transfers 7 + CSS 8 = 37; central sector schemes 17; defence 11; subsidies 6 + civil pensions 2 + other 7 = 15; total 100.
Cross-check (bag1 p.1, BE 2026-27, ₹ crore): interest 14,03,972; borrowings & other liabilities 16,95,768; total expenditure 53,47,315 (net of states' share of taxes, hence shares are of the gross rupee).

## Desk (desk-editor, 2026-12-11, final, frame-0060)
Verdict: 3 fixes, then PASS. Figures: 76+24=100 and 20+37+17+11+15=100 match notes; ₹-crore cross-check holds (interest 14.04 / gross ~70.7 lakh cr = 20p; borrowings 16.96 / 70.7 = 24p). SEBI-safe, no hype, no advice, no outlet named.
1. Footer takeaway collides with the brand mark: "borrowed" runs under the logo (y 1550-1600). Shorten the line or move brand.x right so they never overlap. The render also reads "Interest takes 20p of every ₹1 — nearly the 24p borrowed" but flow.json says "Interest takes 20p, almost the 24p borrowed": sync them, one version only.
2. "Subsidies 15p" is wrong as a headline: subsidies are 6p, civil pensions 2p, other 7p (notes line 4). Rename the label "Subsidies, pensions & other" (or "Other"), note "subsidies 6p · pensions 2p".
3. "CSS" is unexplained jargon. Replace "transfers, CSS" with "states' tax share & state schemes" (plain words); also say what "borrowed" includes in one line in notes ("borrowings & other liabilities").
Cold read: PASS after fixes (Centre, paise, Budget 2026-27 are all stated; each band labelled). Ceiling: matches the reference Sankey grammar; does not beat it. Minor: title sits ~28px from the right edge; pull in a little if easy.
Note: "borrowed" = borrowings and other liabilities.
Desk round 2: fixes applied (footer shortened, Other label, CSS removed) — PASS.
