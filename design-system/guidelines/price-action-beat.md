# Price-action beat — required in every market-news reel

Every reel for The Rupee Magazine about a listed company must carry **one dedicated
price-action screen**. It is not optional and it is not the same thing as a
number dropped into another beat.

## Structure: long period first, then the reaction

The beat is always two halves, in this order.

**1. The useful period.** Whatever window actually explains the story — YTD,
1Y, 2Y, 5Y, since-listing. Pick the shortest window that contains the cause,
not a stock window. Lead with the move as a single display number
(`−27%`, `+3.4x`) set in the heaviest weight on screen, with the window named
beside it in uppercase mono (`YEAR TO DATE`, `2Y`). Draw the line — it enters
by drawing tip to tail, never fading in — and mark the one or two dated events
on it that the reel has already established.

**2. The recent move, after the news.** The same line continues to the right:
last 2 days, last week, since the announcement — whatever is appropriate.
Never restart on a second chart; continuity of the line IS the point.
- If the market has traded on the news, show that move in `--accent-pos` /
  `--accent-neg` with the exact window (`SINCE 29 AUG`, `LAST 2 SESSIONS`).
- If it has not traded yet (news out of hours, weekend, halt), say so and name
  the next session: the continuation renders as a **dashed line in
  `--blue-300` ending in a `?`**. An honest unknown is a stronger beat than an
  invented number.

## Rules
- Real data only. No modelled, smoothed or illustrative prices. If the number
  isn't sourced, the beat states what is known and nothing more.
- Direction colour is semantic: `--accent-neg` / `--red-500` down,
  `--accent-pos` / `--green-500` up. The dashed unknown is blue, never red or
  green — it has no direction yet.
- One number is the hero. Supporting figures are mono, one step down, muted.
- Place the beat after the cause has been established (timeline / background)
  and before the closing "what next" beat. 6–8s is the working length.
- Motion: the line uses `draw`; the hero number uses `enter` with a
  direction-coloured bloom; the marker dots use `enter`. Nothing else.

## Reference implementation
`PriceAction` in the HDFC Bank leadership reel (`hdfc-reel-scenes.jsx`):
−27% YTD drawn as a falling line with the 19 Mar and 27 Aug markers, then a
dashed continuation and a `?` for Monday's first trade after a Saturday
announcement.

## Data cross-check — two fixed sources, every time

No price, percentage or date goes on screen until it has been read off **both**
of the two fixed sources below and they agree. One source is never enough: a
single stale quote page has put wrong numbers into finished reels.

**Source 1 — NSE India (primary, official).** `https://www.nseindia.com`
→ Market Data → the company's quote page. This is the exchange of record for
Indian listed companies. Take from it: last traded price, previous close, the
dated 52-week high and low, and the historical close for any specific date the
reel names.

**Source 2 — Yahoo Finance (secondary, independent).** `https://finance.yahoo.com`
→ the `.NS` ticker (e.g. `HDFCBANK.NS`) → Historical Data, with the date range
set to the exact window the beat claims. Use it to confirm the same closes and
to read the window's start and end price for the percentage.

For a non-Indian listing, Source 1 becomes that company's home exchange
(LSE, NYSE, Nasdaq) and Yahoo Finance stays as Source 2.

### The basics to establish before drawing anything
1. **Ticker and exchange.** Confirm the exact symbol; several Indian names have
   near-identical tickers across NSE and BSE.
2. **The window's two endpoints, as dated closes.** "YTD" means the close on
   the last trading day of the previous year and the most recent close — both
   with their real dates written down, not "start of year".
3. **The percentage, recomputed by hand** from those two closes. Do not carry
   over a percentage printed on a website; sites differ on whether they adjust
   for splits, bonuses and dividends.
4. **Corporate actions in the window.** Check NSE's Corporate Actions tab for
   any split, bonus or demerger inside the window; an unadjusted series will
   show a fake crash. If one exists, use the adjusted series and say so.
5. **The date of the last trade.** Establish whether the market has actually
   traded since the news — check the exchange holiday calendar and the session
   timestamp. This is what decides the solid-vs-dashed continuation.
6. **Every dated event marker.** Each marker on the line needs its own
   confirmed date, from the company's own filing or exchange announcement, not
   from press coverage.

### When the two sources disagree
Stop and do not ship the number. Re-check the date range and split adjustment
first, since that explains most gaps. If they still disagree, the beat states
only what both agree on — usually the direction and the approximate magnitude —
or the reel drops the figure. Never average the two.

### Record it
Write the check into the reel's own notes file before building the beat:
source, URL, the value read, and the date you read it. A number on screen with
no recorded provenance is treated as unsourced and pulled.

```
HDFCBANK.NS — YTD move
  NSE quote page, read 30 Aug 2026:  31 Dec 2025 close 1,842.30 · 29 Aug 2026 close 1,344.85
  Yahoo Finance historical, same:    1,842.30 · 1,344.85
  Recomputed: −27.0%   Corporate actions in window: none
  Last trade: 29 Aug 2026 (Sat 30 Aug — market shut) → dashed continuation
```
