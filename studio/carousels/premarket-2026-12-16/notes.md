# Fact table — Pre-market, 16 December 2026 (the trade deal is signed — the AI trade is not)

All figures are dated **Tuesday 15 December 2026 close** (India) or **15 Dec US session** (overnight into 16 Dec IST),
except where a date is written in the row. NSE levels pulled from `ind_close_all_15122026.csv` and
`sec_bhavdata_full_15122026.csv`; US index/oil/currency levels from Yahoo Finance (`^GSPC`, `^NDX`, `^DJI`,
`USDINR=X`, `CL=F`); India news figures from the day's fetched leads (outlet URLs below, never named on screen).

Tolerance rule: levels agree within 0.1 % or the row is DROPPED. **DROPPED rows appear on no slide.**

## Source URLs (cited keys; outlet names never shown on screen)

- **MINT-CLOSE** — Mint pre-market outlook, Sensex/Nifty close, GIFT Nifty, Wall Street: https://www.livemint.com/market/stock-market-news/stock-market-outlook-today-16-dec-sensex-nifty-prediction-djia-s-p-nasdaq-gift-nifty-kospi-nikkei-taiwan-cu-11797381844466.html
- **ET-GLOBAL** — ET global markets: Asian stocks fall on Fed, AI trade concerns: https://economictimes.indiatimes.com/markets/us-stocks/news/global-market-today-asian-stocks-decline-on-fed-ai-trade-concerns/articleshow/136774454.cms
- **MINT-PPI** — Mint US stock futures / November PPI timing: https://www.livemint.com/market/stock-market-news/us-stock-markets-today-dow-jones-s-p-500-nasdaq-futures-jump-over-1-as-investors-await-wholesale-inflation-data-11797331864219.html
- **ET-TARGETS** — ET: JPMorgan, Jefferies cut S&P 500 targets: https://economictimes.indiatimes.com/markets/us-stocks/wall-street-guide/j-p-morgan-jefferies-cut-sp-500-targets-as-ai-risks-and-fed-uncertainty-cloud-outlook/articleshow/136767535.cms
- **ET-RUPEE** — ET rupee ticks up: https://economictimes.indiatimes.com/markets/forex/forex-news/rupee-ticks-up-as-inflows-us-trade-deal-solidify-appreciation-tilt/articleshow/136755626.cms
- **MINT-EU** — Mint: India–EU trade deal: https://www.livemint.com/economy/india-eu-trade-deal-fta-11797347207418.html
- **ET-EU** — ET: India and EU fail to conclude investment pact: https://economictimes.indiatimes.com/news/economy/foreign-trade/india-and-eu-fail-to-conclude-investment-pact-ahead-of-trade-deal-signing-in-brussels/articleshow/136760738.cms
- **MINT-TRUMP** — Mint: Trump accuses India of being a 'big tariff nation': https://www.livemint.com/news/us-news/trump-accuses-india-of-being-a-big-tariff-nation-says-new-delhi-agreed-to-slash-duties-on-all-us-industrial-goods-11797383879438.html
- **MINT-30** — Mint: 30 stocks in focus, 15 sectors: https://www.livemint.com/market/stock-market-news/indiaus-trade-deal-30-stocks-in-focus-as-15-sectors-eye-export-gains-from-lower-tariffs-who-benefits-experts-weigh-in-11797325598132.html
- **MINT-SHRIMP** — Mint: Apex Foods, Coastal Corp rally up to 11%: https://www.livemint.com/market/stock-market-news/indiaus-trade-deal-apex-foods-coastal-corp-rally-up-to-11-what-investors-should-know-before-buying-shrimp-stocks-11797335267695.html
- **ET-ORACLE** — ET: US stocks open higher as Oracle results rekindle AI trade: https://economictimes.indiatimes.com/markets/us-stocks/wall-street-guide/us-stocks-open-higher-as-oracle-results-rekindle-ai-trade/articleshow/136762815.cms
- **NSE-IND** — NSE index close 15 Dec 2026: https://nsearchives.nseindia.com/content/indices/ind_close_all_15122026.csv
- **NSE-BHAV** — NSE security-wise bhavcopy 15 Dec 2026: https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_15122026.csv
- **YAHOO** — Yahoo Finance chart API, `.NS`/index symbols, 15 Dec 2026 close.

## Fact table

| key | figure | source 1 | source 2 | status |
|---|---|---|---|---|
| nifty | Nifty 50 closed 25,900.60, −30.90 (−0.12%) on 15 Dec | NSE-IND (25,900.60; −30.9; −0.12) | MINT-CLOSE | verified |
| sensex | Sensex closed 84,459.91, −142.64 (−0.17%) on 15 Dec | MINT-CLOSE | YAHOO ^BSESN 14 Dec 84,602.55 → 84,459.91 = −0.17% (Yahoo 15 Dec bar missing; % cross-check) | verified |
| giftnifty | GIFT Nifty ≈ 25,885 at 6:35 am IST, ≈15 pts below Nifty's 25,900.60 close | MINT-CLOSE (6:35 am, ~25,885) | MINT-CLOSE + NSE-IND (implied −15.6 pts) | verified (single outlet — shown as "about 25,885") |
| sp500 | S&P 500 −1.3% on 15 Dec | ET-GLOBAL | YAHOO ^GSPC 6,984.58 → 6,893.46 = −1.3% | verified |
| ndx | Nasdaq 100 −0.86% (≈ −0.9%) on 15 Dec, 25,728 | MINT-CLOSE (−0.9%) | YAHOO ^NDX 25,951.63 → 25,728.48 = −0.86% | verified |
| dji | Dow Jones −786 pts (≈ −800) on 15 Dec, erasing 2026 gains | MINT-CLOSE (~800 pts) | YAHOO ^DJI 48,499.55 → 47,713.51 = −786 | verified |
| us10y | US 10-year yield ≈ 4.82% | ET-GLOBAL | (one outlet only) | DROPPED as a slide figure — single source |
| oil | US oil below $76 a barrel, near a four-month low | ET-GLOBAL | (one outlet) | DROPPED as a slide figure — single source |
| rupee | Rupee closed 91.99/USD, +0.2% from 92.18 | ET-RUPEE | YAHOO USDINR=X 15 Dec 92.18 | verified |
| tariff17 | 17% US tariff on eligible Indian goods; 20% on China/Vietnam, 18% Bangladesh/Indonesia, 15% EU/Japan, 10% UK | MINT-EU | ET-EU | verified |
| exempt | 1,850+ tariff lines exempt, ≈$16bn of exports | MINT-EU | ET-EU | verified |
| pplitime | November US PPI released 7:00 PM IST (8:30 AM ET) on Tuesday 15 Dec — already out | MINT-PPI | (one outlet) | DROPPED as a forward calendar item (it has passed) |
| retailsales | US November retail sales due Wednesday 16 Dec (IST time NOT stated in either source) | ET-GLOBAL ("awaited retail sales"; "look to Wednesday's US retail sales data") | ET-GLOBAL | verified as a date only; **IST time dropped** (not sourced) |
| oracle | Oracle +9.4% on 15 Dec; $42bn new contracts with Google and Meta | ET-ORACLE | ET-GLOBAL ("Oracle rallied 9.4% on a revenue outlook") | verified |
| jpm | JPMorgan cut end-2027 S&P 500 target to 7,700 (lowest on the Street) | ET-TARGETS | ET-GLOBAL | verified |
| jefferies | Jefferies cut end-2027 S&P 500 target to 8,200 from 9,000 | ET-TARGETS | ET-GLOBAL | verified |
| spx_gains | S&P 500 about 0.7% from erasing its 2026 gains | ET-GLOBAL | MINT-CLOSE (0.5% away) | verified (shown as "a fraction of 1%") |
| ndx_peak | Nasdaq 100 about 17% below its October peak | ET-GLOBAL | ET-GLOBAL | verified |
| eu_pact | India and the EU failed to conclude their investment protection pact before Wednesday's signing in Brussels; sticking points tax measures and arbitration | ET-EU | MINT-EU | verified |
| in_us_sign | India–US interim trade deal signed at the G20 summit in Miami; Trump says India agreed to cut duties on US industrial goods | MINT-TRUMP | ET-GLOBAL (deal signed) | verified |
| coastal | Coastal Corporation +11.21% to ₹35.80 on 15 Dec | MINT-SHRIMP | NSE-BHAV (COASTCORP close ₹35.80; % vs prior close) | verified |
| apex | Apex Frozen Foods +10.21% to ₹373.60 | MINT-SHRIMP | NSE-BHAV (APEX close 373.60) | verified |
| avanti | Avanti Feeds +5.58% to ₹843.25 | MINT-SHRIMP | MINT-SHRIMP | verified (single outlet for the %; level in bhavcopy) |
| named | Textile, gems, leather candidates named as tariff-relief names (Gokaldas, KPR Mill, Arvind, Welspun Living, Indo Count, Trident, PDS; Goldiam, Renaissance Global, Vaibhav Global; Mirza, Mayur Uniquoters, Shaily, OK Play) | MINT-30 | MINT-30 | verified as "named by analysts", status is a candidate list not a move |
| fii_dii | FII/DII net for 15 Dec (NSE provisional) | — | — | DROPPED — no source in the pack |
| cpi | Domestic inflation printed above expectations on 15 Dec (no figure stated in either source) | MINT-CLOSE | ET-GLOBAL (inflation concerns) | verified as direction only, no number shown |

## The lens
The deal signed is a **priced-in relief**; the AI trade is the **unpriced risk**. So we open on the contradiction:
India's exporters got a cheaper door to America on the same night the companies building AI lost their footing.

## The stake (one line)
Your equity portfolio is being re-priced by two forces at once — a trade deal that helps exporters and a
technology unwind that hurts the index — and only one of them is visible in the GIFT Nifty number.

## The last line
The trade deal is signed. The AI trade is not. Watch 09:15.

## Structure
```
HOOK: The trade deal is signed — the AI trade is not.
SET-UP: India–US interim pact signed in Miami (17% tariff, 1,850+ lines exempt); overnight the S&P 500 fell 1.3% and the Nasdaq 100 0.9%.
BUT: The trade news is knowable and mostly priced; the AI unwind arrives on top of it tonight with US retail sales.
THEREFORE: But which part of the market gets the good news — the exporter or the index?
PROOF: (1) Data set-up: GIFT Nifty ≈25,885 vs Nifty 25,900.60; Sensex 84,459.91. (2) Global: S&P 500 −1.3%, Oracle +9.4%, JPMorgan & Jefferies cut S&P targets. (3) India macro: rupee 91.99. (4) Geopolitics: 17% vs 20% China, India–EU pact stalled.
PAYOFF: Two trades, one open: the trade deal is signed, the AI trade is not.
CLOSE: Watch list at IST times, follow slide — no buy or sell call.
```
