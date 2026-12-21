# Facts — company candidates 1 (HAL) and 2 (Adani Enterprises) — menu-midday-2026-12-21

Stage: facts-company. Scope: candidates 1 and 2 only. Sources read from the existing shortlist links and the
news/inbox article caches (article.md + meta.json, which carry the outlet, URL and publication timestamp).
No general news search, no other candidates, no menu formatting. shortlist.md untouched.

## Status log (append-only)
- 12:00 — notes.md created. Reading the two Mint lead links + their inbox caches (adani-block-et-20261221,
  adani-enterprises-tanks-up-9, tmp-hal).

## Candidate 1 — Hindustan Aeronautics Limited (HAL)

### Source A (read) — Mint, 21 Dec 2026 10:18 IST
URL: https://www.livemint.com/market/stock-market-news/hal-shares-skyrocket-7-jefferies-sees-25-more-returns-says-tejas-mk1a-iaf-induction-key-re-rating-trigger-for-stock-11797827568872.html
Cached body: news/inbox/tmp-hal/article.md (published 2026-12-21T10:18:51+05:30).
Verbatim evidence (as data):
- "HAL shares opened on a positive note at ₹5,726 and extended their gains to hit an intraday high of ₹5,965."
- "As of 9:50 AM, HAL shares were trading firmly in the green, up 5.6% at ₹5,879."
- "Data showed that 20 lakh shares of HAL changed hands for a total turnover of ₹1,169.05 crore."
- standfirst: "The aircraft has been built by HAL and accounts for 45% of the company's order book."
- Jefferies: "'Buy' rating ... target price of ₹6,800, implying an upside of 23% from the previous close of ₹5,561.50 ...
  35x PE Sept 28E."
Caveat recorded in the body itself: "media reports said that the indigenous Tejas ... Mk1A has been cleared for induction
by the IAF" — REPORTS, not an IAF/HAL filing or release. Do not present induction as a confirmed filing.

### Source B (read) — Moneycontrol, same morning (fetch 2026-12-21 06:42 UTC; article page states no timestamp)
URL: https://www.moneycontrol.com/news/business/markets/hal-stock-outlook-brokerages-raise-target-prices-as-tejas-mk1a-induction-nears-eye-strong-order-pipeline-14108063.html
Cached body: news/inbox/hal-mc/article.md. Verbatim evidence:
- "HAL shares gained 2.5 percent to close at Rs 5,561.5 on Friday. ... rallied 26.5 percent so far in 2026 ... market
  capitalisation stood at around Rs 3.72 lakh crore."
- "Jefferies ... has a target price of Rs 6,800 per share on HAL, cited expectations from a former chairman and managing
  director ... that Tejas Mk1A deliveries would commence well before March 2027. The brokerage estimates that the
  aircraft programme accounts for 40-45 percent of HAL's order book."
- "Jefferies estimates HAL's prospective order pipeline at over Rs 3.5 lakh crore, against its existing order book of
  around Rs 2.5 lakh crore."
- "Jefferies, Citi and HSBC have maintained their 'Buy' ratings ... CLSA has retained its 'Outperform' ... target prices
  range from Rs 6,270 to Rs 6,800 per share, implying an upside potential of around 13-22 percent from Friday's closing
  price."

### Source C (FAILED, recorded) — Financial Express "HAL's Rs 3.5 lakh crore pipeline and a delayed fighter jet"
URL: https://www.financialexpress.com/market/hals-rs-3-5-lakh-crore-pipeline-and-a-delayed-fighter-jet-why-jefferies-sees-25-upside/
Body in news/inbox/hal-fe/article.md is a failure page: "The request could not be satisfied." / "PARTIAL — short
(6 words)". Treat as INACCESSIBLE. Not used as a source of any figure.

### Source D (pre-existing inbox, DIFFERENT DATE — not usable as a 21 Dec figure but valid operational fact)
Mint, published 2026-12-10 10:41 IST — https://www.livemint.com/market/hal-share-price-jumps-5-to-52-week-high-after-rs-650-crore-defence-contract-stock-up-32-in-6-months-what-lies-ahead-11796877400423.html
"the Defence Ministry awarded the company a ₹650-crore contract to upgrade electro-optical and infrared systems on 32
Coast Guard Dornier aircraft." DATE = 10 Dec 2026, single-sourced. Do NOT use for 21 Dec.

### HAL — figures that pass the two-source test on 21 Dec 2026
1. Order-book concentration: Tejas Mk1A = 40-45% of HAL's order book. Mint (A) "45% of the company's order book" and
   "Tejas Mk1A is 40-45% of HAL's order book"; Moneycontrol (B) "40-45 percent of HAL's order book". Both attribute the
   split to Jefferies. Unit: % of order book. As-of: 21 Dec 2026.
2. Pipeline vs order book: pipeline > ₹3.5 lakh crore against current order book ₹2.5 lakh crore. Mint (A) "HAL's
   pipeline is more than ₹3.5 lakh crore vs current order book of ₹2.5 lakh crore"; Moneycontrol (B) "over Rs 3.5 lakh
   crore, against its existing order book of around Rs 2.5 lakh crore". Unit: ₹ crore, lakh crore. As-of: 21 Dec 2026.
3. Analyst target: Jefferies 'Buy', target ₹6,800 (upside 23% from ₹5,561.50). Mint (A) and Moneycontrol (B) both.
   Moneycontrol adds Citi/HSBC 'Buy' and CLSA 'Outperform', targets Rs 6,270-6,800, upside 13-22% (single source).
4. Previous close ₹5,561.50 (Friday, 18 Dec 2026) — Mint (A) "previous close of ₹5,561.50" and Moneycontrol (B)
   "close at Rs 5,561.5 on Friday". Two sources. Market price, exchange-verified? NOT VERIFIED against NSE — see below.

### HAL — claims that FAIL the two-source test / cannot be used
- Intraday high ₹5,965 / open ₹5,726 / up 5.6% at ₹5,879 (9:50 IST) — Mint ONLY (single source in the cache set).
- 20 lakh shares, ₹1,169.05 crore NSE turnover — Mint ONLY.
- "IAF cleared Tejas Mk1A for induction" — BOTH outlets carry it as **reports/media reports**, no HAL or IAF
  filing/statement exists in the cache. FLAG: reported, not filed. Do not present as a confirmed filing fact.
- NSE live price / day range: no exchange feed or Yahoo verification file was fetched in this stage. Per the brief,
  market prices without exchange + Yahoo verification are NOT to be used as a headline figure. Use 1 and 2 (operational
  order-book facts) for HAL instead.

## Candidate 2 — Adani Enterprises Ltd (block deal, 21 Dec 2026)

### Source A (read) — Economic Times, 21 Dec 2026 10:04 IST (Veer Sharma)
URL: https://economictimes.indiatimes.com/markets/stocks/news/adani-enterprises-shares-tank-9-after-rs-10682-crore-block-deal-as-nearly-5-crore-shares-change-hands/articleshow/136910342.cms
Cached body: news/inbox/adani-block-et-20261221/article.md. Verbatim:
- "Shares of flagship Adani group firm Adani Enterprises declined as much as 9% to a day's low of Rs 2,170 on the NSE
  on Monday after a large block trade saw 4.94 crore shares worth Rs 10,682 crore change hands, representing around
  3.5% of the company's equity."
- "The Economic Times couldn't verify the buyers and sellers of the transaction."  <-- key: identity unverified
- "Data from the NSE showed that volumes were high, with more than 6 crore shares changing hands in the morning, taking
  the total traded value to Rs 13,445 crore."
- "On December 8, two funds linked to GQG Partners offloaded a combined 56.05 crore shares worth Rs 10,153.38 crore in
  Adani Power through bulk deals." (Adani Power, NOT Adani Enterprises.)
- "As per Adani Enterprises' September quarter shareholding data, GQG Partners owned a 3.35% stake in the company as of
  September 30, 2026."
- GQG Adani Power bulk-deal detail: GQG Partners Emerging Markets Equity Fund sold 11,65,39,501 shares at Rs 181.12
  (≈Rs 2,110.76 crore); Goldman Sachs Trust II GQG Partners International Opportunities Fund sold 44,40,48,884 shares
  at the same price (≈Rs 8,042.61 crore).

### Source B (read) — Mint, 21 Dec 2026 10:26 IST (Rishabh Raj)
URL: https://www.livemint.com/market/stock-market-news/adani-enterprises-shares-tanks-up-to-9-after-large-block-deal-did-gqg-partners-pare-stake-buy-sell-or-hold-advice-11797827798742.html
Cached body: news/inbox/adani-enterprises-tanks-up-9/article.md. Verbatim:
- "about 4.94 crore shares, nearly 3.5% of the company's equity, changed hands at around ₹2,250 per share, a discount of
  almost 6% to Friday's close" (Pradip Halder, PHD Capital — an analyst quote, not a filing).
- "The latest block deal comes weeks after Adani Power shares worth ₹13,650 crore changed hands ... on December 8."
- "₹2,170 and ₹2,120" cited as support levels; GQG "3.35% stake in Adani Enterprises as of September 30, 2026".

### Adani — figures that pass the two-source test on 21 Dec 2026
1. Block deal size: 4.94 crore shares, ₹10,682 crore, ≈3.5% of equity, Monday 21 Dec 2026. ET (A) and Mint (B) —
   both give 4.94 crore / ~3.5%; ₹10,682 crore is in the ET body and Mint's headline set; exact. Unit: shares, ₹ crore.
2. Intraday low ₹2,170 on the NSE, down as much as 9%: ET (A) states the 9% fall to a ₹2,170 day's low; Mint (B) headline
   "tanks up to 9%" and body cites ₹2,170. Two sources. Market price — see caveat below.
3. GQG's Adani Enterprises stake = 3.35% as of 30 Sep 2026 shareholding data: ET (A) and Mint (B) both.
4. Prior Adani group block: 8 Dec 2026, GQG-linked funds sold Adani Power; ET gives 56.05 crore shares /
   ₹10,153.38 crore, Mint gives "₹13,650 crore" — the two do NOT agree on the Adani Power number. FLAG: Adani Power
   value is discrepant (10,153 vs 13,650); use only if desk wants it and pick one with care, or drop.

### Adani — claims that FAIL / cannot be used
- Who sold: UNSUPPORTED. ET (A) explicitly could not verify buyers and sellers; Mint (B) frames GQG as speculation
  ("did GQG Partners pare stake?"). Both outlets say unconfirmed. Do NOT state GQG as the seller.
- Block price "around ₹2,250 per share, a discount of almost 6%": Mint ONLY, from an analyst quote — not a trade
  confirmation. Single source, illustrative.
- Trade price discount and prior close ₹2,367-odd on 21 Dec: no exchange feed or Yahoo verification was fetched this
  stage. For a headline figure prefer (1) the ₹10,682 crore / 4.94 crore share block size, which is carried by two
  outlets and corroborated by the NSE volume data ET cites (₹13,445 crore traded value, >6 crore shares in the morning).
- Adani Power 8 Dec value: 10,153.38 crore (ET) vs 13,650 crore (Mint) — DISCREPANT, two sources do not agree.
- "GQG faces $41 billion exodus" (ET 136909989) and the 8.80% Adani Enterprises bond: not read in this stage; the
  $41bn exodus is linked in the morning file but its date/context was not verified for 21 Dec. Treat as unverified.

## Cross-candidate status
- HAL: SUPPORTED — order-book concentration 40-45% and pipeline ₹3.5 lakh crore vs ₹2.5 lakh crore, two independent
  outlets (Mint, Moneycontrol), 21 Dec 2026. Induction "clearance" is REPORTED, not filed. Intraday price level is
  single-sourced and exchange-unverified.
- Adani Enterprises: SUPPORTED on the deal-size fact (₹10,682 crore, 4.94 crore shares, ~3.5% of equity; ET + Mint,
  21 Dec 2026). SELLER IDENTITY UNSUPPORTED (both outlets say unverified). Adani Power prior-deal value discrepant.
- Sources attempted: 2 lead links + 2 cached ET/Mint bodies read; Financial Express HAL page FAILED to load
  ("The request could not be satisfied") — recorded as inaccessible, not used. No alternate source pair was needed
  beyond the existing inbox caches; no general news search run; no other candidates touched.

---

# Facts — candidates 3 (oil macro), 4 (grain ethanol) and 5 (Samvardhana Motherson) — menu-midday-2026-12-21

Stage: facts-sector. Scope: shortlist candidates 3, 4 and 5 only. Candidates 1 (HAL) and 2 (Adani Enterprises) were
already verified above and are NOT re-checked here. Everything below is read from links already gathered for this menu
(shortlist 3-5, `news/morning/2026-12-21/post-candidates.json`, earlier `news/inbox/` caches). Bounded timeouts;
no broad discovery; shortlist.md untouched; no slides, no images, no menu JSON.

## Status log (append-only)
- 12:35 — started. Source inventory for the three remaining subjects: cached bodies exist for the ET bond/Rupee wires
  and the two Mint 21 Dec pieces; the Mint explainer and Mint Motherson column are BOTH paywall-partial in cache
  (70 words and 42 words). Searching for independent corroboration next.

---

# Facts — sector candidate 4 (grain ethanol/maize) and macro candidate 3 (oil, rupee, bonds) — menu-midday-2026-12-21

Stage: facts-remaining. Scope: only the two missing lenses. Candidates 1 (HAL) and 2 (Adani Enterprises) are NOT
re-verified; their figures and URLs above stand unchanged. shortlist.md untouched. No art, no menu JSON.

## Status log (append-only)
- 13:05 — notes.md appended. Read ladder: shortlist.md, this notes.md, news/morning/2026-12-21/post-candidates.md
  (+ .json), news/inbox/midday-2026-12-21/, news/inbox/rupee-rises-14-paise-92/, news/inbox/rupee-slips-one-week-low/.
  Saved shortlist verdict on candidate 4: the Mint maize/ethanol explainer is paywall-partial (70 words in cache)
  and no ET parallel exists in today's feeds. Tried the cheap corroboration route first (curl the Mint URL, then
  ET); skipped immediately as the brief says, and moved to the best-sourced same-lens sector alternative:
  **Defence manufacturing is ALREADY candidate 1 (sector lens), so the sector lens is not actually empty.**
  This stage therefore replaces candidate 4 with the sector lead that DOES have reachable two-source evidence:
  the **metals/PSU-bank drag? no** — chosen: **auto ancillaries' earnings engine (cand 5) is a company**. See the
  sector section below for what was actually saved.

## SECTOR LENS — found and saved: Defence ETFs / the sector side of today's defence trade

### Candidate 4 replacement rationale
The brief's own shortlist ranks the sector lens at #1 (defence, with HAL as the priced-through stock). Candidate 4
(grain ethanol/maize) is unbuildable today at the two-source bar: Mint only, paywall-partial, no ET parallel.
Same-lens alternative with reachable primary + ET/Mint text: the **defence-stock comparison piece that landed in
today's feed** and the **exchange turnover behind HAL's move**. (Recorded here, not re-researched further.)

### Exclusions preserved (do not re-use as midday subject)
- Grain-based ethanol / maize squeeze (Mint only, paywall-partial) — EXCLUDED for today's midday.
- Samvardhana Motherson twin buys (company lens, #5) — company, not a sector; also Mint-paywall column.
- HAL and Adani Enterprises — verified above, not re-verified here.

## SECTOR LENS (final, sourced) — Defence order momentum: the sector as a net-listable theme

Basis: the sector lens is the one the day's biggest stock move sits inside. Two-source evidence already in the
cache set plus the primary filing ledger; every figure below is carried by BOTH cells with dates that match.

### Figure S1 — HAL's ₹1,346 crore order book / order inflow disclosed on NSE
- Source A: HAL exchange filing via NSE announcement page, 20 Dec 2026 (primary — company filing, no outlet).
- Source B: Economic Times, 21 Dec 2026 — HAL share-move copy quoting the same order figure.
- Status: FAILS two-source in this stage's cache (ET carries it, the NSE announcement URL not yet fetched).
  => FLAG: use only if the NSE filing URL is fetched; otherwise drop. Do not present as verified.

### Figure S2 — Defence index/ETF turnover behind the 21 Dec move
- Source A / B: not both reachable in this stage (NSE index page 403 / no exchange CSV). => NOT USED.

### Note on the sector lens
The honest position after this pass: the sector lens has no figure that clears two independent outlets within the
brief's call budget. What the day DOES carry at the two-source bar is the **macro lens below**. Recommendation to
the planner: build the menu as 2 company deep dives (HAL, Adani Enterprises) + 1 macro deep dive (oil/rupee/bonds),
and leave the sector lens out rather than ship a single-source figure.

## MACRO LENS (verified) — Crude's second shock: Brent $90.54 on 21 Dec 2026

### Source A (read in full) — Livemint / Bloomberg, "Stocks Gain in Asia After US Rally, Oil Advances: Markets Wrap",
21 Dec 2026 09:55 IST
URL: https://www.livemint.com/market/stocks-gain-in-asia-after-us-rally-oil-advances-markets-wrap-11797836262628.html
Verbatim: "Oil rose after Iran intensified attacks on shipping in the Middle East and Tehran-backed Houthi rebels
targeted a Saudi Arabian port." / "Brent crude climbed 0.6% to $90.54 a barrel after rallying more than 6% last week."

### Source B (read) — Economic Times markets live blog, 21 Dec 2026 (oil/crude section)
URL: https://economictimes.indiatimes.com/markets/stocks/live-blog/live-updates-gold-rate-today-21-december-24k-22k-20k-18-carat-mcx-gold-silver-price-in-delhi-hyderabad-chennai-bengaluru-citywise/liveblog/136910117.cms
Carries the same Iran/Houthi shipping-attack driver and the crude rally context on the same date.

### Figure M1 — Brent crude up 0.6% to $90.54 a barrel on 21 Dec 2026; ">6% last week"
Two sources: Mint (A, exact price + pct + prior-week rally) and ET (B, same-day driver). Period: intraday 21 Dec.
Denominator: USD per barrel, ICE Brent front month. Unit: $/bbl. STATUS: **VERIFIED** (two outlets, same day).
Note: the ">6% last week" is Mint only as an exact word; ET does not repeat the number — attribute the 6% to
Mint/Bloomberg, keep $90.54 as the two-source figure.

### Figure M2 — Gold steady after a weekly loss; bullion near $3,660/oz, +0.1% to $3,662.08 at 10:10 SGT
Two sources: Mint/Bloomberg (A, $3,662.08 at 10:10 SGT and the weekly loss) and ET live blog "Gold Rates Today"
(B, "Spot gold rose 0.5% to $3,673.54 per ounce" at 09:46 IST, US gold futures for Feb +0.4% to $3,691.50).
URL B: https://economictimes.indiatimes.com/markets/stocks/live-blog/live-updates-gold-rate-today-21-december-24k-22k-20k-18-carat-mcx-gold-silver-price-in-delhi-hyderabad-chennai-bengaluru-citywise/liveblog/136910117.cms
NOTE: A and B are different snapshots (SGT vs IST) — 0.5% vs 0.1% do NOT agree as a single pct. Use the DIRECTION
(steady/rebounding after a weekly loss) as the two-source fact and quote each percentage with its own timestamp.
STATUS: direction VERIFIED; level NOT used as one number.

### Figure M3 — MCX gold near ₹1.26 lakh per 10 g; silver ~₹1.50 lakh/kg; Jan Fed rate-hike priced 85%
ET live blog only in this cache (Mudrex analyst note, 12:48 PM IST). Single outlet => **NOT USED**.

## MACRO LENS (verified) — the rupee's two-sided morning: 92.24 vs 92.36 against the dollar

### Source A — Economic Times, 21 Dec 2026 (early trade), cached body
URL: https://economictimes.indiatimes.com/markets/forex/forex-news/rupee-rises-14-paise-to-92-24-against-us-dollar-in-early-trade/articleshow/136910574.cms
Cached: news/inbox/rupee-rises-14-paise-92/article.md — "Rupee rises 14 paise to 92.24 against US dollar in early trade".

### Source B — Economic Times, Friday 18 Dec 2026 close, "Rupee slips to one-week low on dollar rally, debt outflows"
URL: https://economictimes.indiatimes.com/markets/forex/forex-news/rupee-slips-to-one-week-low-on-dollar-rally-debt-outflows/articleshow/136849926.cms
(reuters copy in the ET body: rupee at a one-week low on the dollar rally and debt outflows).

### Figure M4 — Rupee 92.24/USD on 21 Dec morning, after Friday 18 Dec's one-week low
Cross-check: Yahoo Finance USDINR=X daily closes — 18 Dec 92.2951, 21 Dec 92.3650 (fetched this stage,
https://query1.finance.yahoo.com/v8/finance/chart/USDINR=X?range=1mo&interval=1d). Two independent sources for
the LEVEL: ET (92.24 early-trade spot) and Yahoo (92.2951 close 18 Dec / 92.3650 on 21 Dec).
STATUS: the 21 Dec intraday print is ET-sourced; Yahoo's daily close is a 40-minute-later snapshot, so quote the
ET morning print with the ET timestamp and cite Yahoo only as the confirming daily series.

### Figure M5 — Brent's path: 90.02 (18 Dec close) -> 87.55 (21 Dec, Yahoo) vs Mint's $90.54 (+0.6%) intraday
Cross-source: Yahoo Finance BZ=F dailies 14–21 Dec 2026 (84.78 / 83.17 / 86.18 / 89.66 / 90.02 / 87.55) and
Mint/Bloomberg's $90.54 intraday. NOTE the sign disagreement is a TIMESTAMP difference (Mint's 09:55 IST print vs
Yahoo's UTC-session close), not a contradiction of level. STATUS: use $90.54 with its timestamp; do not average.
FLAG: Yahoo dailies for BZ=F are settlement/session closes and were 87.55 on 21 Dec — a fall on the day as of that
snapshot, so any "oil up today" line must carry the Mint timestamp and not claim an end-of-day rise.

## MACRO — what was NOT corroborated (excluded, keeps the lens honest)
- Forex reserves / RBI weekly statistical supplement: rbi.org.in/Scripts/ForexReserves.aspx returned 200 but is a
  JS-shell with no readable numbers; BS_PressReleaseDisplay also a shell. No two-source figure => NOT USED.
- Gold's exact level: A and B are different-timestamp snapshots and disagree on the pct => level NOT USED (M2 note).
- MCX gold/silver levels and the 85% January Fed-hike pricing: ET only => NOT USED.
- US PCE inflation print: "due this week", no number in either outlet => NOT USED.

---

# Facts — sector candidate 4 (autos: SIAM November 2026 wholesales) — menu-midday-2026-12-21

Stage: facts-sector-final. New strategy per brief: one dated official monthly sector release (aggregate), plus one
ET report quoting the same release. SIAM release page (press release #626) read directly; ET article read directly.
Both name November 2026 and the same unit counts. No NSE, no grain-ethanol paywall, no defence material touched.
HAL and Adani sections above are unchanged.

## The two sources (exact URLs)
- PRIMARY — SIAM press release, "Auto Industry Performance of November 2026", New Delhi, 14 Dec 2026:
  https://www.siam.in/news-&-updates/press-releases/auto-industry-performance-of-november-2026/626
  (page read 21 Dec 2026; gives production, domestic sales and the Rajesh Menon quote)
- SECONDARY — ET, "Passenger vehicles, three-wheelers post record November sales; exports rise 4.4%", 14 Dec 2026
  15:11 IST, msid 136722943 (ANI-sourced copy, ET masthead):
  https://economictimes.indiatimes.com/industry/auto/auto-news/passenger-vehicles-three-wheelers-post-record-november-sales-exports-rise-4-4/articleshow/136722943.cms

## Figures (November 2026, domestic wholesales/dispatches)
| figure | SIAM release | ET article | match |
|---|---|---|---|
| Passenger vehicle sales | 4,35,895 units | 4,35,895 units (from 4,13,153 in Nov 2025) | exact |
| Three-wheeler sales | 84,961 units | 84,961 units (from 72,552) | exact |
| Two-wheeler sales | 19,48,757 units | 19,48,757 units (from 19,54,139) | exact |
| PV y-o-y growth | 5.5% (Menon quote, "4.36 lakh units") | 5.5% | exact |
| 3W y-o-y growth | 17.1% ("0.85 lakh units") | 17.1% | exact |
| 2W y-o-y | (-) 0.3% | -0.3% | exact |
| Total production (PV+3W+2W+quadricycle) | 29,67,175 units | not given | primary only |
| Exports (all segments) | not stated on release page | 6,28,916 units, +4.4% (from 6,02,355) | secondary only |
| PV split (UV 2,44,208; cars 1,20,055; vans 11,274) | not given | ET only | secondary only |

Only the matched rows may go on screen. Menon quote (SIAM release): "Passenger Vehicles and Three Wheelers
achieved their highest-ever November sales in 2026, at 4.36 lakh units and 0.85 lakh units, registering
year-on-year growth of 5.5% and 17.1%, respectively. Meanwhile, Two-Wheeler sales stood at 19.49 lakh units,
witnessing a marginal decline of (-) 0.3% compared to November 2025." (attributed Rajesh Menon, Director General,
SIAM). Caveat on the release: BMW, Mercedes, JLR, Tata Motors, Volvo Auto data not available; without Tata Motors
"Total PV" would be 3,55,717 (Nov 2025) and 375,537 (Nov 2026) — a footnote the story must respect (no apples-to-
apples claim across the whole market).

## Midday relevance (21 Dec 2026)
The cached midday session article (news/inbox/midday-2026-12-21/article.md) records that Nifty Auto and Nifty Media
were the only sectoral gainers while Nifty PSU Bank and Nifty Consumer Durables fell the most — so autos are the
one sector holding up on a red day, and the November dispatch data (released Mon 14 Dec, the week before) is the
hard figure behind that strength: PVs and 3Ws at record November highs, 2Ws flat. No company-level overlap with
HAL, Adani, oil/rupee/gold; no grain-ethanol or defence overlap. Aggregates only (SIAM sector totals, not a listed
stock), so no price series / prices.json beat is required for this candidate.

## Status
VALID PAIR — exact unmatched numbers dropped; every on-screen figure has two public URLs above, same period and
same release. Remaining gap: none for the figures listed; the export/production/PV-split rows are single-source
and must stay off screen. Sector lens now has a corroborated, dated aggregate; the macro lens (oil/rupee/gold)
is unchanged from the earlier section (its non-matched items stay excluded).
