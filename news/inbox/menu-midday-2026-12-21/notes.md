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
