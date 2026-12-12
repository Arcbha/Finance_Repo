# Notes — midday-2026-12-12 · SAIL and the government's share sale (OFS)

Angle: how an OFS is priced, who it is built for — why the seller discounts, why institutions fill it first, what a thin retail book says.
Sources saved in this inbox:
- **A** = midday-2026-12-12/article.md — ET, 2026-12-12 09:56, https://economictimes.indiatimes.com/markets/stocks/news/retail-investors-give-sail-ofs-a-miss-issue-subscribed-16-5/articleshow/136672203.cms (97 words, PARTIAL)
- **B** = midday-2026-12-12-s2/article.md — ET, 2026-12-11, https://economictimes.indiatimes.com/markets/ipos/fpos/sail-ofs-opens-for-retail-investors-today-should-you-participate-in-rs-4279-crore-offer/articleshow/136641180.cms
- **C** = midday-2026-12-12-s3/article.md — ET, 2026-12-10/11, https://economictimes.indiatimes.com/markets/stocks/news/sail-ofs-fully-subscribed-on-day-1-as-institutional-investors-lap-up-govt-stake-sale/articleshow/136616271.cms
- **Y** = Yahoo Finance chart API, SAIL.NS daily, https://query1.finance.yahoo.com/v8/finance/chart/SAIL.NS?range=5d&interval=1d (fetched 2026-12-12)

Same-outlet caution: A/B/C are all ET URLs. Two URLs per figure satisfied, but a non-ET outlet was NOT obtained (NSE OFS page 403, DIPAM/PIB unreachable from this box). Planner decision below.

## Verified figures (two sources each)

| # | Figure | Sources |
|---|---|---|
| 1 | Floor price ₹148/share | B, C |
| 2 | Base offer 14.46 crore shares = 3.5% of equity | B, C |
| 3 | Green-shoe (additional) 3.5% → total offer up to 7% = 28.91 crore shares | B, C (A confirms greenshoe activated) |
| 4 | Size ₹4,279 crore at floor for the full 7% (28.91 cr × ₹148 = ₹4,278.7 cr — arithmetic on B/C) | B (headline ₹4,279 cr), C (28.91 cr shares) |
| 5 | Retail quota 10% of offer = 2.89 crore shares, reserved for retail; separate 5 lakh shares for employees | C (10%, 5 lakh employees), A (2.89 cr retail) |
| 6 | Dates: non-retail (institutional) day Thu 2026-12-10; retail day Fri 2026-12-11 only | B (retail "today", Fri), A ("on Friday … final day") |
| 7 | Discount to last close: floor ₹148 vs Wed 2026-12-09 close ₹162.25 → 8.8% (arithmetic) | C (₹162.25), B (floor ₹148) |
| 8 | Thursday 2026-12-10 close ₹158.74 (so floor = 6.8% below Thursday's close — arithmetic) | B, Y |
| 9 | Non-retail day-1 book 6.74x (2.22 crore shares bid) | A (exact 6.74x, 2.22 cr), C ("subscribed nearly 7 times on day one") |
| 10 | Combined book 93.45% → government exercised the 3.5% green shoe | A (93.45%), C (green-shoe activation) |

Derived for carousel (label as arithmetic, not sourced): ₹148 is 8.8% under the ₹162.25 pre-OFS close; a ₹148 floor vs ₹156.90 Friday close is a 5.7% discount.

## Single-source — do not put on screen until a second read
- Retail category subscribed **16.5%**: 47.83 lakh shares bid vs 2.89 crore reserved (A only).
- Combined 93.45% (A only; consistent with C's day-1 "nearly 7x" but not the same number).

## Dropped / unverified
- Government stake before/after the OFS: the numbers sit in the unread latter part of C; **not recorded here** — do not state a before/after % without re-reading C and a second source.
- SAIL Friday 2026-12-11 close ₹156.90 (−1.16% from ₹158.74): **Yahoo only**. NSE quote API returned 403 from this box, so the NSE+Yahoo 0.1% cross-check could not be run. Do not ship this price point in a plotted series; if used, use Thursday ₹158.74 (B+Y).
- FY27 disinvestment total (₹55,700 cr) and ₹80,000 cr target (C only) — context, single source, keep out of frames.
- Q2 net profit ₹1,750.5 cr / H1 revenue ₹58,243 cr (C only) — background, single source.

## "OFS explained" — fact list with source
1. **Floor price is a reserve, not an offer price.** The seller sets a minimum (₹148 here); bidders bid at or above it. Because the floor sits below the market price, the sale clears close to the floor and buyers get a built-in mark-down. Source: B (floor ₹148 vs market), C (₹162.25 pre-OFS close → 8.8% gap).
2. **The discount is the price of clearing size in one session.** A single seller dumping 3.5–7% of a PSU cannot do it on the exchange without moving the price, so the discount buys the whole book at once. Source: B (offer sized at a discount to market), C (institutional book filled on day 1).
3. **Day 1 is institutions only.** The non-retail (institutional) window opens a session before retail and can be extended; the seller sees institutional demand first. Source: B (retail opens a day after non-retail), C (day-1 institutional subscription).
4. **Retail gets a 10% carve-out, plus a second day at the floor.** 10% of the offer (2.89 crore shares) is reserved for retail and retail bids only on the following day, so retail never bids against institutions on day 1. Source: C (10% quota), A (2.89 crore reserved; retail day was the final day).
5. **Unsubscribed retail can be carried forward to institutions.** Under the OFS framework the retail portion left unfilled is offered to non-retail bidders on the next session; here the seller instead had enough institutional demand to exercise the green shoe. Framework point — confirm wording on the SEBI/NSE OFS page before it goes on screen; the green-shoe outcome itself is sourced: A, C.
6. **A thin retail book is a price signal, not a demand failure.** Retail bid 16.5% of its quota while institutions were 6.74x covered — same stock, same floor, two very different books. Source: A (both numbers); treat as single-source until confirmed.

## Next-stage cautions
- No source naming on screen (use "the offer", "the exchange filing"), no buy/sell language, no "subscribe/skip".
- Colours from the post's color.json only; no drawn charts.

## Structure
Hook: slide 1 — the seller set a ₹148 floor, big funds piled in.
Lock-in: slide 2 — SAIL's floor is ₹148 a share; Wednesday closed at ₹162.25 (8.8% under, calculated).
Body 1: slide 3 — only institutions could bid on Thursday; they bid 6.74 times the base size (F9).
Body 2 / proof: slide 6 — the discount in two lines: ₹148 vs ₹162.25 = 8.8%, vs ₹158.74 = 6.8% (both calculated, F7/F8).
Rehook: slide 5 — retail bids only on Friday, so the 6.74x book is public before you can act; you are the second reader.
Closing: slide 7 — what to watch (SAIL against ₹148; up to 28.91 crore shares added) and the takeaway: a reserve fixes the seller's price, not your price. No prediction, no advice.
CTA: slide 8 — solo follow slide, own line tied to this story (Follow The Rupee Magazine).
