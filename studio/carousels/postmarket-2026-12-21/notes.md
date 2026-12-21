# Notes · post-market 2026-12-21 (Mon session) · STATUS: DRAFT, closes await a second source

Gathered 15:27–15:50 IST. NSE `ind_close_all_21122026.csv` returned 404 at 15:34 IST (published later in the evening); no Mint/ET closing wrap was in the feeds by 15:44 IST. Rule: a figure with one source does not ship. Rows marked SINGLE need the NSE csv or a closing wrap before the slide is built.

## Market closes (Yahoo v8 chart, last print after 15:30 IST)
| figure | Yahoo close | previous close | change | second source | key |
|---|---|---|---|---|---|
| Nifty 50 | 25,553.70 | 25,728.55 | −174.85 = −0.68% vs previous close; open 25,730.15 → −0.68% vs open | NSE csv PENDING (SINGLE) | `n50cl` |
| Nifty Bank | 62,923.50 | 63,909.60 | −1.54% vs previous close; open 63,796.15 → −1.37% vs open | PENDING (SINGLE) | `nbnk` |
| India VIX | 13.5975 (≈13.60) | 13.39 | +1.55% | PENDING (SINGLE) | `vix` |
| Sensex | NOT FINAL: Yahoo ^BSESN still showed Friday's 83,654.40 (print 15:20 IST) | 83,654.40 | — | BSE / wrap PENDING | `bsncl` |

Previous closes (18 Dec) are in postmarket-2026-12-18 notes: NSE csv Nifty 25,728.55, Bank 63,909.60, VIX 13.39; Sensex 83,654.40 (Mint). Yahoo's `chartPreviousClose` 25,900.60 for the Nifty is stale (it is the 15 Dec close); the correct base is 25,728.55.

## Sector indices (Yahoo, close vs previous close; NSE csv PENDING for every row, SINGLE)
| index | close | prev | move | key |
|---|---|---|---|---|
| Nifty PSU Bank | 9,154.55 | 9,575.10 | −4.39% | `psubk` |
| Nifty Metal | 11,446.85 | 11,638.20 | −1.64% | `metal` |
| Nifty Pharma | 31,194.65 | 31,693.90 | −1.58% | `pharma` |
| Nifty FMCG | 48,569.65 | 49,103.90 | −1.09% | `fmcg` |
| Nifty Energy | 36,288.05 | 36,566.40 | −0.76% | `energy` |
| Nifty Auto | 28,195.95 | 28,396.55 | −0.71% | `auto` |
| Nifty Realty | 928.50 | 929.70 | −0.13% | `realty` |
| Nifty IT | 32,668.15 | 32,692.70 | −0.07% | `nit` |
Nifty Financial Services and Smallcap: Yahoo returned no previous close; not used. All eight fell, so the post says "every index fell" and names who held best.

## Why: bank cash squeeze (two outlets, but they report talks, not the day's fall)
- **RBI–lenders talks** `rbiliq`: three treasury officials told Reuters on Monday the RBI held one-on-one talks with mostly state-run banks on rolling over certificates of deposit; CDs worth ₹6.7 trillion ($72.6 billion) fall due between 21 Dec and 31 Mar; system cash deficit widened above ₹3 trillion last week, the highest in almost three years; the RBI put in nearly ₹5 trillion via 14-day and 28-day variable-rate repo auctions over two weeks; open market bond purchases not being considered. RBI did not comment. Source: Mint (Reuters) https://www.livemint.com/news/rbi-discusses-liquidity-strain-ahead-of-heavy-bulk-deposit-maturities-bankers-say-11797843991032.html · second: ET (Reuters) bond story below, deficit "3.04 trillion rupees as of Friday".
- **Bonds** `bond`: 10-year benchmark (6.94% 2036) yield 7.2093% at 11:15 IST, little changed; liquidity deficit ₹3.04 trillion as of Friday; November retail inflation 6.17%, above the RBI's 2–6% band for a second straight month; RBI minutes (Friday) show most members backed December's rate hike, taking the repo rate to 6%. Source: ET https://economictimes.indiatimes.com/markets/bonds/india-bonds-tread-water-oil-rally-keeps-traders-wary/articleshow/136913797.cms · second source for inflation and the hike: Mint RBI minutes story (18 Dec notes) PENDING re-check.
- Causal link between the cash squeeze and the PSU bank fall is NOT established by either source: copy says "while", never "because".

## Stock story: Patanjali Foods `pat`
- Mint (11:36 IST): fell as much as 5.34% to ₹294.60 on BSE, a fresh 52-week low for a second session; ₹965 crore buyback put on hold on 18 Dec, two days after board approval; buyback committee cited "sudden volatility and decline in the market price" and the minimum-use rule (Regulation 15 of the buyback rules); board meets 4 January 2027 on revised terms (exchange filing of Sunday 20 Dec). Source: https://www.livemint.com/market/stock-market-news/patanjali-foods-shares-hit-fresh-52-week-low-as-rs-965-crore-buyback-put-on-hold-check-next-board-meeting-date-11797830091507.html
- Close: Yahoo PATANJALI.NS 306.95 vs 311.40 = −1.43% (SINGLE). NOTE Yahoo open 300.00. Second source (exchange filing / ET / NSE bhavcopy) PENDING.

## Moves list (slide 6), each needs a second source
- **Vedanta Oil and Gas** `vedog`: Mint (13:46 IST) opened ₹26.50 vs previous close ₹26.68, low ₹24.45 (−8% intraday), headline "crashes 6%"; expert reasons are opinion (weak market, crude, legal battles with the government). Close unverified. SINGLE.
- **Pernod Ricard India** `pernod`: files IPO papers confidentially with Sebi (ET headline only, details PENDING). SINGLE.
- **Battery Smart** `bsmart`: DRHP with SEBI for ₹1,650 crore offer (Mint headline only). SINGLE.

## Flows, rupee, oil
- **Rupee** `inr`: Yahoo INR=X 92.36 vs 92.295 prev (−0.07% rupee, weaker). SINGLE; second source PENDING.
- **Brent** `brent`: sources conflict: ET "above $90" (Asia morning, up more than 6% last week on Houthi attacks on Saudi facilities); Mint "$88.50, +0.50%"; Yahoo BZ=F 87.45 at close vs 90.02. DO NOT print a level until reconciled; print only "rose last week" if used.
- **FII/DII provisional** `fii`: not yet published at 15:50 IST. PENDING (needs two outlets, e.g. Financial Express + CNBC-TV18 after 16:00).
- **Tomorrow** `tomorrow`: Vedanta Aluminium buyback board meeting 22 Dec carried over from the 18 Dec notes, must be re-verified; Patanjali board 4 Jan 2027 is not tomorrow. US inflation data this week (gold stories: Mint, ET) date PENDING. Do not print a calendar line until sourced.

## Dropped
- Gold, Anthropic IPO, Trump gold coins, Spain lottery, "stocks to buy" lists: not market-moving for Indian close or tips (SEBI).
- HDFC Bank Yahoo 872.15 vs 876.45: single source, not a story.

## Words (for the planner/copy stage; not final)
- Cover literal: "Bank shares fell as the RBI quietly lines up cash for lenders" (to confirm: avoid "because").
- Cover alt: "PSU banks lose 4.39% as cash runs short".
- Avoid: "liquidity" unexplained; say "cash banks can lend". Name Patanjali Foods in full once, "Patanjali" after.
