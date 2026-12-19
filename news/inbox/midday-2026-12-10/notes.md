# Midday deep dive · 2026-12-10 · HFCL — facts, sources, prices

Subject chosen: menu `c1` (stock) → `status: building`. §3 re-check done 2026-12-10 ~12:35 IST: HFCL is **not** in
today's pre-market picks (Fed / Tata Sons / crude / roundup lines), today's post-market is not built yet, and no deep
dive in the last seven days (2026-12-03 → 2026-12-09, morning `news/deepdive/*/midday.json`, evening files and
`studio/carousels/*` titles) touched HFCL or telecom equipment. No repeat → c1 stands, no switch to c3.

Sources read (input only, never named or shown on any slide, T36):
- S1 = https://www.livemint.com/market/stock-market-news/hfcl-demerger-multibagger-return-of-163-in-2026-company-to-split-into-two-firms-check-share-swap-ratio-11796874187427.html (`article.md`, 444 words, published 2026-12-10 09:22 IST)
- S2 = https://economictimes.indiatimes.com/markets/stocks/news/hfcl-board-approves-demerger-of-epc-business-into-wholly-owned-subsidiary-shareholders-to-get-1-hcsl-share-for-every-10-shares/articleshow/136594424.cms (`leads/01.md`, 623 words, published 2026-12-09 18:45 IST)

## Figures — two sources each

| # | Figure / fact | S1 (Mint) | S2 (ET) | Verdict |
|---|---|---|---|---|
| 1 | Swap ratio: 1 fully paid-up Re 1 share of HFCL Connectivity Systems for every 10 Re 1 shares of HFCL held on the record date | ✓ "share swap ratio has been set at 1:10 … one fully paid-up share … for every 10 shares of Re 1 face value" | ✓ "one fully paid-up equity share of HCSL for every 10 fully paid-up equity shares held in HFCL on the record date" | ships |
| 2 | Board approved a Scheme of Arrangement demerging the EPC + system-integration business into HFCL Connectivity Systems Ltd (HCSL), wholly owned subsidiary; approved 2026-12-09 | ✓ filing quote, "in filing on Wednesday" | ✓ "board has approved a scheme of arrangement to demerge … into its wholly owned subsidiary" | ships |
| 3 | 163% gain in 2026 so far (NSE data) | ✓ "multibagger returns of 163 per cent in 2026 so far" | ✓ "gained nearly 163% so far in 2026, according to NSE data" | ships — **and re-computed**: NSE bhavcopy 01012026 close ₹68.92 → 09122026 close ₹181.34 = **+163.1%** (Yahoo HFCL.NS same two closes). So the 163% counts from the first session of 2026 |
| 4 | New company to list separately on BSE and NSE, subject to statutory/regulatory approvals | ✓ "shares of both the companies will list separately" + "subject to … approvals" | ✓ "proposed to be listed on BSE … and the NSE …, subject to requisite approvals" | ships |
| 5 | Listing timeline: completion by Q4 FY2028 | ✓ "expected to be completed by the Q4 of FY2028" / filing quote "fourth quarter of FY28" | ✗ not stated | **single source (S1, quoting the company's filing)** — if it goes on screen, attribute it as the company's own guidance, not as a fact |
| 6 | What the remaining HFCL keeps: optical fibre and optical fibre cables, optical connectivity solutions, telecom and defence equipment; spends on manufacturing, technology and R&D | ✓ "priorities investments in manufacturing capabilities, technology development and innovation"; "home-grown telecom gear maker" | ✓ "technology-driven products and manufacturing business, comprising high-end optical fibre and optical fibre cables, optical connectivity solutions, and telecom and defence equipment" | ships |
| 7 | What HCSL takes: EPC and system-integration business — public and defence communication / digital infrastructure projects, project-based and working-capital intensive | ✓ "growth in the EPC and system integration business"; "align its financial resources and working capital with project execution requirements" | ✓ "project-based and working-capital intensive" | ships |
| 8 | HCSL shareholding mirrors HFCL's; shares issued in proportion to holding on the record date | ✓ "in proportion to their respective shareholding in HFCL as on the record date" | ✓ "shareholding of HCSL will mirror that of HFCL" | ships |
| 9 | Record date not yet announced | ✓ "will be announced in the due course" | ✓ "which will be determined in accordance with the scheme" | ships |
| 10 | 52-week high ₹282.25 (21 Oct 2026), 52-week low ₹59.82 (27 Jan 2026) | ✗ | ✓ | ships — **second source: Yahoo Finance HFCL.NS chart meta** `fiftyTwoWeekHigh 282.25`, `fiftyTwoWeekLow 59.82` (read 2026-12-10 12:38 IST) |
| 11 | Upper circuit close at ₹181.34 on 2026-12-09 — the session the demerger was filed | ✓ "hit the upper circuit of 5 per cent to close at ₹179.79 on BSE during Wednesday's trading session" (BSE price) | ✓ "surged 5% … to hit the upper circuit of Rs 181.34 apiece … traded in the range of Rs 172-181.34" (day mislabelled "Tuesday") | ships on the **price sources**: NSE bhavcopy 09122026 prev 172.71 → close 181.34, low 172.00 high 181.34 (= +5.0%, the 5% band); Yahoo same. ET's range/low/high match NSE's 9 Dec exactly, so ET's "Tuesday" is a copy slip for 9 Dec; Mint's ₹179.79 is the BSE close, not NSE |
| 12 | Market cap ₹27,755.95 crore at ₹181.34 | ✗ | ✓ | **single source (S2)** — do not put on screen unless a second source is found |
| 13 | Demand driver named: global demand for optical connectivity from AI infrastructure, data centres, cloud, next-gen networks | ✗ (S1 says manufacturing/technology only) | ✓ | **single source (S2)** — usable only as the company's own rationale in S2's words, or re-sourced |
| 14 | Deals in network design, supply and maintenance for telecom operators ("home-grown telecom gear maker") | ✓ | ✓ (implicitly, via product list and project track record) | ships |

Dropped: **"175% over one year"** (S1 only, and it is a different window from the 163%; the menu verdict already struck it). Not used.

## Prices (NSE + Yahoo, every close read twice)

Window: 2025-12-31 → 2026-12-09 (the last completed session at build time; the 2026-12-10 session was still running at
12:38 IST). NSE = `nsearchives.nseindia.com/products/content/sec_bhavdata_full_<DDMMYYYY>.csv`, CLOSE_PRICE, series EQ;
benchmark = `nsearchives.nseindia.com/content/indices/ind_close_all_<DDMMYYYY>.csv`, "Nifty 50"; Yahoo = chart API
HFCL.NS / ^NSEI, 1d. **All pairs agree exactly (0.00%).** The 10 Dec intraday print (HFCL ₹186.30, +2.73%, day high
₹190.40 vs a 5% upper limit of ₹190.41; Nifty 50 25,846.75, −0.45%) is Yahoo alone — intraday, not a close.

```json
{"currency":"INR",
 "series":{
  "HFCL":{"display":"HFCL","points":[
    {"date":"2025-12-31","close":67.79},{"date":"2026-01-01","close":68.92},
    {"date":"2026-12-08","close":172.71},{"date":"2026-12-09","close":181.34}]},
  "NIFTY":{"display":"Nifty 50","points":[
    {"date":"2025-12-31","close":26129.60},{"date":"2026-12-09","close":25963.35}]}},
 "checks":[
  {"symbol":"HFCL","date":"2025-12-31","nse":67.79,"yahoo":67.79},
  {"symbol":"HFCL","date":"2026-01-01","nse":68.92,"yahoo":68.92},
  {"symbol":"HFCL","date":"2026-12-08","nse":172.71,"yahoo":172.71},
  {"symbol":"HFCL","date":"2026-12-09","nse":181.34,"yahoo":181.34},
  {"symbol":"NIFTY","date":"2025-12-31","nse":26129.60,"yahoo":26129.60},
  {"symbol":"NIFTY","date":"2026-12-09","nse":25963.35,"yahoo":25963.35}],
 "figures":{
  "2026_gain_from_1jan":"+163.1% (68.92 -> 181.34; matches the outlets' 163%)",
  "gain_from_2025_last_close":"+167.5% (67.79 -> 181.34)",
  "nifty_same_window":"-0.6% (26129.60 -> 25963.35)",
  "below_52w_high":"35.8% below the 21 Oct 2026 high of 282.25 (181.34/282.25)",
  "swaps_per_lakh":"Rs 1,00,000 at the 1 Jan 2026 close of 68.92 = 1,450 shares -> 145 HCSL shares at 1:10"}}
```

Both price sources were reachable; no source was down. BSE's own daily file was not used (its close on 9 Dec differs from
NSE's, which is why S1's ₹179.79 and S2's ₹181.34 are both "right" — different exchanges; the NSE pair is the one checked
twice).

## Story assets this hands the next stage (not a script yet)

- **The number that decides a holder's money:** 1 share of HCSL for every 10 HFCL shares — the split is arithmetic on the
  record date, the value is whatever the market prices the two halves at after listing.
- **The calendar risk:** the new listing is guided to Q4 FY28, so the 1:10 ticket sits unlisted for a long wait.
- **The drawdown the headline hides:** ₹181.34 is still 35.8% below the ₹282.25 of 21 Oct 2026.
- **Where it is in play today (10 Dec):** up ~2.7% intraday, day high ₹190.40, a rupee under the 5% band.
