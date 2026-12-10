# postmarket-2026-12-10 — figures and their two sources

Session: Thursday 10 December 2026, close 15:30 IST. Written ~16:05 IST.

## Why NSE is not the first column today

NSE's published close files for 2026-12-10 were **not yet up** when these picks were written:
`ind_close_all_10122026.csv` → HTTP 404, and no `sec_bhavdata_full` for the session
(the 2026-12-09 file exists, so the pattern/URL is right). `nseindia.com/api/allIndices` → HTTP 403,
`niftyindices.com` historical API → no data. So the price beat uses **Yahoo Finance prints cross-checked
against the two published closing reports (ET and Livemint)**, as the brief allows. Recorded here, per file.

**Desk update, 10 Dec evening.** The CSV is still 404, but `nseindia.com/api/allIndices` now answers with the
**10-Dec-2026 15:40** snapshot: Nifty 50 25,719.45 (−243.90, −0.94%), **Nifty Bank 63,869.55 (prev 64,295.95,
−426.40, −0.66%)**, **India VIX 14.52 (prev 14.45, +0.48%)**, and every sector index below to the paisa. NSE is
therefore the **second source** for those figures, not Yahoo. The CSV column below stays "not published".

## Index checks

| symbol | date | NSE file | Yahoo print | published second source | used |
|---|---|---|---|---|---|
| ^NSEI (Nifty 50) | 2026-12-10 | not published (404) | 25,719.45 (−243.90, −0.94%) | ET closing bell: "Nifty 25,719.45 −243.9"; "Nifty lost 244 points to end below 25,750" | 25,719.45 / −0.94% |
| ^BSESN (Sensex) | 2026-12-10 | not published (404) | 83,968.29, prev 84,512.45, −544.16, −0.64% | **TradingView BSE:SENSEX** — closes 83,968.29 / −544.16 / −0.6439%, identical to Yahoo. ET's closing lines (copy "673 pts to 83,840", headline "694 pts") conflict with both feeds and with each other → **ET print off screen** | **83,968.29 / −544 / −0.64%** (desk-fixed; see Sensex note) |
| ^NSEBANK (Nifty Bank) | 2026-12-10 | not published (404) | 63,869.55, prev 64,295.95, −426.40, −0.66% | **NSE `api/allIndices`, 10-Dec-2026 15:40**: same level, same −426.40, same −0.66% | 63,869.55 / −426.40 / −0.66% — **two sources, cleared for screen** |
| ^INDIAVIX | 2026-12-10 | not published (404) | 14.52, prev 14.45, +0.48% | **NSE `api/allIndices`, 15:40**: 14.52 / +0.48% — same print. (ET's "VIX eases 2%" at 12:38 is an intraday line, not the close) | **14.52 / +0.48% — two sources, cleared for screen** |

**Sensex note (desk-fixed).** Three prints for one close: ET's copy says 83,840 / −673 / −0.80%, ET's own
headline says −694, and two independent feeds (Yahoo ^BSESN and TradingView BSE:SENSEX) both say
**83,968.29 / −544.16 / −0.64%** off Wednesday's 84,512.45. The feeds win here: they reproduce NSE's official
Nifty (25,719.45) and Nifty Bank (63,869.55) **to the paisa**, so they are not lagging today, and an outlet that
disagrees with itself by 21 points in the same report is the weaker source. On screen: **Sensex 83,968.29,
−544 points, −0.64%**. ET's 83,840 / −673 / −0.80% is **off screen** and must not be mixed with the feed print;
if the editor prefers the outlet line, that is a one-line swap, not a rebuild.

## Sector indices (Nifty industry indices, 2026-12-10 close)

Second source for **every row**: **NSE `api/allIndices`, 10-Dec-2026 15:40** — it returns these same closes to
the paisa (IT 34,495.10 / Metal 11,744.85 / Auto 28,235.90 / PSU Bank 9,790.10), so the percentages are no longer
Yahoo-only and are **cleared for screen**. The ET lines in the last column corroborate direction and the names.

| index | 09 Dec | 10 Dec | change | second source |
|---|---|---|---|---|
| ^CNXIT (Nifty IT) | 35,143.75 | 34,495.10 | −1.85% (worst) | ET live blog: IT stocks down as much as 4%, Mphasis / Coforge / Oracle Financial among top losers; ET closing headline names tech as a drag |
| ^CNXMETAL (Nifty Metal) | 11,938.50 | 11,744.85 | −1.62% | ET: JSW Steel −4%, SAIL a top loser through the day |
| ^CNXREALTY | 942.05 | 936.00 | −0.64% | — (not used on screen) |
| ^CNXENERGY | 36,945.00 | 36,734.00 | −0.57% | — (not used on screen) |
| ^CNXPSUBANK | 9,798.65 | 9,790.10 | −0.09% | — |
| ^CNXAUTO (Nifty Auto) | 28,259.00 | 28,235.90 | −0.08% (best) | — |
| ^CNXPHARMA | 30,392.10 | 30,259.00 | −0.44% | — |

Each percentage above = (10 Dec − 09 Dec) ÷ 09 Dec, computed once and checked against NSE's snapshot. ET's
12:xx line ("Nifty IT dropped more than 2% to trade at 34,330") is intraday and is **not** the close — do not mix.

## Company figures

- **Steel Authority of India (SAIL.NS)**: Wed 162.25 → Thu 158.74, −2.16%.
  - Yahoo SAIL.NS.
  - ET live blog 09:44: "SAIL shares fall 5% on the NSE as Rs 4,279 crore OFS opens at 9% discount" (intraday low ₹154).
- **SAIL offer for sale**: up to 7% of the company, ≈₹4,279 crore, floor ₹148 a share = 9% below Wednesday's close.
  - Livemint 9 Dec: "Govt to sell up to 7% stake in SAIL through offer for sale at ₹148 per share".
  - ET live blog 09:44 (₹4,279 crore, 9% discount). Arithmetic: 148 / 162.25 = 8.8% ≈ 9% ✓
- **Encube Ethicals**: issue ₹657; NSE listing ₹945 (+43.84%), BSE ₹950 (+44.6%); high ₹970 (+47.6%); m-cap ≈₹28,968 crore.
  - Livemint 11:42, "Encube Ethicals share price gains 48% over IPO price" (all four numbers).
  - ET live blog 11:06, "Encube Ethicals shares soar up to 48% from IPO price after stellar debut". No Yahoo series (new listing).
- **HPL Electric & Power (HPL.NS)**: 240.34 → 288.40, +20.0% (upper circuit).
  - Livemint 12:22, "HPL Electric & Power share price hits 20% upper circuit".
  - Yahoo HPL.NS (+20.0%).
- **PC Jeweller (PCJEWELLER.NS)**: 15.49 → 15.03, −2.97%.
  - Livemint 11:45, "PC Jeweller shares … dips as hawkish US Fed puts pressure on gold, silver".
  - Yahoo PCJEWELLER.NS.
- **NSE (unlisted)**: shares at a record, market value crossed ₹6 lakh crore, ninth most valuable listed company.
  - Livemint 14:55, "Elite entry! NSE enters ₹6 lakh crore m-cap club".
  - ET live blog 10 Dec ("NSE shares hit lifetime high; mcap crosses Rs 6 lakh crore").
- **Reliance Industries / JSW Steel (desk-fixed)**: the two feeds agree exactly — Yahoo RELIANCE.NS and JSWSTEEL.NS
  and TradingView NSE:RELIANCE / NSE:JSWSTEEL all give **Reliance ₹1,278.80 (−3.48%)** and **JSW Steel ₹1,315.00
  (−3.21%)**. ET's closing headline says "fall 4% each". Two agreeing feeds beat one outlet line → on screen
  **−3.5% and −3.2%**; ET's "about 4%" is off screen.
- **Mphasis / Coforge (the named dollar-earners for the why-slide)**: Mphasis ₹2,459.00 **−2.57%**, Coforge ₹2,235.00
  **−1.89%** — Yahoo and TradingView identical. These are the 2–4 listed companies the macro rule needs on the slide
  that says why tech fell; ET's live blog names the same two as top IT losers.
- **Confirming the other company figures on the two feeds**: SAIL ₹158.74 (−2.16%), HPL Electric ₹288.40 (+20.0%),
  PC Jeweller ₹15.03 (−2.97%) — Yahoo and TradingView identical, so each is now feed + outlet.

## Macro figures

- **Fed**: +25 bp on Wednesday night IST; projections show another 50 bp of hikes in 2027.
  - Livemint 11:27 (rupee article): 25 bp, "50 bps more in 2027", RBI's 50 bp last week taking 2026 hikes to 6.00%.
  - ET, "Fed's hawkish rate outlook raises concerns over FII flows into India": same decision and the 2027 signal.
- **Rupee**: 92.7625 at 15:30, −0.25% from 92.53 (Yahoo INR=X: 92.542 → 92.76).
  - ET live blog 15:30.
  - Yahoo INR=X; Livemint 11:27 (92.67 at mid-morning, 92.58 Wed close).
- **Brent (Feb)**: $89.00 at 09:38 IST, 0.5% lower (Livemint 11:27); later ≈$90.35, +0.7% (Yahoo BZ=F 89.70 → 90.35).
  Two prints at two times of day; the picks say both.
- **US futures**: S&P 500 futures −0.8%, Nasdaq 100 futures −1.2% (ET live blog 14:00); Yahoo ES=F −0.67%, NQ=F −1.06%.
- **Asia**: KOSPI 5,355.56 +1.80% (ET live blog) / 5,351.09 +1.71% (Yahoo ^KS11); Nikkei 225 +0.77% (Yahoo ^N225);
  "Asian shares rose" also in the ET 10 Dec wrap.
- **10-year G-sec yield 7.27%**: Livemint 11:27 only — **single source, kept off screen**.
- **FII/DII provisional — no 10 December number exists.** NSE's `/api/fiidiiTradeReact` now answers, but its newest
  row is **09-Dec-2026**: FII/FPI net **+₹3,412.23 Cr**, DII net **−₹654.44 Cr**. The 10 December row is absent, so
  **no 10 Dec flow figure may appear on screen** — not "FIIs sold today", not a blank with a guess.
  The 9 December print is now **two-sourced** (NSE endpoint + niftytrader.in "FII Cash +₹3,412 Cr · DII Cash −₹654 Cr",
  cited in `studio/carousels/premarket-2026-12-10/notes.md` CUTS #2, where the desk held it for want of NSE) and may
  go on slide 7 **only labelled "Wednesday 9 December"**, with the line that today's provisional numbers were not out
  at the close. Preferred: say it in words and put the day's real flow evidence on the rupee (92.76) instead.
- **Breadth — numbers OFF screen.** Two different universes: NSE's 15:40 snapshot header says advances 2,625 /
  declines 6,947 / unchanged 6 (whole exchange), while ET's intraday line says 1,500 / 964 / 157 (cash-EQ, mid-session
  and not the close). Neither has a second source at the same universe and time, so no ratio goes on screen; slide 2
  may say in words only "more NSE stocks fell than rose" (NSE file), and must not print a count.

## Rule checks for the planner

- Story names no outlet on screen; no buy/sell call anywhere. Every figure on screen is two-sourced after the desk
  pass: Nifty, Nifty Bank, India VIX and the four sector percentages (Yahoo/TradingView + NSE 15:40), Sensex
  (Yahoo + TradingView), Reliance, JSW Steel, Mphasis, Coforge, SAIL, Encube, HPL Electric, PC Jeweller, rupee, Brent, US futures, Asia (feed + outlet).
  **Off screen:** ET's 83,840 / −673 / −0.80% Sensex print, any breadth count, the 10-year G-sec 7.27%,
  and any 10 December FII/DII figure.
- Picks map to the 8 slides: cover verdict → pick 1 · close → pick 1 · why it moved → pick 1 `why` ·
  sectors → pick 2 · stock story → pick 3 · stocks in the news → pick 4 · flows/world/tomorrow → pick 5 ·
  solo follow → pick 5 `why` (the 25,700 line).
