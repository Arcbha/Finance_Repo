# Fact table — Post-market, 16 December 2026 (picks stage)

Session: **Wednesday 16 December 2026 only** (previous close 15 Dec 2026). Every figure on screen must
have two sources below. No buy/sell calls. No source is named in on-screen copy.

Sources used (short forms)
- **WRAP** (close + intraday levels): https://www.livemint.com/market/stock-market-news/stock-market-crash-nifty-50-dips-125-points-sensex-below-84-000-ril-hcl-tech-infosys-canara-bank-among-major-drags-11797396804840.html
- **DRV** (drivers, breadth, sector splits, Asia, US yields): https://economictimes.indiatimes.com/markets/stocks/news/why-is-market-falling-today-sensex-tumbles-over-900-points-nifty-below-25700-4-key-factors-behind-nearly-4/articleshow/136777449.cms
- **FEED** (market-data feed, `query1.finance.yahoo.com/v8/finance/chart/<sym>?interval=1d&range=1d`; one exact URL per row)
- **BOM** (Bank of Maharashtra): https://economictimes.indiatimes.com/markets/stocks/news/bank-of-maharashtra-shares-tumble-12-after-cm-fadnavis-drought-relief-package-whats-the-concern/articleshow/136778859.cms
- **HM** (Happiest Minds / ITC Infotech): https://www.livemint.com/market/stock-market-news/merger-news-itc-infotech-acquires-1-67-cr-shares-of-happiest-minds-separate-listing-planned-know-ratio-stock-impact-11797396700271.html
- **GAIL**: https://www.livemint.com/market/stock-market-news/gail-dividend-2026-maharatna-psu-stock-declares-interim-dividend-for-fy27-check-amount-record-date-11797412781429.html
- **STEEL**: https://www.livemint.com/market/stock-market-news/why-are-steel-stocks-gaining-in-a-weak-market-jindal-steel-jsw-steel-tata-steel-rise-up-to-2-should-you-buy-11797401270985.html

## Figures

| key | figure | source1 | source2 |
|---|---|---|---|
| sensex_close | 83,598; -861 pts; -1.02% | WRAP (Sensex slipped below 84,000 to 83,600) | FEED `%5EBSESN` (83,597.72 vs prev 84,459.91) |
| nifty_close | 25,647; -250 pts; -0.96% | WRAP (Nifty 50 down ~200 pts around 25,700) | FEED `%5ENSEI` (25,647.2 vs 25,900.6) |
| banknifty_close | 63,247; -835 pts; -1.30% | WRAP (Bank Nifty down ~925 pts around 63,150 intraday) | FEED `%5ENSEBANK` (63,247.2 vs 64,082.1) |
| vix_close | India VIX 14.57; +0.32; +2.25% | DRV | FEED `%5EINDIAVIX` (14.57 vs 14.25) |
| breadth | 1,935 declines / 1,149 advances / 101 unchanged (NSE) | DRV | WRAP (negative breadth, flat Asia) |
| mktcap | BSE market cap ₹514 lakh crore, down ~₹4 lakh crore | DRV | **MISSING — single source; verify before use** |
| eu_pact | India–EU investment protection pact not concluded: no ISDS, tax-measure challenge carve-out | DRV | WRAP (trade-pact backdrop) |
| us_yield | US 10-yr >4.85%; 30-yr >5.25%; 2-yr ~4.7% | DRV | WRAP (Nasdaq -1% overnight) |
| nasdaq | Nasdaq -1% overnight | DRV | WRAP |
| psu_bank | Nifty PSU Bank -3.6% (9,244.65 from 9,591.45) | DRV ("nearly 3%") | FEED `%5ECNXPSUBANK` |
| it | Nifty IT -2.8% (32,926.75 from 33,867.05) | DRV ("more than 2%") | FEED `%5ECNXIT` |
| metal | Nifty Metal +0.75% | DRV | FEED `%5ECNXMETAL` — **DISAGREES (-0.1%); use DRV figure only and label it** |
| fmcg | Nifty FMCG +0.12% (48,635.65 from 48,576.30) | FEED `%5ECNXFMCG` | **MISSING — single source** |
| bom_move | Bank of Maharashtra -12% to ₹92.30 intraday, biggest fall since June 2024; closes 94.85 (-9.0% off 104.26) | BOM | FEED `MAHABANK.NS` |
| drought_pkg | ₹57,557 crore drought package; ₹69,450 crore power-bill waiver; 316 of 358 talukas; ₹2,000/month for 5 months from Jan to May 2027 | BOM | WRAP (Maharashtra relief backdrop) — **the relief figures are single-source; verify** |
| hm_deal | ITC Infotech buys 22.106% (1.67 cr shares); 25 ITC Infotech shares per 81 Happiest Minds; ITC 73.4% post-merger; CCI cleared; completion Sep–Oct 2027 | HM | FEED `HAPPSTMNDS.NS` (294.75, -0.35%) |
| gail_div | GAIL FY27 interim dividend declared | GAIL | FEED `GAIL.NS` (187.20, +0.29%) |
| steel_lead | Jindal Steel +1.3% (1,104.30), Tata Steel +1.2% (161.88), JSW Steel +0.4% (1,307.00) | STEEL (rose up to 2% intraday) | FEED `JINDALSTEL.NS` / `TATASTEEL.NS` / `JSWSTEEL.NS` |
| drags | Reliance -2.5%, TCS -2.4%, Wipro -2.9%, Canara Bank -2.7%, Union Bank -4.6% | WRAP (names the drags) | FEED `RELIANCE.NS` / `TCS.NS` / `WIPRO.NS` / `CANBK.NS` / `UNIONBANK.NS` |
| asia | Nikkei 225 and Shanghai flat; Hang Seng -0.75% | DRV | WRAP (Asian markets para) — **Hang Seng -0.75% is intraday, one source only** |
| rupee | USD/INR 92.08 vs 91.98 | FEED `INR%3DX` | **MISSING — single source, do not put on screen** |
| brent | Brent $82.20 vs $81.78 | FEED `BZ%3DF` | **MISSING — single source, do not put on screen** |
| fii_dii | 15 Dec FII cash +₹1,068 cr; DII -₹2,476 cr | https://www.niftytrader.in/fii-dii-data | https://www.wrightresearch.in/stocks/fii-dii-activity/?month=2026-12 |
| fii_dii_16dec | **NOT FOUND** — no provisional figure for 16 Dec at the close | — | — |
| calendar_17dec | **NOT FOUND** in the pack — no calendar item to cite | — | — |

## Held back from slide copy (do not guess, do not round into shape)
1. **NSE closing-file confirmation.** `ind_close_all_16122026.csv` and `sec_bhavdata_full_16122026.csv` were still 404 at 15:35 IST, so the exchange closing file for 16 Dec did not exist when this was written. The closes above come from the feed's last quote before the 15:30 bell plus the wrap reports. **The prices stage must re-pin them to the NSE file before publishing.**
2. **FII/DII for 16 Dec** — no source; only the 15 Dec print is confirmed.
3. **Rupee 92.08 and Brent $82.20** — one source each; leave out or find a second.
4. **Nifty Metal direction** — the report says +0.75%, the feed says -0.1%. Do not put "+0.75%" on screen unless a second source agrees; the sector-leaders slide can instead lean on the steel-stock gains, which are two-sourced.
5. **BSE market cap ₹514 lakh crore / ₹4 lakh crore lost** — one source only.
6. **Tomorrow's calendar (17 Dec)** — nothing in the pack. The slot-7 "set-up for tomorrow" line is written from the two verifiable triggers (EU investment pact, US 10-year yield), not from a calendar event.
7. **No source is named or shown on screen** anywhere in this shortlist or the copy plan.

## Structure
```
HOOK: The EU pact ghosted India. The Sensex fell 861.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (contrast): Every index closed against investors, while steel stocks still rose.
BODY 1 — insight: A week of EU investment-pact talks ended without a deal, and US 10-year yields back above 4.85% added pressure.
REHOOK 1: Four reasons, one of them new.
BODY 2 — insight: PSU banks slid 3.6% and IT 2.8% as state lenders and the drags from US rates fell; steel held.
REHOOK 2: One lender can fall more than 12% before lunch.
BODY 3 — insight: Bank of Maharashtra shareholders saw a 12% intraday slide on the drought package, then a close 9.0% lower.
REHOOK 3: Five moves worth reading on a red day.
CLOSING: What has to change on Thursday.
CTA: Follow The Rupee Magazine to see what the Sensex does the morning after the EU pact is signed.
```
slides: HOOK 1 · LOCK-IN 2 · BODY 1 3 · BODY 2 4 · BODY 3 5 · REHOOK 3 6 · CLOSING 7 · CTA 8
