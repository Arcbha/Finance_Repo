# Fact ledger — Pre-market, Monday 21 December 2026

Scope: facts only. No slide copy, art or layout. Information cut-off **07:03 IST, Mon 21 Dec 2026**;
prior Indian session **Fri 18 Dec 2026**; prior US session Fri 18 Dec (close 02:30 IST 19 Dec). Outlet
names are never on screen; cite keys only.

## Cite keys (all fetched/saved 21 Dec, 07:09–07:10 IST)

| key | what | published | url |
|---|---|---|---|
| F01 | Asia open, SOX, chip export controls, yen (candidate 0) | 21 Dec 06:19 IST | https://economictimes.indiatimes.com/markets/us-stocks/news/global-market-today-asian-stocks-open-higher-following-wall-street-gains/articleshow/136907602.cms |
| F02 | Sebi 22 Dec board agenda report (candidate 1) | 20 Dec 23:54 IST | https://www.livemint.com/market/stock-market-news/sebi-to-discuss-rs-1-lakh-sme-ipo-limit-easier-fpi-rules-and-2-other-market-reforms-at-dec-22-board-meet-11797789359047.html |
| F03 | Outlook 21 Dec: Nifty/Sensex Friday close, GIFT Nifty, Kospi (candidate 3) | 21 Dec 06:56 IST | https://www.livemint.com/market/stock-market-news/stock-market-outlook-for-upcoming-week-dec-21-25-us-inflation-data-to-fii-flows-5-factors-to-dictate-sensex-nifty-11797750073320.html |
| F04 | Rupee Friday close (candidate 5) | 18 Dec 16:39 IST | https://economictimes.indiatimes.com/markets/forex/forex-news/rupee-slips-to-one-week-low-on-dollar-rally-debt-outflows/articleshow/136849926.cms |
| F05 | Week ahead, US PCE Wed (candidate 7) | 19 Dec 09:12 IST | (saved copy; candidate 7 url in news/morning/2026-12-21/candidates.json) |
| F06 | India bonds Friday, Brent weekly, liquidity deficit (candidate 8) | 18 Dec 18:21 IST | https://economictimes.indiatimes.com/markets/bonds/india-bonds-end-week-flat-as-oil-spike-spooks-bulls/articleshow/136852851.cms |
| F07 | US close 18 Dec: S&P/Nasdaq/Dow, Micron, Nike (candidate 9) | 19 Dec 02:47 IST | (saved copy; candidate 9 url in candidates.json) |
| F08 | Maharashtra Oil Extractions Sebi clearance (candidate 10) | 18 Dec 22:02 IST | https://economictimes.indiatimes.com/markets/ipos/fpos/maharashtra-oil-extractions-gets-sebi-approval-for-ipo-to-raise-rs-370-crore/articleshow/136858354.cms |
| F09 | Retail IPO flows 2026 (candidate 11) | 21 Dec 06:34 IST | https://economictimes.indiatimes.com/markets/ipos/fpos/retail-investors-lead-ipo-play-first-time-since-2023/articleshow/136907659.cms |
| F10 | Week outlook: Brent/WTI settle, FII flows (candidate 13) | 20 Dec 13:08 IST | (saved copy; candidate 13 url in candidates.json) |
| NSE-A | NSE index archive CSV, 18-12-2026 (Nifty 50 close) and 17-12-2026 (prior close) | 18 Dec 2026 | https://nsearchives.nseindia.com/content/index/nifty_ind.csv (17 Dec file: ind17.csv) |
| NSE-ALL | NSE `/api/allIndices` JSON, timestamp 18-Dec-2026 15:40, advances 5,479 / declines 4,071 | 18 Dec 15:40 | https://www.nseindia.com/api/allIndices (saved /tmp/nse2.json) |
| YAHOO | Yahoo Finance chart API `^NSEI`, 5d daily closes | 18 Dec close | https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI?interval=1d&range=5d |
| YAHOO-BANK | Yahoo `^NSEBANK`: 17 Dec 63,579.75 → 18 Dec 63,909.60 | 18 Dec close | https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEBANK?interval=1d&range=5d |
| YAHOO-BZ | Yahoo `BZ=F` Brent front-month **futures**: 17 Dec 89.66 → 18 Dec 90.02 → 21 Dec 88.06 (Yahoo-dated 21 Dec; Sunday-evening/Asia session) | 18 Dec settle / 21 Dec | https://query1.finance.yahoo.com/v8/finance/chart/BZ%3DF?interval=1d&range=5d |
| YAHOO-US | Yahoo `^GSPC` 17 Dec 7,196.60 → 18 Dec 7,301.33 (+1.46%); `^IXIC` 24,420.18 → 24,888.18 (+1.92%) | 18 Dec close | https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?interval=1d&range=5d · https://query1.finance.yahoo.com/v8/finance/chart/%5EIXIC?interval=1d&range=5d |

Note on NSE: direct `nseindia.com` page requests returned HTTP 403 this session; the archive CSVs and the
`/api/allIndices` JSON were retrieved and are the primary NSE artefacts. No NSE bhavcopy CSV was parsed
(`/tmp/bhav.csv` holds an HTML error page) — the index archive CSV is the NSE price source used.

## Verified figures

### Slide 2 — marketMoves (signed, named baseline, NSE + Yahoo)

Indian cash session Fri 18 Dec 2026 (previous session; prior close = Thu 17 Dec 2026):

| instrument | 17 Dec close | 18 Dec close | change | cite |
|---|---|---|---|---|
| Nifty 50 | 25,660.25 | 25,728.55 | **+0.27%** (+68.30 pts) | NSE-A, NSE-ALL, YAHOO, F03 |
| Nifty Bank | 63,579.75 | 63,909.60 | **+0.52%** (+329.85) | NSE-ALL |
| Nifty IT | 32,258.30 | 32,692.70 | **+1.35%** (+434.40) | NSE-ALL |

Yahoo `^NSEI` daily closes: 14 Dec 25,931.50 · 15 Dec 25,900.60 · 16 Dec 25,666.70 · 17 Dec 25,660.25 ·
18 Dec 25,728.55 (matches NSE-A exactly; +0.27% from the 17 Dec close). Avoid the Yahoo
`chartPreviousClose` field (25,931.50) — for a 5d range it is the 14 Dec close, not the previous session.

GIFT Nifty — **indicative futures quote, not a cash price**: about **25,800** in early deals, i.e.
**+0.28% vs the 17 Dec Nifty 50 futures previous close basis used in the source** and above Friday's
Nifty 50 cash close of 25,728.55; printed in F03 at 06:56 IST (quoted by a broker, single source,
pre-07:03). Must be labelled indicative; the previous-close baseline for GIFT Nifty futures itself is
NOT independently fetched — flag as a gap rather than printing a % against a futures previous close.
- GIFT Nifty ≈25,800 vs Friday Nifty 50 cash 25,728.55 ≈ +0.28% — do not present as "vs previous close".

Futures vs last close, explicitly labelled:
- **Brent crude futures settled $90.01/bbl on Fri 18 Dec, +0.4% (+36 cents)** — last close (F10).
- WTI futures settled $81.25/bbl, −0.32% (−26 cents) (F10).
- **Brent weekly move ≈ +4.9% over the week** (F06) and "on track to gain more than 6%" (F10) — the two
  weekly figures clash; on screen use the **daily** settle only and state "up for the week" without a
  number, or drop. Correction to picks text: "Brent rose 4.9% **on Friday**" was wrong → weekly.

### Slide 3 — global

- US close Fri 18 Dec (F07, provisional data): S&P 500 **+1.48%** (+105.43) to **7,302.03**; Nasdaq
  Composite **+1.93%** (+468.00) to **24,892.04**; Dow **+1.24%** (+607.65) to **49,581.44**. Third
  straight up day; all 11 S&P sectors higher; all three indices weekly gains, Dow and S&P first weekly
  rise in three weeks. (Second-source status: single outlet, Reuters-sourced → mark as single-source.)
- Chip index (SOX) **+15.2% over the prior two sessions** before Friday's slight fall on Micron (F01).
  Reject the picks line "Nasdaq +7.7% over three sessions" — not in any saved article (see Rejections).
- Micron: Q1 earnings beat, flagged US export controls, China weakness, data-centre spending; stock
  fell Friday (F01, F07, F09). Nike: missed Q2 revenue estimates, steep China sales slump (F07).
- BoJ: "signalled last week that policy changes were on the table at every meeting" — **no hike size,
  no hike date** in saved sources (F01). The picks line "Bank of Japan hiked" is UNVERIFIED → omit.
- Asia Monday: Kospi **+1.21%** (62.46 pts) to 5,212.94 at the open (F03); Asian shares higher (F01).
- **Yahoo cross-check on the India closes (YAHOO, YAHOO-BANK):** Nifty 50 25,728.55 and Nifty Bank
  63,909.60 on 18 Dec match NSE-A / NSE-ALL exactly; both sources give Nifty 50 previous close
  25,660.25 (Thu 17 Dec), so the +0.27% sign, baseline and period are confirmed by two independent
  feeds. Row 1 of the marketMoves table (Nifty 50 +0.27%) therefore has the required NSE + Yahoo pair;
  Nifty Bank and Nifty IT rows are NSE-only until a Yahoo/other second quote is fetched.
- **Brent futures, not cash (YAHOO-BZ):** 17 Dec 89.66 → 18 Dec 90.02 (+0.40%) agrees with the F10
  settle of $90.01 (+0.4%); the same series printed **88.06 dated 21 Dec 2026** (Sunday-evening/Asia
  futures session) = **−2.2% vs the 18 Dec settle**. That is a live futures quote seen after Friday's
  close and inside the 07:03 cut-off window — usable ONLY as an explicitly labelled morning futures
  print, never as a Friday close and never as a signed close-to-close move. Use the trade-date logic:
  the 21 Dec bar is Monday Asia-hours futures, the last *close* is 18 Dec.
- Yahoo cross-check (YAHOO-US): S&P 500 7,301.33 (prev 7,196.60 = +1.46%) and Nasdaq Composite 24,888.18 (prev
  24,420.18 = +1.92%) — within rounding of the wire prints above; the prior two sessions also closed up
  (YAHOO-US path 6,974.08 → 7,196.60 → 7,301.33), confirming "third straight up day".
- US 10-yr Treasury yield **4.98%**, little changed in early Asia (F01).
- US Senate passed measures tightening export controls on advanced chips/equipment after the Nvidia
  CEO controversy (F01) — a legislative step, not enacted.

### Slide 4 — India macro

- ₹/$ **92.3050** close Fri 18 Dec, intraday low **92.4875**, one-week low, little changed (F04,
  18 Dec 16:39). Note: F10 says "settling at 92.38" (18 Dec 15:30 close) — clash; use F04's 92.3050
  and flag the discrepancy. Rupee weak for a third session (F10).
- India benchmark bond **6.94% 2036 yield 7.2191%** Fri 18 Dec (prev 7.2385%) — bonds gave back week's
  gains (F06).
- Banking-system liquidity deficit **above ₹3 trillion**, first time in almost two years (F06).
- **RBI repo rate: NOT independently verified** (no RBI primary source in saved material). The picks
  line "RBI raised rates by 50 bps" has no date and no second source → gap, do not print. Working
  text only: F03 refers to "cumulative 75 basis points in its previous two policy meetings"; cannot be
  squared with "50 bp" → unresolved.

### Slide 5 — geopolitics

- Tanker attacks in the Middle East during the US–Iran war (≈10 months in) lifted crude; Brent settled
  $90.01 (F06, F10, F13). No dated primary source for the attacks; keep as reported context.
- Proposed US chip export controls (F01) — separate chain, do not merge causes.

### Slide 6 — stocks and flows

- **Maharashtra Oil Extractions**: Sebi final observations issued **18 Dec 2026**, IPO up to **₹370
  crore** (fresh issue + OFS); filed papers September 2026 (F08). Single-source (no Sebi filing link) —
  "reported", keep one line.
- Retail IPO flows 2026 (F09, 21 Dec 06:34): retail **₹45,803 cr** vs FPIs ₹34,676 cr and MFs ₹37,535
  cr; **139** companies listed, **₹1.97 lakh cr** raised (vs ₹1.76 lakh cr / 103 companies in 2025);
  ~70% of mainboard IPOs above issue, average listing gain **13.55%**. Single-source (ET + Prime
  Database) — needs a second source before display.
- FII flows (F10, 20 Dec): FIIs back as net buyers last week, **₹10,390 cr** provisional NSE data;
  December-to-date ₹9,140 cr; DIIs net sellers −₹890 cr. Single-source (provisional).
- Micron/Nike US read-through only; no Indian listed name verified for these.

### Slide 7 — timed watch

- Sebi board meeting **22 Dec 2026** — from F02 report only, **no Sebi primary board-agenda filing
  verified**; keep as "reported". Agenda reportedly: ₹1 lakh SME IPO limit, easier FPI rules,
  IPO-proceeds use, MII governance.
- US **PCE inflation (November)** due **Wednesday 23 Dec**, the headline US release of the holiday week
  (F05, F10); expectations cited at core PCE **3.3%** y/y (F05). A US CPI release this week was NOT
  verified — F07/F05 speak of PCE; do not print "US inflation CPI".
- NSE/BSE holiday-shortened sessions and F&O expiry: NOT verified from exchange circulars → gap.
- India farm tariffs (US apples, soybean oil, animal feed quotas): from a second Mint report only;
  not verified against a USTR/Commerce filing → reported, low confidence.

## Rejections / corrections to picks text

1. "Nasdaq rose 7.7% over three sessions" — absent from every saved article; drop. Use the verified
   third-day +1.93% and SOX +15.2% two-session figures instead.
2. "Brent rose 4.9% on Friday" — wrong. Friday settle $90.01, +0.4%; 4.9% was the **weekly** move (clash
   with 6% weekly in F10).
3. "Bank of Japan hiked" — no hike in F01 (only a signal that policy changes were on the table).
4. "RBI raised rates by 50 bps" — unverified, no date; gap.
5. Cover theme: "Friday's rally is borrowed against oil, the rupee and a rate hike India hasn't priced"
   — the "India hasn't priced / borrowed rally" interpretation is editorial and unsupported by a
   second source; the *verified* event footing is: Wall Street's third up day + Asia higher, against
   Brent settle $90.01 and Nov CPI (unverified) and rupee 92.305. CPI **6.17% for November** is
   single-source (F03/F06) — MoSPI primary not fetched → gap; keep as one reported number or omit.

## Date / year checks

- Monday 21 Dec 2026 confirmed a trading day; prior session Fri 18 Dec; NSE index file datestamped
  18-12-2026 15:40 IST; US session 18 Dec closed 02:30 IST 19 Dec. All articles published 18 Dec–21 Dec
  2026 (timestamps above); no 2025 carry-over or off-year RSS item used. Latest saved article timestamp
  06:56 IST (F03) — everything quoted is ≤ 07:03 IST cut-off. Holidays: 25 Dec (Christmas), 1 Jan 2027.
- GIFT Nifty quote (F03, 06:56) is pre-cut-off ✓.

## Missing / unavailable (do not fabricate)

- GIFT Nifty futures previous-close baseline (no independent fetch; NSE 403).
- RBI repo rate / policy date; MoSPI November CPI primary confirmation; Sebi board agenda primary.
- NSE/BSE holiday session timings and F&O expiry circular; Japan BoJ hike size/date; US CPI this week
  (PCE Wed is verified instead).
- Second source for retail IPO figures (₹45,803 cr), Maharashtra Oil clearance, rupee close clash
  92.3050 vs 92.38.
- Brent weekly % (4.9 vs 6 — use daily only).

## Open verdict for planner

- Cover theme may only use verified facts: Wall Street third straight day (S&P +1.48%, Nasdaq +1.93%),
  Asia higher (Kospi +1.21%), Brent settle $90.01 (+0.4%), rupee 92.3050, Nifty 25,728.55 +0.27%.
  Drop the "borrowed rally / not priced" interpretation; the Sebi 22 Dec board items and retail IPO
  flows remain single-source/reported until a second source is fetched.

## Structure
HOOK: The Nasdaq rose 1.92% for a third straight day.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): Nifty investors saw technology shares lead a quiet Friday. Nifty 50 barely moved on Friday; its technology shares did the lifting.
BODY 1 — insight: The S&P 500 and Dow rose on Friday. Wall Street rose again Friday, and buyers abroad often start the week in a good mood.
REHOOK 1: The S&P 500 and Dow rose on Friday.
REHOOK 2: US publishes inflation data on Wednesday.
BODY 2 — insight: Rupee holders face banks short of cash and a one-week low. When banks run short of lendable cash, rupee holders see the currency slip.
BODY 3 — insight: US publishes inflation data on Wednesday. PCE inflation, the US price measure the Federal Reserve watches, lands on Wednesday 23 December.
CTA: Follow The Rupee Magazine to see if the third up day holds.
