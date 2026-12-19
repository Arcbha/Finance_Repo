# Notes — midday-2026-12-16 · Rico Auto Industries (stock lens, V2)

Angle: the stock jumps on a quarter that lost money — and the loss is explained, almost line by line, by
air freight the company chose to pay rather than miss a delivery. The recovery is already under way
(shipments back on sea freight, talks with customers for cost sharing); the question left hanging is
how much of the extra cost the customers sign up to.

Primary sources fetched this stage:
- **P** = Rico Auto Industries Investor Presentation, November 2026 (39pp, company site):
  https://www.ricoauto.in/investor/financial/Investor%20Presentation%20Final%2006.11.26.pdf
- **T** = Rico Auto Q2 FY27 Earnings Call Transcript, 2026-11-06 (13pp, company site):
  https://ricoauto.in/Earnings%20Call%20Transcript-Q2.pdf
- **C2** = Rico Auto Q2 FY27 results filing (PDF, image-only, no text layer):
  https://www.ricoauto.in/investor/financial/Results-30-09-2026.pdf
- **Y** = Yahoo Finance chart API, RICOAUTO.NS daily, range 1y/5y, fetched 2026-12-16 07:10 UTC:
  https://query1.finance.yahoo.com/v8/finance/chart/RICOAUTO.NS?range=5y&interval=1d
- **YB** = Yahoo Finance chart API, RICOAUTO.BO (BSE) daily: https://query1.finance.yahoo.com/v8/finance/chart/RICOAUTO.BO?range=1y&interval=1d
- **A** = midday-2026-12-16/article.md (the inbox article; outlet not named in anything that prints)
- **SA** = stockanalysis.com quote/financials for NSE:RICOAUTO: https://stockanalysis.com/quote/nse/RICOAUTO/financials/?p=quarterly
- **SC** = screener.in company page: https://www.screener.in/company/RICOAUTO/consolidated/
- **ET** = Economic Times company quote page: https://economictimes.indiatimes.com/topic/rico-auto-industries
- **MW** = moneyworks4me company facts: https://www.moneyworks4me.com/indianstocks/mid-cap/auto/auto-ancillaries/rico-auto-industries/company-facts

**Exchange note:** NSE (nseindia.com) and BSE (bseindia.com / api.bseindia.com) both returned 403 Access Denied from this box.
The NSE + Yahoo cross-check was therefore run as **Yahoo NSE feed vs BSE feed** (both Yahoo endpoints), which is the
closest available pair; treat the "NSE quote vs Yahoo" 0.1% test as NOT RUN. Both feeds agree on 16-Dec within 0.03%.

## Structure

HOOK: Rico Auto Industries Ltd lost money. Its stock rose.
LOCK-IN (proof): The quarter lost money because freight burned the profit — 8-slide deep dive, one component a slide.
BODY 1 — insight: A loss on the books, a gain on the screen; freight is paid in rupees, margins are counted in points.
REHOOK 1: The cost was temporary. The talks are the test.
BODY 2 — insight: ₹225 crore more revenue and a quarter that still lost money.
CTA: Follow The Rupee Magazine for the next print.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓

## Figure table (key | value | source 1 | source 2)

| key | value | source 1 | source 2 |
|---|---|---|---|
| revQ2FY27 | Revenue from operations ₹852.4 cr, Q2 FY27 (cons., Sep-26) | P (rev 852.4) | SA (8,524 mn) |
| revQ2FY26 | Revenue ₹627.4 cr, Q2 FY26 | P (rev 627.4) | SA (6,274 mn, Sep '25 column) |
| revYoY | Revenue up 35.9% YoY (852.4 vs 627.4) | P (both) | arithmetic on P/SA |
| revH1 | H1 FY27 revenue ₹1,607.4 cr vs H1 FY26 ₹1,170.8 cr | P | SA (H1 column: 16,074 / 11,708 mn) |
| patQ2FY27 | Net loss ₹26.3 cr, Q2 FY27 | P (PAT −26.3) | SA (net income −266.8 mn, Q2 2027 column) |
| patQ2FY26 | Profit after tax ₹17.7 cr, Q2 FY26 | P | SA (net income +173.5 mn, Q2 2026 column) |
| pbtQ2 | Profit before tax −₹33.2 cr (Q2 FY27) vs +₹24.5 cr (Q2 FY26) | P | SA (operating income −206.8 mn; PBT taken from P) |
| h1pat | H1 FY27 PAT −₹29.7 cr vs H1 FY26 +₹34.4 cr | P (PAT −29.7 / 34.4) | SA (H1 2027 and H1 2026 sums of net income columns) |
| epsQ2 | EPS −₹1.97 (Q2 FY27) vs +₹1.30 (Q2 FY26) | P (EPS −1.97 / 1.3) | SA (EPS −1.97, Q2 2027) |
| ebitdaQ2 | Q2 FY27 consolidated EBITDA ₹5.9 cr (0.7% margin) vs ₹61.0 cr (9.7%) in Q2 FY26 | P (EBITDA 5.9 / 61.0) | T (EBITDA cited on the call) |
| costHit | Elevated operating cost ₹46 cr in Q2 FY27, of which ~₹30 cr temporary air freight | P ("elevated operating costs of Rs.46 crores … approximately Rs.30 crores") | T ("INR40 crores is a pretty big cost we have paid" — management's rounded air-freight figure) |
| h1costHit | H1 FY27 elevated operating cost ₹71 cr, incl. ₹39 cr temporary air freight | P ("For H1 … Rs.71 Cr. including Rs.39 cr. on temporary air freight") | T (H1 cost discussion on the call) |
| transit | Ocean transit time extended from 5 weeks to 10 weeks | P ("5 weeks to 10 weeks") | T ("normally takes about 5 to 6 weeks, now it's taking 10 to 11 weeks", US-bound) |
| airfreightWhy | Air freight used because ocean delays + the need to build inventory, and because Rico is single-source supplier on newly launched export programmes | P (air freight paragraph) | T (same passage: inventory build for new export programmes) |
| backToSea | Air-freight requirement expected to cease, reverting to sea freight from mid-Q3 | P | T ("moving towards the sea freight from the air … from Q3 onwards") |
| costRecovery | Rico says it is engaging customers to recover part of the air-freight cost, with one customer already agreeing to contribute | P ("one customer having already agreed to contribute towards these costs") | T (Kapur: already started negotiating with customers; 2 domestic customers have agreed) |
| custBMWToyota | BMW and Toyota are the two customers it flew parts for, and BMW (Germany + US) is in the price talks | T ("because it was BMW and Toyota, we had to stand by our commitment"; "This includes BMW in Germany and also in the U.S.") | P (single-source supplier on key programmes — same commitment) |
| revTarget | FY27 revenue target of more than ₹3,200 cr | T ("FY27 revenue target of more than INR3,200 crores") | P (FY27 target slide) |
| recovByMidDec | Management expects talks on cost sharing to cover most customers by mid-December | T ("By December, middle, we should cover most of them") | A ("price-recovery talks by mid-December") |
| singleSource | Rico describes itself as a single source supplier to the majority of its global customers | P (slide text "Single Source Supplier to majority of Global Customers") | MW (history page: dedicated/single-source supply relationships) |
| whatMakes | Rico makes aluminium and ferrous castings plus machined/finished auto components for 2/3-wheelers, passenger and commercial vehicles | P (product/capacity pages) | SC ("manufacturing and sale of auto components for two and four wheeler vehicles"); SA (machined aluminium, ferrous components) |
| customers | Customer base spans 2-wheelers, passenger cars, commercial vehicles and system suppliers | P (customer base slide) | MW (history page listing global OEM customers) |
| plants | Manufacturing footprint in India plus overseas subsidiaries (Rico Friction Technologies, Rico Auto Industries (UK), AAN Engineering, Rico Wheels) | P (corporate structure slide) | MW (group/subsidiaries) |
| equity | Consolidated equity share capital ₹13.5 cr, unchanged Sep-26 vs Mar-26 | P (balance sheet, equity share capital 13.5) | SA (shares outstanding implied from market cap ÷ price ≈ 13.5 cr shares) |
| mcap | Market cap ≈ ₹1,330 cr (₹1,330.12 cr at the 16-Dec quote) | ET (₹1,330.12 Cr) | SC (₹1,396 Cr at ₹103.00 — same day, different quote timestamp) |
| price16Dec | Rico Auto close 16-Dec 2026 ≈ ₹103.24 | Y (NSE feed, 103.24) | YB (BSE feed, 103.21) — agree within 0.03% |
| price15Dec | 15-Dec close ₹98.56 (NSE feed) | Y | YB (BSE feed 98.57) |
| ret1d | +4.8% on 16 Dec vs 15-Dec close (Yahoo NSE feed) | Y | YB (arithmetic on 15-Dec/16-Dec: +4.7%) |
| ret15Dec | 15-Dec close itself was +12.0% vs 14-Dec ₹88.01 | Y | YB (same, +11.9%) — the big move was the 15th |
| ret1w | +15.7% over 1 week (16-Dec vs 9-Dec ₹89.26) | Y | YB (+15.5%) — article says 17%; see DROP below |
| ret2w | +11.4% over 2 weeks (vs 2-Dec ₹92.68) | Y | YB |
| ret1m | +3.0% over 1 month (vs 16-Nov ₹100.22) | Y | A (article: 3.31% one-month) |
| ret3m | −18.0% over 3 months (vs 16-Sep ₹125.86) | Y | YB |
| retYTD | −24.2% YTD (vs 31-Dec-2025 close ₹136.20) | Y (5y range) | YB (same basis) |
| high52 | 52-week high ₹157.99, low ₹87.61 (16-Dec Yahoo quote meta) | Y (meta fiftyTwoWeekHigh/Low) | SA (High/Low ₹158 / ₹86.7) |
| offHigh | Stock ≈ 35% below its 52-week high | arithmetic on Y | SA (same arithmetic) |
| q2Note | Company said profitability improvement is expected from Q3 onwards | P ("improvement in profitability from Q3 onwards") | T (management Q3 recovery guidance) |
| q2Order | The 7% share move happened the day after the 15-Dec 12% jump; the article's "7%" is intraday, not a close | A | Y (close basis +4.8%) |

## Discrepancies and drops

- **Article "7% today" vs close +4.8%.** The inbox article was written intraday (published 10:15, read 07:08 UTC);
  Yahoo's 16-Dec close is ₹103.24, +4.75% vs the 15-Dec close. Print the rally as **"up almost 5% at the close"** or
  use the intraday framing **"up 7% in intraday trade"** — do not state 7% as a closing return.
- **Article "+16.44% in a week" vs +15.7% (Yahoo NSE feed).** Difference is the article's chosen base day. Two feeds
  both say ~15.5–15.7% on a 9-Dec base; the article's 16.44% is not reproducible from the daily series. **DROP the
  16.44% figure; use "+16% in a week" only if phrased as an approximate, else use "+15.7% week".**
- **Article "−17.38% in 3 months" vs −18.0% (Yahoo).** Base-date difference (16-Sep vs article's 16-Sep-ish anchor).
  Use **"about −18% over three months"** or drop the decimal.
- **Article "−24.60% YTD" vs −24.2% (Yahoo, 31-Dec-2025 base).** Within a quarter-point; print **"about −24% year to
  date"**, not the 24.60% precision.
- **₹46 cr vs ₹40 cr air-freight line.** The presentation says ₹46 cr of *elevated operating cost* of which ~₹30 cr is
  air freight; the earnings-call answer says "₹40 crores… air freight". Both are company statements and both are
  defensible; print the slide version: **"₹46 crore of extra operating cost in the quarter, about ₹30 crore of it air
  freight"**. Do not print a stand-alone "₹46 crore air-freight bill".
- **Market cap ₹1,330.12 cr (ET) vs ₹1,396 cr (screener).** Different quote timestamps on the same day; use
  **"about ₹1,400 crore"** or the ₹1,330 cr figure attributed to the 16-Dec quote. Not a printed contradiction if rounded.
- **Transit "5 → 10 weeks".** Presentation says 5 → 10 weeks; the transcript says 5–6 weeks → 10–11 weeks. Use
  **"five to ten weeks"** from the presentation; the transcript range is the same claim with a range.
- **NSE quote API 403, BSE 403.** The "NSE + Yahoo agree within 0.1%" gate could NOT be run against the exchange
  feed. It was run as Yahoo-NSE-feed vs Yahoo-BSE-feed and passed at 0.03%. Planner must decide whether that
  satisfies the price gate for this post.
- **₹33.2 cr PBT / ₹6.9 cr tax credit** — carried in notes for context only; single-outlet numerics beyond the
  presentation are not needed in frames.


- **"Air freight ended in November" (inbox article) vs company wording.** The Q2 FY27 presentation says the company
  is "reverting to the normal sea-freight mode from mid of Q3"; it does not date the stop to November. Use the
  company wording ("from mid-Q3", "expected to cease"); treat "ended in November" as single-source (article) and
  do not print a month.
- **"₹46 cr extra air-freight cost"** is the elevated operating-cost line, of which ~₹30 cr is air freight (P).
  Management on the call rounded the air-freight number to "INR40 crores". Print ₹46 cr as "elevated operating
  cost" and ~₹30 cr as the temporary air-freight portion; both appear in P.

## Dropped figures

- **"+7% today" as a closing number** — UNVERIFIED at close; Yahoo close is +4.75%. Print as intraday only.
- **"+16.44% in a week"** — not reproducible from either feed (both ~15.6%). UNVERIFIED — do not print.
- **"−17.38% in 3 months"** — not reproducible (Yahoo −18.0%). UNVERIFIED — do not print.
- **"−24.60% YTD"** — not reproducible (Yahoo −24.2%). UNVERIFIED — do not print.
- Analyst commentary and any target/outlook line in the article — excluded by brief; no buy/sell calls anywhere.
- The 20.4%/-16% "PE 12.56 / sector PE 24.85" figures from etmoney — single source, not needed, dropped.
- Any "price recovery by mid-December" promise stated as done — the company only says talks are on; the date comes
  from the article + call, not from a signed agreement.
