# market-rally-nov25: facts (storyteller, 2026-11-25, written after the 15:30 IST close)

Story: `news/inbox/market-rally-nov25` (meta.json + 01–09.png). Day-end post: why the Indian market rose on Wed 25 Nov 2026.
Never name or show the news sources (T36): the two articles behind 01–09 stay off slides, caption, receipt and props. The
article URLs were not found by search (not indexed at writing), so the screenshots count as source 1 only where a second,
independent source agrees. Market data: NSE archive CSVs, Yahoo Finance v8 chart API, investing.com; closing report: Business Standard.


## Structure
HOOK: AI money got scared. Sensex jumped 1,502.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (double-down): Monday's fall, undone in a day: the Nifty closed up 1.85% at 25,819.25.
REHOOK 0: Five forces did it. The biggest wasn't in India.
BODY 1 — insight: one bank pulls the whole index: HDFC Bank is 9.95% of the Nifty 50, and it rose over 3% today.
BODY 2 — insight: money fled the AI stocks abroad (Nvidia −6%, Micron −11%, Kospi −6%), and traders now call India the anti-AI trade.
REHOOK 1: But who carried the money in?
BODY 3 — insight: foreign investors bought a record ₹99,158 crore from 1 to 17 November, $13 billion over 14 straight sessions; oil fell 24.5% since 30 Oct, which helps the rupee.
REHOOK 2: So is this rally safe?
CLOSING: India didn't change today. AI money got nervous. The catch: Nvidia jumped 31.5% the day Huang came back. Watch Nvidia, not just the Nifty.
CTA: Spot the risk before the price does. Follow Rupee Mechanics for foresights on the stories that matter.

## Brief
- LENS: "India, the anti-AI trade." Follow one foreign dollar: it runs from Nvidia and Seoul's chip stocks, lands in India's big
  banks (HDFC Bank is 9.95% of the Nifty), and cheaper oil plus a firmer rupee make the landing soft. The risk is the same switch
  flipping back: Huang is back at Nvidia, and that stock jumped 31% in a day.
- STAKE (one line): If you own a Nifty fund, you made 1.85% today and 12% since 30 October, and that climb rides on record foreign
  buying that came partly because AI stocks looked scary. That money can turn around as fast as Nvidia does.
- LAST LINE: India didn't change today. AI money got nervous. Watch Nvidia, not just the Nifty.
- (angle candidate: thriller / follow the money. The ledger's last two entries used contrast, so contrast is in cooldown.)

## Facts: the headline close (on screen)
| figure | value | source 1 | source 2 |
|---|---|---|---|
| Nifty 50 close, Wed 25 Nov | **25,819.25, +469.60 pts, +1.85%** | Yahoo ^NSEI final (15:31 IST) 25,819.25 | Business Standard closing report: "up 469.60 points or 1.85 per cent at 25,819.25". NSE `ind_close_all_25112026.csv` not yet published (404 at 15:45 IST); add it to `prices.json` checks when it lands |
| Sensex close, Wed 25 Nov | **83,938.28, +1,502.29 pts, +1.82%** | Yahoo ^BSESN final 1-min bar 83,938.28 | Business Standard: "settled 1,502.29 points or 1.82 per cent higher at 83,938.28". bseindia.com refuses automated fetches (403) |
| Previous close, Mon 23 Nov | Nifty 25,349.65 (−1.75%) · Sensex 82,435.99 (−1.77%) | NSE ind_close_all 23 Nov (Nifty) | Yahoo (both) |
| The article's "+1,400 / above 25,700 / above 83,800" | were 2:25 pm intraday levels. The close is higher: use the close | | |
| Nifty day high | 25,951.65 | Yahoo | article 01–02 ("25,951") |
| Sensex intraday high | Yahoo 84,498.21 vs article 84,468 | **single source each, disagree — do not ship** | |
| Monday's fall | Nifty −1.75%, Sensex −1.77% ("nearly 2%") | NSE (Nifty) | Yahoo |
| Tuesday holiday | 24 Nov, Guru Nanak Jayanti (Prakash Gurpurb) | NSE: no index file for 24 Nov (404) | Angel One + Kotak Neo November holiday lists |
| Nifty since 30 Oct | 23,053.10 → 25,819.25 = +12.0% | NSE 30 Oct + Yahoo 25 Nov | Yahoo 30 Oct (identical) |

## Facts: the five reasons
| # | figure (on screen) | value | source 1 | source 2 / status |
|---|---|---|---|---|
| 1 | HDFC Bank weight in Nifty 50 | 9.95% (factsheet dated 30 Oct 2026); ICICI Bank 9.39%, Reliance 7.30% | [NSE Indices factsheet](https://www.niftyindices.com/Factsheet/ind_nifty50.pdf) | article ("9.9%") ✓ |
| 1 | HDFC Bank today | ₹817.80 → ₹846.20 = +3.47% | Yahoo HDFCBANK.NS | article: "more than 3%" ✓ (NSE bhavcopy for 25 Nov pending; add it before exact % ships) |
| 1 | Market-cap weighting | Nifty is free-float market-cap weighted | NSE Indices factsheet (methodology) | article ✓ |
| 1 | "HDFC Bank ≈ 1 in 5 of today's Nifty points" | ≈ 88 of 470 pts (9.95% × 3.47% × 25,349.65); the weight is older than today | **our estimate — do not ship as fact** (weight drifted since 30 Oct) | |
| 1 | Other big gainers at close | ICICI Bank +3.44%, IndiGo +3.57%, Bajaj Finance +3.27%, Infosys +2.41%, Axis +2.12%, HUL +6.08% | Yahoo only | **single source — do not ship** until NSE bhavcopy. The article's 2:25 pm "laggards" list is stale: by the close M&M, Titan, Power Grid and Sun Pharma ended UP; only Tata Steel fell (−2.27%) |
| 1 | Nifty FMCG +3.8% | | Business Standard closing headline | **single source — do not ship** |
| 2 | Nasdaq, Tue 24 Nov | −1.47% (24,089.56 → 23,733.54) → "1.5%" | Yahoo ^IXIC | article ✓ |
| 2 | Nvidia, Tue 24 Nov | −5.86% ($165.05 → $155.38) → "6%" | Yahoo NVDA | article ✓ |
| 2 | AMD / Micron, Tue 24 Nov | AMD −8.86%, Micron −11.0% → "up to 11%" | Yahoo AMD, MU | article ✓ |
| 2 | Kospi, Wed 25 Nov | −6.16% (5,006.03 → 4,697.51) | Yahoo ^KS11 | article ✓ |
| 2 | Samsung / SK Hynix, Wed 25 Nov | −9.87% / −11.05% (article: "9% each") | Yahoo 005930.KS, 000660.KS | article ✓ (use "about 10%" or "9%+", not "9% each") |
| 2 | "India as the anti-AI trade" | framing, attributed to the article's analysis; Nomura cites "weakness in the AI trade" | article (ET) | Business Today 19 Nov: Taiwan, Korea saw big foreign outflows while India led EM inflows ✓ |
| 3 | FII November buying is a record | ₹99,158 cr by 17 Nov beat Nov 2020's ₹70,896 cr (NSDL + exchange data) | [Angel One, 18 Nov](https://www.angelone.in/news/market-updates/fpis-pump-record-99-158-crore-into-indian-equities-in-november-2026) | article ("record") ✓ |
| 3 | $13.2 bn November so far (NSDL) | | article only (NSDL site unreachable: empty reply) | **single source — do not ship** |
| 3 | $13 bn in 14 sessions, 2–20 Nov, reversing $6.3 bn Sep–Oct outflow (JM Financial) | | Mint screenshot 05 | Business Today 19 Nov: "over $13 billion … 14 consecutive trading sessions" ✓ for $13 bn / 14 sessions. **$6.3 bn Sep–Oct: single source — do not ship** |
| 3 | Month-to-date FII net (exchange data, to 23 Nov) | +₹1,17,622 cr in 16 sessions | [Tapetide](https://tapetide.com/insight/reports/fii-dii-flows/2026-11) | single source for this exact total — use "over ₹1 lakh crore" (BT 19 Nov: ₹1,01,640.72 cr) ✓ |
| 3 | Monday 23 Nov FII net buy | ₹5,672.99 cr → "₹5,673 cr" | Tapetide (NSE/BSE/MSEI provisional) | article ✓ |
| 3 | FII sector split, 1st half Nov (JM Financial, to 15 Nov) | BFSI $4,576 mn = 51.1%; telecom $804 mn; autos $802 mn; services $692 mn; IT $539 mn; FMCG $323 mn; oil & gas $216 mn; 14 of 16 sectors net buying; capital goods −$401 mn, chemicals −$39 mn | Mint screenshots 06–09 | **single source — do not ship** (JM note not indexed) |
| 3 | Nifty 50 Q2 earnings +27% (V K Vijayakumar, Geojit) | quote | article only | **single source — do not ship** (27% found only as an October pre-season MOSL *estimate*). Two-sourced alternative: Nifty 500 Q2 FY27 net profit +29% YoY ([HDFC MF, 17 Nov](https://www.hdfcfund.com/learn/deep-dives/tuesday-talking-point/q2-fy27-earnings-profit-growth-continues-pick-and-broaden), Kotak IE/Capitaline) — still one source; don't ship |
| 3 | 40 of 50 Nifty cos grew profit, 27 grew >20% (JM Financial) | | Mint only | **single source — do not ship** |
| 4 | Rupee opened 17 paise stronger at 92.74 vs Monday's 92.91 | | article only | **single source — do not ship the paise.** Direction two-sourced: Yahoo INR=X 92.92 (24 Nov) → ~92.30 today; BT 19 Nov 93.33 → firmer all week ✓ ("the rupee is getting stronger") |
| 5 | Brent end-Oct → now | $117.64 (30 Oct) → $95.84 (13 Nov) → $88.78 (24 Nov settle) = −24.5% ("about 25%"); live ~$88 at writing | investing.com front-month | Yahoo per-contract closes, identical on every date (prices.json) ✓ |
| 5 | Strait of Hormuz tanker attacks; Iran war "nearly nine months" | context | article | Mint 05 (JM: "seek an end to the Iran war") — two outlets, no figure; OK as context words only |
| 5 | WTI Jan $80.78, Brent "$90 −1.4%" | intraday | article only | **do not ship** (live quotes; Yahoo WTI 81.85 at 15:00 IST) |

## Facts: the risk
| figure | value | source 1 | source 2 |
|---|---|---|---|
| Huang reinstated as Nvidia CEO, Mon 23 Nov | board vote, effective immediately | [Nvidia 8-K (SEC)](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000090/nvda-20261122.htm) · [TechCrunch](https://techcrunch.com/2026/11/23/nvidia-reverses-course-and-brings-jensen-huang-back-as-ceo/) | [Axios](https://www.axios.com/2026/11/23/nvidia-board-jensen-huang-as-ceo) · [NBC](https://www.nbcnews.com/tech/tech-news/nvidia-reinstates-jensen-huang-rcna610864) · [CNBC 24 Nov](https://www.cnbc.com/2026/11/24/nvidia-jensen-huang-ceo-return.html) ✓ |
| Nvidia "rallied more than 30%" | Fri 20 Nov $125.53 → Mon 23 Nov $165.05 = +31.5% | Yahoo NVDA | Mint 09 ("more than 30%") ✓ |
| He had resigned 12 Nov | | Nvidia 8-K (12 Nov) via finviz | StockTitan ✓ |
| Fed December hike odds | article 96.4% for 25 bp (CME FedWatch) | article | [Trading Economics, 17 Nov](https://tradingeconomics.com/united-states/implied-rates/news/602003): ">90%" ✓ for "markets price a December hike at over 90%". **96.4% exact: single source — do not ship** |
| US midterms (Democrats' win) → pressure to end Iran war | context | Mint 05/09 (JM Financial) | single source — context only, no slide |

## prices.json (`studio/carousels/market-rally-nov25/prices.json`)
- `NIFTY50`: 17 closes, 30 Oct → 25 Nov. NSE CSV and Yahoo agree to the paisa on all 16 NSE dates; 25 Nov = Yahoo + Business Standard (NSE pending). Holidays 10 Nov and 24 Nov. splitDate 23 Nov (Monday's fall, then today).
- `BRENT`: 18 front-month settles, 30 Oct → 24 Nov, investing.com = Yahoo per-contract on every date. Roll: Dec-26 contract (30 Oct) → Jan-27 (2–16 Nov) → Feb-27 (from 17 Nov). Yahoo's `BZ=F` stayed on Jan-27 after 17 Nov ($91.40 on 24 Nov): don't mix it in.
- No corporate actions (indices / commodity).

## Assets
- None fetched. An HDFC Bank mark could anchor reason 1 (`python3 engine/assets.py market-rally-nov25 --logo "HDFC Bank"`), but it isn't needed for the facts. That's the director's or poster-artist's call.

## Assumptions and single-source items
- "Money left AI and came to India" is the article's causal framing, backed by the flow numbers above (record FII month, Korea/Taiwan outflows). It is an interpretation, not a measured flow from Nvidia to HDFC Bank.
- The Sensex and Nifty closes are two-sourced (Yahoo + Business Standard). The NSE official file for 25 Nov wasn't out at writing.
- Stock-level closes for 25 Nov are Yahoo-only until the NSE bhavcopy is out.
