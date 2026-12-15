# Fact table — Post-market, 15 Dec 2026 (India–US interim trade deal)

All figures are for the session of **Tuesday, 15 December 2026 only** (previous trading day = Mon 14 Dec 2026), except
dated deal terms. Prices pulled 2026-12-15 evening IST from NSE archives (`ind_close_all_15122026.csv`,
`sec_bhavdata_full_15122026.csv`), NSE provisional FII/DII feed, and Yahoo Finance (`.NS`, `^NSEI`, `^BSESN`,
`^NSEBANK`, `^INDIAVIX`, `BZ=F`, `USDINR=X`).

Tolerance rule: level agrees within 0.1 % or the row is UNVERIFIED. **UNVERIFIED rows must not appear on a slide.**

## Source URLs used as source 1 (outlets; never named on screen)

- **ET-mkt** — Mint wrap the Sensex/Nifty close: https://www.livemint.com/market/stock-market-news/sun-pharma-eicher-motors-hdfc-life-shares-top-3-stocks-to-buy-check-ratings-target-price-stop-loss-by-jay-thakkar-11797333618902.html
- **ET-auto** — ET auto-ancillary rally: https://economictimes.indiatimes.com/markets/stocks/news/india-us-interim-trade-deal-motherson-bharat-forge-other-auto-ancillary-stocks-gain-up-to-4/articleshow/136749847.cms
- **ET-fx** — ET rupee (91.99, +0.2 %, FPI flows, $500bn by 2030): https://economictimes.indiatimes.com/markets/forex/forex-news/rupee-ticks-up-as-inflows-us-trade-deal-solidify-appreciation-tilt/articleshow/136755626.cms
- **MINT-fx** — Mint rupee (rupee ~0.2 % higher at 91.99/$; previous close 92.17; intraday 91.81/91.75; FPI flow, bond yields, oil lower): https://www.livemint.com/market/rupee-vs-dollar-india-us-trade-deal-bond-yields-crude-oil-inflation-11797311600403.html
- **ET-bond** — ET 10y G-sec (7.1934 %, 3-week low, from 7.2050 % Monday, ~6 bps over three sessions, Brent -1.6 % in Asia): https://economictimes.indiatimes.com/markets/bonds/india-10-year-bond-yield-at-3-week-low-on-lower-oil-prices-steady-treasury-yields/articleshow/136759062.cms
- **MINT-deal** — Mint explainer "From 17% tariffs to $500 billion purchases, 10 key things": https://www.livemint.com/economy/indiaus-trade-deal-from-17-tariffs-to-500-billion-purchases-10-key-things-to-know-11797315562163.html
- **ET-deal** — ET "6 sectors, 50 listed companies" (17 % tariff, $500bn by 2030): https://economictimes.indiatimes.com/markets/stocks/news/india-us-trade-deal-winners-6-sectors-50-listed-companies-that-could-become-big-beneficiaries/slideshow/136749276.cms
- **MINT-rico** — Mint Rico Auto: https://www.livemint.com/market/stock-market-news/why-is-rico-auto-industries-share-price-rising-today-auto-ancillary-stock-zooms-12-check-technical-targets-outlook-11797326599937.html
- **ET-gl** — ET gainers/losers (breadth 1,736 adv / 1,883 dec / 113 unchanged; "VIX climbed 4.87 % to 14.23"): https://economictimes.indiatimes.com/markets/stocks/news/sbi-life-sun-pharma-power-grid-infosys-top-gainers-and-losers-on-nifty-and-sensex-on-tuesday/articleshow/136757011.cms
- **ET-oil** — ET oil price today, 15 Dec (Brent $84.85, +10 cents, intraday): https://economictimes.indiatimes.com/markets/commodities/news/oil-price-today-december-15-brent-crude-rises-above-85-as-fresh-strikes-production-cuts-fuel-gains-where-are-prices-headed/articleshow/136744488.cms

## Fact table

| key | figure (15 Dec 2026) | source 1 | source 2 | status |
|---|---|---|---|---|
| sensex_close | 84,459.91 | MINT-close (same url as ET-mkt): "Sensex fell 142.64 points to 84,459.91" | Yahoo ^BSESN 84,489.31 (0.035 % apart — within 0.1 %) | verified (level) |
| sensex_chg | −142.64 pts, −0.17 % | MINT-close | Yahoo ^BSESN: prev close 84,602.55 identical, but 15 Dec close 84,489.31 → −113.24 pts, −0.13 % | **UNVERIFIED** (sources disagree on the change; level only may be used) |
| nifty_close | 25,900.60 | MINT-close | NSE ind_close_all 25,900.60; Yahoo ^NSEI 25,900.60 | verified |
| nifty_chg | −30.90 pts, −0.12 % | MINT-close | NSE −30.9, −0.12 %; Yahoo prev 25,931.50 → −0.119 % | verified |
| banknifty_close | 64,081.75 | NSE ind_close_all | Yahoo ^NSEBANK 64,081.75 (0.00 %) | verified |
| banknifty_chg | −309.90 pts, −0.48 % | NSE ind_close_all (prev 64,391.65) | Yahoo ^NSEBANK prev 64,391.65 → −0.481 % | verified |
| indiavix_close | 14.25 | NSE ind_close_all | Yahoo ^INDIAVIX 14.245 (0.03 %) | verified |
| indiavix_chg | −0.72 pts, −4.83 % (India VIX **fell**) | NSE ind_close_all (prev 14.97) | Yahoo ^INDIAVIX prev 14.97 → −4.84 % | verified. NOTE: ET-gl says VIX "climbed 4.87 % to 14.23" — direction and level wrong vs NSE + Yahoo; do not use the ET line |
| breadth | counts unresolved (direction: more declines than advances) | ET-gl: 1,736 advances / 1,883 declines / 113 unchanged | NSE bhavcopy all-series (computed, prev vs close): 1,600 adv / 1,891 dec / 87 unch (EQ series only: 1,285 / 1,470 / 48) | **UNVERIFIED** (exact counts differ, different universes; both agree declines > advances) |
| motherson_close | ₹169.00, +0.75 % | ET-auto says "rose 4.31 % to ₹174.98" (that is the intraday high, not the close) | NSE bhavdata: prev 167.75, high 174.98, close 169.00; Yahoo MOTHERSON.NS close 169.00 | verified for the close (+0.75 %) and for the high (+4.31 %, ₹174.98). Use close if a move is claimed, or say "hit +4.31 % intraday" |
| bharatforge_close | ₹1,975.00, +3.14 % | ET-auto: "rose nearly 3 % to ₹1,962" | NSE bhavdata: prev 1,914.90, high 1,984.70, close 1,975.00; Yahoo BHARATFORG.NS close 1,975.00 | verified (close +3.14 %) |
| sonablw_close | ₹999.00, +1.94 % | ET-auto: "gained 3.37 % to ₹1,013" (intraday high) | NSE bhavdata: prev 980.00, high 1,013.40, close 999.00; Yahoo SONACOMS.NS | verified (close +1.94 %; high ₹1,013.40 = +3.41 %) |
| sansera_close | ₹5,413.10, +1.52 % | ET-auto: "added 3.15 % to ₹5,500" (intraday high) | NSE bhavdata: prev 5,332.20, high 5,500.00, close 5,413.10; Yahoo SANSERA.NS | verified (close +1.52 %; high ₹5,500 = +3.15 %) |
| balkrishna_close | ₹2,402.30, +0.39 % | ET-auto: "rose 2.42 % to ₹2,451" (intraday high) | NSE bhavdata: prev 2,393.00, high 2,451.00, close 2,402.30; Yahoo BALKRISIND.NS close 2,402.30 | verified (close +0.39 %; high ₹2,451 = +2.42 %) |
| rico_close | ₹98.56, +11.99 % | MINT-rico: "zooms nearly 12 %" | NSE bhavdata: prev 88.01, high 100.99, close 98.56 | verified (+11.99 % matches "nearly 12 %") |
| rupee_close | ₹91.99/$, rupee up ~0.2 % | ET-fx (91.99, 0.2 %); MINT-fx (91.99, prev close 92.17) | Yahoo USDINR=X close 91.98 (0.011 % vs 91.99) | verified for the level and for "up ~0.2 %" (92.17 → 91.99 = +0.196 %). CAVEAT: Yahoo's 14 Dec bar shows 92.381 vs the 92.17 both outlets print, so Yahoo alone would imply −0.43 %; use the level and the outlets' 0.2 % |
| gsec10y | 7.1934 % (3-week low; Monday 7.2050 %; ~6 bps over three sessions, −1.2 bps on the day) | ET-bond | — no second source found (RBI/CCIL public yield files not retrievable this session) | **UNVERIFIED** |
| brent | contested: Yahoo BZ=F close $82.41 (−2.80 % vs 84.78) | ET-bond says Brent slipped 1.6 % in Asian hours; ET-oil says Brent $84.85 (intraday, +10 cents), WTI $78 | Yahoo BZ=F 82.41 close | **UNVERIFIED** (outlets and Yahoo differ by ~2.9 %; direction only: crude eased on surplus/supply-deal hopes. Do not print a Brent price) |
| fii_net | +₹1,068.20 cr (buy 16,772.64 / sell 15,704.44) | NSE provisional FII/DII feed, 15-Dec-2026 | — no second source (no ET/Mint provisional numbers found) | **UNVERIFIED** |
| dii_net | −₹2,475.95 cr (buy 11,557.60 / sell 14,033.55) | NSE provisional FII/DII feed, 15-Dec-2026 | — no second source | **UNVERIFIED** (direction only: FIIs bought, DIIs sold; ET-fx confirms "foreign investors bought equities" qualitatively) |
| deal_tariff | 17 % US tariff on Indian goods under the interim agreement | MINT-deal | ET-deal ("Indian goods will face a 17 % tariff in the US market") | verified |
| deal_target | $500 billion bilateral trade by 2030 | MINT-deal | ET-deal + ET-fx ("$500 billion by 2030") | verified |
| deal_quota | preferential tariff-rate quotas: auto components (subject to US national-security requirements), plus aircraft/aircraft parts; pharma and certain categories to move to zero tariff in later phases | MINT-deal (item 5) | ET-deal (sector list: textiles, auto parts, gems & jewellery, shrimp, pharma, electronics) | verified (terms as described; WTI note: quota sizes not published, so state the term, not a number) |
| deal_signed | signed in the presence of PM Modi and US President Trump; first phase of the agreement, concluded early Tuesday 15 Dec | MINT-deal | ET-deal (announced early Tuesday 15 Dec) | verified |

## Notes / open items for the planner

- **Contested numbers found in the reporting, do not use**: Sensex point change/percentage, India VIX direction (ET said
  up, NSE says down 4.83 % at 14.25), exact advance/decline counts, Brent price level (two ET pieces disagree, $84.85 vs
  lower), FII/DII net figures (NSE feed only), 10y yield (ET only).
- **Auto-ancillary trap**: the outlet copy quotes intraday highs as "rose X % to ₹Y". Closes are much smaller:
  Motherson +0.75 % (not +4.31 %), Bharat Forge +3.14 % (not "nearly 3 % to ₹1,962"), Sona BLW +1.94 % (not +3.37 %),
  Sansera +1.52 % (not +3.15 %), Balkrishna +0.39 % (not +2.42 %). Rico Auto +11.99 % holds at the close.
- 4 of 5 auto names' verified close moves are under 2 % — the "up to 4 %" headline is an intraday-high story, so the
  script should frame it as "spiked intraday, gave most of it back by the close" if it makes a claim.
- 3 of the requested items could not be double-sourced inside the time budget: **10y yield, Brent level, FII/DII nets**;
  breadth exact counts also fail. India-US deal terms, rupee (level and 0.2 %), VIX, Bank Nifty, Nifty, Sensex level and
  all six stock closes are verified.
- No slide may name the news source.
