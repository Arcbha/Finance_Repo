# Notes · post-market 2026-12-18 (Fri session)

Two sources per figure unless marked SINGLE. Keys in `[…]` are the notes key used on slides.

## Market closes (NSE ind_close_all_18122026.csv vs Yahoo ^NSEI / ^NSEBANK / Mint wrap)
| figure | NSE | Yahoo | Mint | key |
|---|---|---|---|---|
| Nifty 50 close | 25,728.55, +0.27% | 25,728.55, prev 25,666.70 | "25,728" (weekly −0.75%) | `n50cl` |
| Nifty Bank | 63,909.60, +0.52% | 63,909.60, prev 63,250.90 | — | `nbnk` |
| India VIX | 13.39, −5.44% | — (HDFC Sky 13.42 −5.65%) | — | `vix` |
| Nifty weekly | −0.75% | — | "Nifty fell 0.75% to 25,728" | `n50wk` |
| Sensex weekly | — | — | −1.12%, "83,654" | `bsnwk` |
| Sensex 18 Dec close | BSE 83,912.12 (Mint wrap via PTI: 83,912.12) | — | 83,912.12 | `bsncl` (SINGLE outlet, BSE data) |

Sources: https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv · https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI · https://www.livemint.com/market/stock-market-news/indian-stock-market-sensex-nifty-snap-2-week-winning-streak-as-crude-prices-rise-can-2026-returns-turn-positive-11797601340414.html · https://news.google.com/rss/search (HDFC Sky VIX).

## Breadth / sector moves (NSE ind_close_all)
| index | move | key |
|---|---|---|
| Nifty PSU Bank | +3.13% (9,575.10) | `psubk` |
| Nifty Pharma | +1.48% (31,693.90) | `pharma` |
| Nifty IT | +1.35% (32,692.70) | `nit` |
| Nifty Realty | −1.83% (929.70) | `realty` |
| Nifty Private Bank | −0.46% (31,602.50) | `pvtbk` |
| Nifty Midcap 150 | +0.60% | `mid150` |
| Nifty Smallcap 250 | +0.66% | `small250` |
Second source: CNBC-TV18 (18 Dec) "Sensex, Nifty end higher as PSU banks rally; IT stocks snap six-day losing streak"; Mint wrap.

## Stock moves (NSE sec_bhavdata_full_18122026.csv; second outlet)
| stock | close | move | key | second |
|---|---|---|---|---|
| Atomberg Technologies | 178.07 (vs IPO band ₹127) | +40.21% | `atom` | Business Standard "debut at 31% premium"; Kotak Neo |
| IndusInd Bank | 1,015.45 | +3.02% | `indbk` | Mint Kotak–IndusInd piece |
| Kotak Mahindra Bank | 520.85 | +0.38% | `kotak` | Mint |
| Urban Company | 206.25 | +7.79% | `urban` | Mint "record high of ₹206.25", volume 31.2 mn = 4.52× weekly avg, YTD +54% |
| Krsnaa Diagnostics | 584.85 | +15.39% | `krsnaa` | Moneycontrol "rise up to 16%" |
| Waaree Energies | 2,119.00 | −8.28% | `waaree` | Mint "crashes 8.36%, 52-week low after PM Surya Ghar update" |
| Shriram Finance | 889.00 | +2.00% | `shriram` | Mint Sensex rejig |
| Trent | 3,195.90 | −0.78% | `trent` | Mint Sensex rejig |

## Corporate / regulatory
- **Kotak–IndusInd RBI approval** `rbikotak`: RBI letter dated 18 Dec 2026 gives Kotak Mahindra Bank nod to buy up to 9.99% of IndusInd Bank; major shareholding within 1 year; approval cancelled if not; prior RBI nod to go from below 5% to 5%+. Sources: Mint https://www.livemint.com/market/stock-market-news/kotak-mahindra-bank-gets-rbi-nod-to-acquire-up-to-9-99-stake-in-indusind-bank-11797615635298.html · ET (post-candidates #9).
- **Urban Company** `urban2`: no trigger; 31.2 m shares = 4.52× weekly avg; 2026 gain 54%; ₹2,500 cr QIP on 19 Nov 2026. Mint only.
- **Atomberg listing** `atom2`: listed at 31% over IPO price; closed +40%. Sources: Business Standard, YourStory "close 40% higher".
- **Shriram Finance replaces Trent in Sensex from 21 Dec** `rejig`: Mint, NSE indices.
- **Vedanta Aluminium buyback board meeting 22 Dec** `vedl`: post-candidates / Mint calendar.
- **Malhotra RBI minutes** `rbi`: Mint/ET (policy minutes released 18 Dec).

## Flows, fx, oil
- **FII/DII provisional 18 Dec** `fii`: FII net buy ₹4,126 cr, DII net sell ₹151 cr. Sources: Financial Express "FIIs buy Rs 4,126 crore in biggest inflow since December 10, DIIs offload Rs 151 crore" (18 Dec 15:38 GMT) · CNBC-TV18 "Five straight sessions of FII buying… ₹4,126 crore on Friday" (18 Dec 14:51 GMT). NSE API unreachable (301).
- **Rupee** `inr`: closed 92.3050, flashed 92.4875 low; ET. Yahoo USDINR=X 92.295 (within 0.01%).
- **Brent** `brent`: $88.19, +? vs 17 Dec 89.66 (−1.64%). Yahoo BZ=F only (SINGLE machine source).
- **US/Asia**: Wall Street edged higher after rally; Micron −11% on outlook dragged AI names; Asia mixed. ET Dow live, Mint Micron.

## Week ahead (Saturday 19 Dec weekend → Monday 21 Dec)
- Sensex rejig effective 21 Dec (Shriram Finance in, Trent out).
- IPOs: Sagar Defence, Krishna Buildspace, Supreet Chemicals; APPL Containers Day 2 subscription 3.73×.
- Vedanta Aluminium buyback board meeting 22 Dec.

## Dropped
- **Choice International** −49.47% (390.75) — 1:1 bonus issue record date 18 Dec (scanx/NDTV), a mechanical repricing, not a market move. Dropped from ranked moves.
- **FII via NSE API** — 301.
- **Yahoo individual-stock closes** — rate-limited (Too Many Requests); NSE bhavdata + Mint used instead.
- **$ level of Sensex 18 Dec** — single outlet (PTI/BSE via Mint); flagged SINGLE.

## Previous closes (NSE ind_close_all_18122026.csv, Points Change column; key `prevcl`)
Nifty 50 25,660.25 (25,728.55 − 68.30) · Nifty Bank 63,579.75 (63,909.60 − 329.85) · India VIX 14.16 (13.39 + 0.77). Sensex previous close not sourced: no % printed for Sensex. Sensex weekly −1.12% dropped (single outlet).
