# postmarket-2026-12-10 — figures and their two sources

Session: Thursday 10 December 2026, close 15:30 IST. Written ~16:05 IST.

## Why NSE is not the first column today

NSE's published close files for 2026-12-10 were **not yet up** when these picks were written:
`ind_close_all_10122026.csv` → HTTP 404, and no `sec_bhavdata_full` for the session
(the 2026-12-09 file exists, so the pattern/URL is right). `nseindia.com/api/allIndices` → HTTP 403,
`niftyindices.com` historical API → no data. So the price beat uses **Yahoo Finance prints cross-checked
against the two published closing reports (ET and Livemint)**, as the brief allows. Recorded here, per file.

## Index checks

| symbol | date | NSE file | Yahoo print | published second source | used |
|---|---|---|---|---|---|
| ^NSEI (Nifty 50) | 2026-12-10 | not published (404) | 25,719.45 (−243.90, −0.94%) | ET closing bell: "Nifty 25,719.45 −243.9"; "Nifty lost 244 points to end below 25,750" | 25,719.45 / −0.94% |
| ^BSESN (Sensex) | 2026-12-10 | not published (404) | 83,968.29 (stale — see note) | ET closing bell: "Sensex declines 673 pts to end the session at 83,840" (headline: 694 pts) | 83,840 / −673 / −0.80% |
| ^NSEBANK (Nifty Bank) | 2026-12-10 | not published (404) | 63,869.55, prev 64,295.95, −0.66% | **none captured** (ET closing bell gave no Bank Nifty print) | 63,869.55 / −0.66% — one source, flag for artwork |
| ^INDIAVIX | 2026-12-10 | not published (404) | 14.52, prev 14.45, +0.48% | ET intraday only ("India VIX eases 2%" at 12:38) — contradicts the close | kept OFF screen; level is Yahoo-only |

**Sensex note.** Yahoo's own 10 Dec ^BSESN print (83,968.29) does not reconcile with either published
figure: ET's 673-point fall implies 83,839.45 from Wed's 84,512.45 (= 83,840) and a 694-point fall implies
83,818. Exact arithmetic favours ET (84,512.45 − 673 = 83,839.45 ≈ 83,840) and the Nifty's −0.94% is
identical on both feeds, so the picks use **83,840 / −0.80% from ET** with Yahoo's 84,512.45 previous close.
If NSE's file turns up before artwork, take 83,839.45 and keep the −0.80%.

## Sector indices (Nifty industry indices, 2026-12-10 close)

Computed from Yahoo sector-index prints (prev close → close); NSE's official sector closes were unpublished.

| index | 09 Dec | 10 Dec | change | second source |
|---|---|---|---|---|
| ^CNXIT (Nifty IT) | 35,143.75 | 34,495.10 | −1.85% (worst) | ET live blog: IT stocks down as much as 4%, Mphasis / Coforge / Oracle Financial among top losers; ET closing headline names tech as a drag |
| ^CNXMETAL (Nifty Metal) | 11,938.50 | 11,744.85 | −1.62% | ET: JSW Steel −4%, SAIL a top loser through the day |
| ^CNXREALTY | 942.05 | 936.00 | −0.64% | — (not used on screen) |
| ^CNXENERGY | 36,945.00 | 36,734.00 | −0.57% | — (not used on screen) |
| ^CNXPSUBANK | 9,798.65 | 9,790.10 | −0.09% | — |
| ^CNXAUTO (Nifty Auto) | 28,259.00 | 28,235.90 | −0.08% (best) | — |
| ^CNXPHARMA | 30,392.10 | 30,259.00 | −0.44% | — |

Sector figures are Yahoo-only percentages, corroborated in words (not numbers) by ET. Flag for the critic:
if a numeric sector second source is required, wait for NSE's `ind_close_all` file and recompute.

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
- **Reliance Industries / JSW Steel**: each fell about 4% (ET closing headline); Yahoo RELIANCE.NS and JSWSTEEL.NS
  print smaller falls on their own series (Yahoo's Indian single-stock closes were lagging intraday on 10 Dec),
  so the picks say "about 4%" attributed to ET's closing report, not a precise Yahoo percentage.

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
- **FII/DII provisional**: NSE's 10 Dec provisional flows were not published at write time (`/api/fiidiiTradeReact`
  unreachable). No flow number is claimed on screen; the story is told through the rupee, the Fed and the sector
  moves. The latest two-sourced flow print remains 9 December — for the desk's morning pull.

## Rule checks for the planner

- Story names no outlet on screen; no buy/sell call anywhere; every figure above carries two sources or is
  explicitly flagged single-source (Bank Nifty %, VIX level, 10-year yield).
- Picks map to the 8 slides: cover verdict → pick 1 · close → pick 1 · why it moved → pick 1 `why` ·
  sectors → pick 2 · stock story → pick 3 · stocks in the news → pick 4 · flows/world/tomorrow → pick 5 ·
  solo follow → pick 5 `why` (the 25,700 line).
