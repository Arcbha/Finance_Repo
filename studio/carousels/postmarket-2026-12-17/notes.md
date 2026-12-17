# Notes · postmarket-2026-12-17 (picks stage) · written 15:29 IST, session closing 15:30

STATUS: CLOSING FIGURES NOT CONFIRMED. Do not ship slide 2 or the closing lines until NSE/BSE closes are read after 15:30 and the Yahoo check agrees within 0.1%.

## Blockers
- NSE (nseindia.com) returned HTTP 403 to curl; NSE bhavcopy/indices not read. Yahoo `.NS` values only (second source half-done).
- FII/DII provisional for 17 Dec: not found. 16 Dec figures disagree: Mint ₹1,943.84 cr net buy (FII), ET ₹1,984.41 cr. Resolve before use.
- Tomorrow's calendar (results, data, IPOs): not sourced.
- Leading sectors (slide 4): not sourced.

## Closing / index figures
| Figure | Value | Source 1 | Source 2 | Status |
|---|---|---|---|---|
| Nifty 50 (17 Dec, latest) | 25,657.8 | Yahoo ^NSEI chart API (regularMarketPrice, 15:28 IST) | NSE — 403 | provisional, unverified |
| Nifty 50 prior close (16 Dec) | 25,666.7 | Yahoo ^NSEI chart API | NSE — 403 | unverified |
| Nifty 50 close (15 Dec) | 25,900.60 | Yahoo ^NSEI | copy-lessons cite the same figure (not a source) | unverified |
| Nifty intraday 17 Dec | open 25,596, low 25,481 | Mint 09:46 IST | — | intraday only |
| Sensex (17 Dec, latest) | 83,577.5 | Yahoo ^BSESN | BSE — not read | provisional |
| Sensex prior close (16 Dec) | 83,537.32 | Yahoo ^BSESN | BSE — not read | unverified |
| Sensex (15 Dec) | 84,459.91 | Yahoo ^BSESN | copy-lessons (same) | unverified |
| Bank Nifty (17 Dec, latest) | 63,591.6 | Yahoo ^NSEBANK | NSE — 403 | provisional |
| Bank Nifty prior (16 Dec) | 63,250.95 | Yahoo ^NSEBANK | NSE — 403 | unverified |
| India VIX (latest) | 14.19 (prior 14.58 on 16 Dec per Yahoo table) | Yahoo ^INDIAVIX | NSE — 403 | provisional |
| Breadth (advances/declines) | not found | — | — | MISSING |

Yahoo's regular market price is the intraday value at fetch time, not the closing print.

## Macro
| Figure | Value | Source 1 | Source 2 | Status |
|---|---|---|---|---|
| Brent, 17 Dec | $88/bbl, +5.5% since Tue close | ET bonds https://economictimes.indiatimes.com/markets/bonds/india-bonds-slip-as-brent-surges-5-5-in-two-sessions-fans-inflation-worries/articleshow/136810686.cms | ET rupee https://economictimes.indiatimes.com/markets/forex/forex-news/rupee-falls-28-paise-to-92-41-against-us-dollar-in-early-trade/articleshow/136810638.cms (Brent +2.11% to $88 early) | two sources, early-trade values; Mint says above $86; Yahoo BZ=F 85.80 (futures, unreconciled) |
| USD/INR | 92.41 early (open 92.30, range 92.27–92.43); Wed close 92.13 | ET rupee | Yahoo INR=X 92.31 (last tick) | early trade; Yahoo tick not a close |
| 2036 G-sec yield | 7.2355% at 09:50 IST; Wed 7.2115% | ET bonds | — | ONE source |
| Nov CPI | 6.17%, above RBI 2–6% band 2nd month | ET bonds | — | ONE source: add a second (MoSPI) |
| 5-yr OIS | 6.4350% (+4 bp) | ET bonds | — | ONE source |
| Dollar index | 106.19 | ET rupee | — | ONE source |
| RBI hikes | 75 bp over last two meetings | ET bonds | — | ONE source |

## Stocks
| Figure | Value | Source 1 | Source 2 | Status |
|---|---|---|---|---|
| Patanjali Foods low | −9% to ₹300 (BSE), 52-week low | Mint https://www.livemint.com/market/stock-market-news/patanjali-foods-shares-crash-9-despite-buyback-at-21-premium-should-shareholders-hold-or-exit-key-levels-to-watch-11797485737953.html | — | intraday 09:xx; close unknown; ONE source |
| Patanjali buyback | ₹965 cr, max ₹400, 2.41 cr shares (2.22%) | same Mint | — | ONE source |
| Patanjali 2026 move | −44% YTD; −23% 1 month | same Mint (BSE Analytics) | — | ONE source |
| Honasa record high | ₹571.50 (+8.3% intraday, BSE) | Mint https://www.livemint.com/market/stock-market-news/record-high-mamaearth-shares-117-in-1-year-ghazal-alagh-led-honasa-consumer-up-8-rs-1-636-cr-block-deal-details-11797481619040.html | — | ONE source |
| Honasa block deal | 3.19 cr shares, 9.78%, ₹512, ≈₹1,636 cr (NSE) | same Mint | — | ONE source; pre-deal reports said ~₹1,600 cr |
| Nifty IT | −2.1% intraday to 32,244.65; 6th session down | Mint crash piece | — | intraday, ONE source |
| HDFC Bank | −1.5% | Mint | — | intraday |
| Jefferies | Indian IT to Underweight from Neutral | Mint | — | ONE source |

## Policy / other
- India–EU trade deal and India–Canada trade deal (Mint); India–US deal signed, tariff structure unclear (Mint).
- Supreme Court ruling on pension revision for retired bank staff hit PSU banks (Mint).
- Pick cited: Mint crash piece https://www.livemint.com/market/stock-market-news/stock-market-crash-nifty-near-25-500-sensex-tanks-1500-points-in-two-days-why-is-market-down-today-5-reasons-11797479626537.html

## Rules check (for the planner)
- Only Yahoo and Mint/ET for now; NSE/BSE closes are needed (rule: NSE + Yahoo within 0.1 %).
- Every % on screen needs a base (vs previous close / vs open) in the final copy.
- No buy/sell calls (Patanjali "hold or exit" headline is the outlet's; not repeated).
- Closing figures to pull at ≥15:35 IST: NSE indices, BSE Sensex, India VIX, advance/decline counts, FII/DII provisional, Brent/rupee closes.
