# Midday deep dive 2026-12-19 — Vedanta Aluminium Metal: FTSE Russell inclusion vs a 33% fall in 2026

Internal notes. Never print the news outlet name on a slide. Saturday, market closed: figures are Friday 18 Dec 2026 last close.
Lens: index mechanics (passive buying), not a call. No buy/sell lines.

## Structure

HOOK: Vedanta Aluminium fell 33%. Index funds must still buy.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (contrast): A 33% fall in 2026, yet an estimated $320 million of index-fund buying.
BODY 1 — insight: Index funds copy an index by weight; a fall in price does not change the order.
REHOOK 1: Nuvama's $320 million is an estimate, not a disclosed number.
BODY 2 — insight: The buy is a fixed weight, so a lower price buys more shares.
REHOOK 2: The stock sits 35% below its June high.
BODY 3 — insight: The board meets 22 December on a buyback; no terms disclosed.
CLOSING: Index funds buy by weight. That is not a view on price.
CTA: Follow The Rupee Magazine for the next index night, before the bell.

## Prices (both recorded, 18 Dec 2026)

| series | 18 Dec close | source 1 | source 2 |
|---|---|---|---|
| Vedanta Aluminium Metal (NSE: VAML) | ₹349.15 | Yahoo Finance VAML.NS (1d chart, last bar 2026-12-18) | Mint article: BSE close ₹349.80 (−4.19%) |
| Nifty 50 (^NSEI) | 25,728.55 | Yahoo Finance ^NSEI (1d chart) | NSE index close as quoted in press; yahoo meta regularMarketPrice 25,728.55 |
| 52-week high (NSE) | 537.00 | Yahoo meta fiftyTwoWeekHigh | Mint: ₹538 intraday high (Jun 2026) |
| 52-week low (NSE) | 334.00 | Yahoo meta fiftyTwoWeekLow | Mint: ₹334.20 intraday low (Oct 2026) |
| 2026 low close (NSE) | ₹344.35 (23 Oct 2026) | Yahoo VAML.NS daily closes | Mint article: "near 52-week low" |
| listing-day close 15 Jun 2026 | ₹495.90 | Yahoo VAML.NS first bar | India TV / Goodreturns listing-day reports (RSS headline) |

Notes: Yahoo VAML.BO is stale (last 2026-12-17, 365.10) — not used. NSE API/feed returned 403 (Access Denied); BSE API 403.
2026 fall: 349.15 / 495.90 − 1 = −29.6% from listing close; the −33% is against the 31 Dec 2025 reference/listing price → per Mint
"down ~33% in 2026" (YTD −33%, −6% 1w, −7% 1m, −16% 3m). ET headline says "down 30% in 2026". Use "~33% in 2026" only as the
article's figure, cited to both Mint and ET headline.
Yahoo chart API URL: https://query1.finance.yahoo.com/v8/finance/chart/VAML.NS?period1=1776200000&period2=1798000000&interval=1d
and https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI?range=5d&interval=1d

## F rows — figures with two sources

| key | figure | source 1 | source 2 |
|---|---|---|---|
| `fall_33` | down ~33% in 2026 (stock at ₹349.80 BSE close, −4.19% Fri) | Mint, midday-2026-12-19 article.md (inbox) | ET headline via Google News RSS: "Vedanta Aluminium likely to see $320 million inflows as stock joins FTSE global index; stock down 30% in 2026" |
| `passive_320` | ~$320 million estimated passive buying (Nuvama est.), into FTSE inclusion | Mint article.md: "~$320M passive buying est. (Nuvama)" | BusinessLine headline via Google News RSS: "Vedanta Aluminium joins FTSE index; Nuvama sees $320 million inflow"; ET headline (same $320M); Moneycontrol headline "$320 million FTSE inflows"; Nuvama note reported in all three (bodies 403/404) |
| `listing_jun15` | listed 15 Jun 2026 after four-way demerger (Vedanta Aluminium, Vedanta Power, Vedanta Oil & Gas, Vedanta Iron & Steel) | Yahoo VAML.NS first bar 2026-06-15 close 495.90 | India TV headline via Google News RSS: "Vedanta Demerger: Vedanta Aluminium shares list at Rs 527 apiece"; Goodreturns "Vedanta Demerger (15-06-2026)"; Zee Business "1-to-5 split listing" |
| `buyback_dec22` | Board meets 22 Dec 2026 to consider a share buyback; exchange filing 17 Dec; under Companies Act 2013 and SEBI Buy-back Regulations 2018; no price/size/method/record date disclosed; trading window closed | Mint article.md (Dec 17 filing, Dec 22 board, no terms disclosed) | ET headline "Vedanta Aluminium to consider share buyback on Dec 22, gains 3%"; Upstox headline "Board to consider share repurchase proposal on December 22"; CNBC TV18 "20 lakh retail shareholders need to know"; scanx.trade; Univest; Moneycontrol (headlines via Google News RSS) |
| `ftse_inclusion` | FTSE Russell global index inclusion — estimated inflow ~$320M; effective date NOT confirmed by a primary notice | Mint article.md (FTSE inclusion, $320M est.) | ET headline "joins FTSE global index"; BusinessLine headline "joins FTSE index". FTSE Russell annual index review announcement page fetched (HTTP 200) — no Vedanta line extracted; effective date unverified → see DROPPED |
| `retail_20l` | ~20 lakh retail shareholders | CNBC TV18 headline "20 lakh retail shareholders need to know" via Google News RSS | Univest / Moneycontrol headlines "Vedanta Aluminium shares fall 4% ahead of board meet to consider share buyback" (RSS) — retail count from CNBC only; treat as single-source, do not put on a slide |
| `nifty_close` | Nifty 50 close 25,728.55 on 18 Dec 2026 | Yahoo ^NSEI 1d chart 2026-12-18 | Mint article.md market line (Nifty close) |
| `listing_prem` | listed 15 Jun at a premium; first close 495.90 | Yahoo VAML.NS 2026-06-15 | India TV: listed Rs 527 apiece; Zee: traded at 11% discount to listing price |

## DROPPED (could not verify with two real sources)
- **FTSE Russell effective date** (the date the stock enters the index): no primary FTSE notice line reached (review page fetched,
  no Vedanta mention extracted; no article body reached — 403/404/410/429). Do NOT print a date. Say "FTSE Russell inclusion" and
  "Nuvama's estimate of ~$320 million", no date. Planner: confirm effective date from FTSE notice before render if you want it.
- **Nuvama's exact method / free-float %, inclusion factor**: not reachable.
- **Buyback price / size / method**: not disclosed anywhere (filing says none). Only "board meets 22 Dec".
- **20 lakh retail shareholders**: CNBC TV18 headline only — single source, not on slide.
- **BSE close 349.80 vs NSE close 349.15**: both recorded; slides use "₹349.80" only where Mint's −4.19% is shown, else "close".

## Slide facts plan (fact · who · cite)

1. cover — Vedanta Aluminium Metal enters a FTSE Russell global index while the stock is ~33% down in 2026 · who: Vedanta Aluminium Metal shareholders · cite `fall_33`
2. data — comparison: 2026 fall ~33% vs estimated passive inflow $320M · who: Vedanta Aluminium Metal shareholders · cite `passive_320`
3. signature-follow — listed 15 Jun 2026 after four-way demerger; down since; follow line (own) · who: Vedanta Aluminium Metal shareholders · cite `listing_jun15`
4. explainer — how passive index buying works: funds track index → rebalance → buy the stock in a window (mechanism, hypothetical example framed as example) · who: passive index fund investors · cite `ftse_inclusion`
5. wild — the stock fell 33% into an index inclusion: index funds buy by weight, not by view; the more it fell, the more fixed-$ buys · cite `fall_33`
6. proof — evidence: listing 15 Jun 495.90 → 349.15 on 18 Dec; 52-wk 537 → 334 · who: Vedanta Aluminium Metal shareholders · cite `listing_jun15`
7. explainer — what to watch: board meets 22 Dec on buyback (no terms yet); FTSE inclusion date; closing line no CTA · cite `buyback_dec22`
8. end — solo follow line + sub (own words, tied to index/passive/aluminium) · cite `fall_33`

## Leader face (cover §7h)
- Anil Agarwal (chairman, Vedanta) — real photo source: https://commons.wikimedia.org/wiki/File:Anil_Agarwal_at_2017_FICCI_-_IIFA_Global_Business_Forum_02_(cropped).jpg
- local copy: studio/carousels/midday-2026-12-19/assets/photo/agarwal-src.jpg (= poster assets/agarwal-ref.jpg); Seedream identity ref for cover option a and slide 3–8 follow art

## PICTURE PLAN NOTES
No SVG/canvas-drawn figures. Slide 2 comparison graphic is the engine's row block (edition_graphic.bars) with cite.
Pictures: literal first — stock exchange/index board, aluminium ingots, office building; metaphors only where literal fails.
Colors from post color.json only (art stage, not facts stage). Never name the news outlet.
