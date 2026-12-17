# Midday deep dive 2026-12-17 — gold-loan lenders (c1)

Internal notes. Never print the news source name on a slide.

## Lens and stake
- Subject: Muthoot Finance, Manappuram Finance, IIFL Finance (full names on first use).
- Lens: sector. "When gold falls, the loan book shakes."
- Stake (one line): a gold loan is a bet on gold's price, so a fall in gold shrinks the cushion behind every loan.
- Angle: the chain from gold price → loan-to-value cushion → top-ups or auctions → credit cost. No headline explains it.

## Facts table

| # | Claim | Figure | Source A | Source B | Status |
|---|---|---|---|---|---|
| F1 | Gold-loan stocks down 7–17% quarter-to-date vs Nifty about +16% | 7–17% / ~16% | Mint, 17 Dec 2026 (JPMorgan note as reported) | none found | **SINGLE-SOURCE — do not plan on a slide** |
| F2 | JPMorgan: gold AUM growth 3% QoQ in Q3 FY27 vs 10% QoQ in H1 FY27 | 3% / 10% | Mint, 17 Dec 2026 | none found | **SINGLE-SOURCE — do not plan on a slide** |
| F3 | JPMorgan: credit costs 150 bps in H2 FY27, +27 bps vs H1 | 150 bps / +27 bps | Mint, 17 Dec 2026 | none found | **SINGLE-SOURCE — do not plan on a slide** |
| F4 | JPMorgan estimate: domestic gold prices could fall ~10% QoQ in the December quarter | ~10% (estimate) | Mint, 17 Dec 2026 | none found | **SINGLE-SOURCE — estimate, attribute to JPMorgan if used** |
| F5 | MCX gold Rs 1,26,494 per 10 g, +1.7% on the day (Thu 17 Dec) | ₹1,26,494 / +1.7% | Mint, 17 Dec 2026 | none found (search returned no 17 Dec MCX report; late-Nov reports put MCX near ₹1.21–1.24 lakh) | **SINGLE-SOURCE — do not plan on a slide** |
| F6 | Spot gold $3,678.90/oz, +0.6% by 04:54 GMT | $3,678.90 | Mint, 17 Dec 2026 | none found | **SINGLE-SOURCE — context only, not on slides** |
| F7 | 83% CME FedWatch probability of a US rate hike in January | 83% | Mint, 17 Dec 2026 (cites CME FedWatch) | none checked | **SINGLE-SOURCE — do not plan on a slide** |
| F8 | RBI: lenders must keep LTV within tiers by loan size: up to ₹2.5 lakh 85%; ₹2.5–5 lakh 80%; above ₹5 lakh 75% | 85 / 80 / 75 % | RBI Lending Against Gold and Silver Collateral Directions 2025, para 19 table (rbi.org.in FS notification Id=12859; PDF rbidocs LENDING09042025) | TaxGuru and secondary summaries of the same directions (search) | **VERIFIED (RBI primary + summary)** |
| F9 | LTV = outstanding loan ÷ value of pledged collateral on that day; must hold through the tenor (ongoing) | definition | RBI directions para 6(v) and para 20 | secondary summaries | **VERIFIED** |
| F10 | Compliance date for the directions: no later than 1 April 2026 | date | RBI directions para 4 | secondary summaries | **VERIFIED** |
| F11 | Gold-loan lenders' shares: the three named lenders; Manappuram downgraded to Neutral; targets | — | Mint | none | **Targets and ratings are NOT for copy (SEBI, no advice)** |
| F12 | JPMorgan initiated coverage Aug 2026 with Overweight on all three (targets ₹750 IIFL, ₹3,400 Muthoot, ₹395 Manappuram) | — | Business Today / newskarnataka / stockgro via search, Aug 2026 | — | Partial corroboration of the ₹395 baseline only. No ratings or targets on slides. |

### Correction to the menu
- midday.json candidate c1 lists "RBI gold-loan LTV rule (75%)". **Wrong as a headline number.** The directions are tiered (85 / 80 / 75 %) by loan size. Use the tiers if the RBI cap is mentioned; never print "75%" alone.

## What is verified vs not
- **Verified:** RBI LTV tiers, definition, ongoing-through-tenor rule, compliance date (F8–F10).
- **Not verified (single-source, Mint only):** every JPMorgan figure (F1–F4), the MCX price and move (F5), spot gold (F6), the US hike odds (F7).
- Sanity note: the Mint spot price ($3,678.90) and MCX price (₹1,26,494) imply a wide spot-to-MCX gap at the rupee rate in the menu (~92.41): ~₹1.09 lakh before duty vs ₹1.26 lakh. Re-check MCX and spot before any price line prints.

## Second source still missing
- Need an ET, BSE/NSE filing or company page carrying the JPMorgan figures (F1–F3) and MCX 17 Dec.
- Searches for a second source (JPMorgan note, MCX 17 Dec, Manappuram ₹300 Neutral) returned nothing for 17 Dec 2026.
- Consequence: **the plan uses only verified facts (RBI rules) and the mechanism.** JPMorgan numbers stay off slides unless a second source appears before the desk stage.

## Insights (non-obvious, verifiable from the RBI rule)
1. A gold loan is sized as a share of the gold's value (the LTV cap). The cap is tiered (85 / 80 / 75 %) and must hold every day through the tenor, so a fall in gold price cuts the cushion on loans already made.
2. When the cushion shrinks, the borrower must top up or the lender may auction the pledged gold. The lender's risk shows first in stage 2/3 loans and credit costs, not in the gold itself.
3. The stock moved on the quarter's gold path, not today's tick: gold rose 1.7% today (per the single source) while lender stocks were already down. Frame as the quarter, not the day.

## Stake and mechanism (plain words, for the storyteller)
- Example (75 % tier, loans above ₹5 lakh): you borrow ₹75 against gold worth ₹100. Gold falls 10% → the pledged gold is worth ₹90 → the loan is now 83 % of its value, above the 75 % cap → top-up or auction. (Illustrative arithmetic, not a company figure.)
- Keep examples generic (no company figures) until a second source confirms the JPMorgan numbers.

## Structure map (8 slides, deep dive; slide 7 closing, slide 8 solo follow; no summary slide)
- Slide 1 cover — claim: "Gold falls, the loan book shakes" (or "When gold falls, lenders feel it"). Tension word: falls. One focal point: a gold coin / bar on a loan form, with the gold-loan pledge as the visual idea.
- Slide 2 lock-in — the mechanism in one sentence: a gold loan is a loan against the gold's value.
- Slide 3 body 1 (insight 1) — the LTV cap by size: 85 / 80 / 75 %, held daily.
- Slide 4 proof — the chain: gold down → cushion smaller → top-up or auction (RBI definition).
- Rehook 1 (end of slide 4) — "A falling price doesn't just cost the borrower. It hits the lender's book."
- Slide 5 body 2 (insight 2) — stage 2/3 loans and credit costs rise first. (No JPMorgan figures unless second source.)
- Slide 6 proof / data — the three lenders named, no ratings, no targets.
- Slide 7 rehook 2 → closing line: the last line (see below).
- Slide 8 — solo "Follow The Rupee Magazine" line (own words, from this story; `engine/follow.py check`).

## Last line (provisional)
- "Gold is the collateral. The loan book is the bet."

## CTA
- One ask only. No buy/sell call. Suggested: "Check the loan-to-value on your own gold loan before you sign."

## Desk notes
- No Overweight, no targets (₹740, ₹3,200, ₹300), no buy call (SEBI).
- Never name the news source on any printing slide.
- Full company names on first use: Muthoot Finance Ltd, Manappuram Finance Ltd, IIFL Finance Ltd.
- Attribute JPMorgan on any printed JPMorgan figure, and only after a second source confirms it.

## Sources (URLs)
- Mint article (input, single source for market and JPMorgan figures): https://www.livemint.com/market/stock-market-news/gold-rates-fluctuations-impact-iifl-finance-vs-muthoot-vs-manappuram-shares-jpmorgan-warns-of-worst-quarter-in-20-yrs-11797486913725.html
- RBI, Lending Against Gold and Silver Collateral Directions 2025 (FS notification): https://www.rbi.org.in/Scripts/FS_Notification.aspx?Id=12859
- RBI directions PDF: https://rbidocs.rbi.org.in/rdocs/content/pdfs/LENDING09042025_2F2BC9F84EA1C42D39DD4FAAE8CBB7DA8.PDF
- Secondary summary of the RBI directions (search): https://taxguru.in/rbi/rbi-issues-gold-silver-loan-directions.html
- Aug 2026 JPMorgan initiation (partial corroboration of the ₹395 baseline only): https://newskarnataka.com/finance/why-gold-loans-are-booming-in-india-jpmorgan/22082026/

## Edition research
- `python3 engine/edition.py midday-2026-12-17 --research 2026-12-17` ran: printed `[]` (no output).

## Prices
- Not planned: no chart in this stage. prices.json is needed only if a chart is added later (NSE and Yahoo closes for the three stocks).
