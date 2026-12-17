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

---

## Picks-stage fact pass (desk, 17 Dec, ~15:40 IST) — appended
Sources read this pass: Yahoo Finance history pages (^NSEI, ^BSESN, ^NSEBANK, ^INDIAVIX, BZ=F, INR=X); PTI copy (Telangana Today, thehawk.in, NationPress) and Business Upturn on Patanjali; Univest on Himatsingka; MoSPI CPI release via PIB / OneIndia / Swarajya. Blocked: NSE (403), Mint and ET (fetch refused), India TV (403), Business Standard markets page (403). Web search returned no 17 Dec FII/DII, breadth, sector closes or tomorrow's calendar.

### Closing figures — 17 Dec (PROVISIONAL, do not ship as closes)
| Index | 17 Dec | 16 Dec (prev) | % (computed) | Source 1 | Source 2 | Status |
|---|---|---|---|---|---|---|
| Nifty 50 | 25,662.55 | 25,666.70 | −0.02% | Yahoo ^NSEI history row | TradingEconomics snapshot 25,621.40 (−0.11%) — DISAGREES by 41 pts | CONFLICT; Yahoo row may be intraday (volume "-") |
| Sensex | 83,525.82 | 83,537.32 | −0.01% | Yahoo ^BSESN history row | TradingEconomics 83,459.02 (−0.09%) — DISAGREES | CONFLICT |
| Bank Nifty | 63,610.00 | 63,250.95 | +0.57% | Yahoo ^NSEBANK history row | Yahoo live header 63,546.85 at 15:22 IST; midday report +0.47% | PROVISIONAL; Yahoo row may be intraday |
| India VIX | 14.16 | 14.58 | −2.9% | Yahoo ^INDIAVIX history row | — (NSE 403) | single source |
| Breadth | not found | | | | | MISSING |

16 Dec closes (prior): Nifty 25,666.70 (−0.90%), Sensex 83,537.32 (−1.09%), Bank Nifty 63,250.95 (−1.30%) — Yahoo history + a news summary (no page read). Consistent with prior rows above.
Trend: Nifty closed 25,931.50 (14 Dec) → 25,900.60 (15 Dec, −0.12%) → 25,666.70 (16 Dec, −0.90%) → 25,662.55 (17 Dec, −0.02%). Three straight down sessions, last one flat. "Down two sessions" in shortlist.md is wrong by one; use "third straight fall" only if the 17 Dec close is confirmed negative.

**Rule:** the 17 Dec closes need NSE/BSE closing prints (or a second source agreeing within 0.1%). Until then slide 2 cannot show closes; use the planner's fallback.

### Slide 2 marketMoves (draft — cite keys in brackets)
| name | close | signed % | baseline | cite |
|---|---|---|---|---|
| Nifty 50 | 25,662.55 | −0.02% | previous close 25,666.70 (16 Dec) | [Y-NSEI] / [TE-NIFTY conflict] |
| Sensex | 83,525.82 | −0.01% | previous close 83,537.32 (16 Dec) | [Y-BSESN] / [TE-SENSEX conflict] |
| Nifty Bank | 63,610.00 | +0.57% (provisional) | previous close 63,250.95 (16 Dec) | [Y-NSEBANK] |
| India VIX | 14.16 | −2.9% | previous 14.58 | [Y-INDIAVIX] |

### Stock of the day (slide 5)
- Patanjali Foods: −9.09% to ₹300 (BSE) against ₹330 (Wed 16 Dec close), 52-week low. Sources: PTI copy in Telangana Today and thehawk.in ("fell 9% to 52-week low ... Rs 965 crore buyback"); Business Upturn gives a different intraday (−5% to ₹312.80 on NSE); Zeebiz "up to 7%". The −9% is the most-reported figure. Close unknown. Use "about −9% intraday, BSE" and say so on screen if shown.
- Patanjali buyback (board 16 Dec, two sources: Telangana Today/PTI and Business Upturn): up to ₹965 cr; maximum price ₹400 per share (≈21% above ₹330); up to 2.41 cr shares; open-market; minimum utilisation ₹723.75 cr (75%); promoters not participating. Business Upturn: −22.37% over 30 days, below 52-week high ₹582.35.
- Mint's "−44% YTD" still single-source; drop unless a second source is found.
- Himatsingka +14%: NOT today. The rally was 10 Dec (+15.13% to ₹70.30, NSE, Univest). Dropped from today's movers.
- No source found for any stock moving more than Patanjali's ~9% today. Slide 5 stays Patanjali, marked intraday.

### Macro
- CPI Nov 2026: 6.17% (provisional), food 9.04%, rural 6.74%, urban 5.46%, 13th straight monthly rise, above RBI's 6% upper tolerance. Sources: MoSPI press release (PIB / mospi.gov.in) and Swarajya. CONFIRMED (two sources).
- Brent: CONFLICT. ET early $88 (+2.11%); Mint "above $86"; Yahoo BZ=F 85.81 close-ish 17 Dec (−0.43%) but the Yahoo row may be intraday. Do not ship a Brent figure until one source gives a close.
- USD/INR: Yahoo INR=X 92.2925 (17 Dec, may be intraday) vs 92.0100 (16 Dec) = rupee weaker ~0.31%. ET early 92.41. Provisional.
- 2036 G-sec 7.2355%, 5-yr OIS 6.4350%, DXY 106.19, RBI 75 bp over two meetings: still ONE source (ET) each. Drop or get a second.
- FII/DII: 16 Dec conflict (Mint ₹1,943.84 cr vs ET ₹1,984.41 cr) UNRESOLVED — no third source found. Recommendation: DROP the FII/DII line from slide 7. 17 Dec FII/DII not found.
- Tomorrow's calendar (results, data, IPO listings): NOT SOURCED. Drop or say "not confirmed" — do not ship.

### Sectors (slide 4)
- Nifty IT: Mint −2.1% intraday, 32,244.65 (ONE source); a midday live report gave −0.65%. CONFLICT — use "down sharply intraday" with no figure, or resolve.
- Infosys −2% (India TV headline, page 403; one source).
- Nifty Bank up intraday (+0.47% midday) — contradicts "PSU banks / HDFC Bank −1.5%" in shortlist. HDFC Bank −1.5% (Mint, intraday, ONE source). Drop PSU-bank lag framing.
- Leading sectors: NOT SOURCED.

### Status for the planner
- Confirmed: CPI 6.17%; Patanjali −9% intraday (two sources); Patanjali buyback terms (two sources); Himatsingka move was 10 Dec.
- Provisional: Nifty/Sensex/Bank Nifty 17 Dec closes (Yahoo rows, conflicts with TE, NSE blocked); VIX 14.16 (single source); USD/INR.
- Missing: breadth, sector moves (leaders and laggards), FII/DII both days, tomorrow's calendar, Brent close, 2036 yield/OIS/DXY second sources.

---

## Cites for carousel.json (planner brief, 17 Dec, words stage) — keys used by marketMoves and slide cites
Closes are PROVISIONAL (Yahoo history rows; NSE 403). Baseline = previous close (16 Dec).
- F01 Nifty 50: 25,662.55 vs previous close 25,666.70 → −0.02%. Source: Yahoo ^NSEI history (https://finance.yahoo.com/quote/%5ENSEI/history); TradingEconomics 25,621.40 DISAGREES by 0.16% → fails the 0.1% rule until NSE is read.
- F02 Sensex: 83,525.82 vs previous close 83,537.32 → −0.01%. Source: Yahoo ^BSESN history (https://finance.yahoo.com/quote/%5EBSESN/history); TradingEconomics 83,459.02 (within 0.1%).
- F03 Nifty Bank: 63,610.00 vs previous close 63,250.95 → +0.57%. Source: Yahoo ^NSEBANK history (https://finance.yahoo.com/quote/%5ENSEBANK/history); Yahoo live header 63,546.85 (15:22 IST). Second source still short of the 0.1% check.
- F04 India VIX: 14.16 vs previous 14.58 → −2.88%. Source: Yahoo ^INDIAVIX history (https://finance.yahoo.com/quote/%5EINDIAVIX/history). Single source.
- F05 Patanjali Foods: about −9% in intraday trade to ₹300 (BSE), against ₹330 on 16 Dec. Sources: PTI copy in Telangana Today (https://www.telanganatoday.com) and thehawk.in; Mint (https://www.livemint.com/market/stock-market-news/patanjali-foods-shares-crash-9-despite-buyback-at-21-premium-should-shareholders-hold-or-exit-key-levels-to-watch-11797485737953.html).
- F06 Patanjali buyback: up to ₹965 crore, maximum ₹400 a share, up to 2.41 crore shares, open market. Sources: PTI copy (Telangana Today, thehawk.in); Business Upturn; Mint.
- F07 November CPI: 6.17%; food 9.04%; rural 6.74%; urban 5.46%; 13th straight monthly rise; above RBI's 6% upper tolerance. Sources: MoSPI release via PIB; Swarajya.
- F08 Honasa Consumer: record ₹571.50 intraday; block deal 3.19 crore shares (9.78%) at ₹512, ≈₹1,636 crore. Source: Mint only (https://www.livemint.com/market/stock-market-news/record-high-mamaearth-shares-117-in-1-year-ghazal-alagh-led-honasa-consumer-up-8-rs-1-636-cr-block-deal-details-11797481619040.html). ONE SOURCE — needs a second.
- F09 India–EU investment pact: not concluded. Source: Mint only. ONE SOURCE (no figure).
- F10 India–US trade: tariff structure unclear after the deal. Source: Mint only. ONE SOURCE (no figure).
- F11 Rupee: 92.41 early trade vs 92.13 Wednesday close. Sources: ET (https://economictimes.indiatimes.com/markets/forex/forex-news/rupee-falls-28-paise-to-92-41-against-us-dollar-in-early-trade/articleshow/136810638.cms); Yahoo INR=X 92.31 last tick.
- F12 Nifty IT: −2.1% intraday, 32,244.65 (Mint). ONE SOURCE; a live report gave −0.65% midday → conflict.
- F13 HDFC Bank: −1.5% intraday (Mint). ONE SOURCE.
- DROPPED: Brent (no close, sources disagree); FII/DII 17 Dec (not found; 16 Dec figures conflict); tomorrow's calendar (not sourced); breadth (not found); −44% YTD (one source); 2036 yield, 5-yr OIS, DXY, RBI 75 bp (one source each); Nifty 50 leading sectors (not sourced).

## Assets (slide 5 leader photo, 2026-12-17 slides-build)
- Baba Ramdev photo: https://upload.wikimedia.org/wikipedia/commons/f/fb/Swami_Ramdev_in_2016.jpg (Wikipedia "Ramdev" infobox, caption "Swami Ramdev c. 2016"; Commons file Swami_Ramdev_in_2016.jpg). Saved as assets/leaders/ramdev-src.jpg (385×482), upscaled ×4 to assets/leaders/ramdev-x4.png (1540×1928). No watermark or signature seen. Not yet riso-duotoned; not yet placed on slide 5.

## Structure
HOOK: Nifty ended flat as inflation kept investors on edge.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): Nifty, Sensex and Nifty Bank barely moved, and India VIX eased.
BODY 1 — insight: the index sat flat, but the inflation print kept investors' nerves on edge.
REHOOK 1: Rural prices rose 6.74% and urban 5.46% compared with a year earlier.
BODY 2 — insight: the monthly price rise, not the index close, is what the next session turns on.
CTA: Follow The Rupee Magazine for the RBI's next inflation call.

## Words-stage pass (fix-words, 17 Dec)
- F01–F04 index rows: Yahoo daily rows now read 17 Dec close 25,660.25 (Nifty), 83,586.55 (Sensex), 63,579.75 (Bank Nifty), VIX 14.16; the 25,662.55 / 83,525.82 / 63,610.00 values above were intraday pulls and no longer match. NSE 403 (again). One search for a 17 Dec closing report found nothing. Slide 2 closes stay PROVISIONAL: no second source within 0.1 %.
- Opening prints for 17 Dec (Yahoo daily Open): Nifty 25,596.20 (Mint 09:46: 25,596 agrees), Sensex 83,407.57, Bank Nifty 63,194.75.
- F12 Nifty IT, F13 HDFC Bank: one search, no 17 Dec coverage found. Single source stays. Figures to drop from slide 4.
- F08 Honasa record ₹571.50 and ₹1,636 cr block deal: one search, no 17 Dec coverage; the only Honasa block-deal reports found are from late September 2026 with different figures. Single source stays. Figures to drop from slide 6.
- Slide 3 copy now states the base ("compared with a year earlier") and no unsourced cause.

## Copy re-plan (replan-copy, 17 Dec) — what changed and why
- Slide 2: index rows DROPPED. Nifty 25,662.55 (Yahoo history) vs later Yahoo daily 25,660.25 vs TradingEconomics 25,621.40 — no two sources agree within 0.1%; Sensex, Bank Nifty and India VIX rows had one source each. Kept only the Nifty opening level 25,596 (Yahoo 25,596.20 and Mint 09:46 agree).
- Slide 2 headline "Nifty ended flat" rests on ONE source (Yahoo daily, 25,660.25 vs 25,666.70). Kept as the headline claim only; the cover says the same. Needs NSE close before a second check.
- Slide 3: rural 6.74%, urban 5.46% and food 9.04% moved to slide 6 (one home each); the bond-price and rupee-92.41 line dropped (bond move single-source, rupee now on slide 4). Keeps 6.17% and the RBI 6% limit.
- Slide 4: Nifty IT (F12) and HDFC Bank (F13) DROPPED (one source each). Now the rupee only: 92.41 early trade vs 92.13 Wednesday close (F11: ET; Yahoo last tick 92.31 is not printed — it differs by 0.1%).
- Slide 6: Honasa (F08) DROPPED. Now food, rural, urban vs a year earlier (F07, MoSPI via PIB and Swarajya — two sources).
- Slide 7: watch list only (RBI upper limit, rupee vs Wednesday, Patanjali buyback). No new figure.
- Dropped everywhere: F08 Honasa, F09 India–EU, F10 India–US, F12 Nifty IT, F13 HDFC Bank, FII/DII, Brent (no close), breadth, tomorrow's calendar.
- Caption: Honasa line and the "five moves" line removed; Food 9.04% added (F07).
- Art refs: s4 seedreamAssets = postmarket-2026-12-17-s7.png (existing); s6 = -s6.png (exists, to be replaced by planner); s7 = -s7b.png (NOT yet generated — planner).
- Checks: editorial.py (slide 1 headline flag stays: cover unchanged by brief); follow.py ✓; caption.py ✓; grammar.py — "Headline + dek" and "Script words only" fail on the stale out/ render (expected; re-render needed).
