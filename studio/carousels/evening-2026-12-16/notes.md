# Fact table — Evening deep dive, 16 December 2026 (the $552 toll on India's index futures)

Edition = **explained**. Subject **c1**: the price of a round-trip in India's equity index futures — **$552.46 for
every $1 million of notional** against **$46 in China** and **$2.08 in the US** — and what that toll did to the
firms that make markets in it. All figures are dated **16 December 2026** (report day).

Tolerance rule: a figure ships only with **two independent sources** that name an outlet or a URL. Any figure that
had one source is **DROPPED** and listed as such below — it appears on no slide.

## Source URLs (cited keys; outlet names never shown on screen, T36)

- **LM-COST** — Mint, "India is world's costliest market for index futures trading; costs 265 times US, 12 times China (report)": https://www.livemint.com/market/stock-market-news/india-is-world-s-costliest-market-for-index-futures-trading-costs-265-times-us-12-times-china-report-11797416324752.html  (fetched → `news/inbox/evening-2026-12-16/article.md`)
- **BT-COST** — Business Today, "India vs US equity futures trading costs 279 times higher in India; trading firms feel the pinch": https://www.businesstoday.in/markets/stocks/story/india-vs-us-equity-futures-trading-costs-279-times-higher-in-india-trading-firms-feel-the-pinch-573702-2026-12-16  (fetched → `leads/01-businesstoday.md`)
- **MC-COST** — Moneycontrol, "India's cost of trading equity futures 12 times China's, highest globally: Report": https://www.moneycontrol.com/news/business/markets/india-s-cost-of-trading-equity-futures-12-times-china-s-highest-globally-report-14105008.html  (fetched → `leads/02-moneycontrol.md`)
- **IT-COST** — India Today / Kamath, "Equity futures market in India is essentially dead: Nithin Kamath on impact of STT hike on F&O": https://www.indiatoday.in/business/story/equity-futures-market-is-essentially-dead-why-zerodha-nithin-kamath-is-sounding-an-fo-alarm-3062580-2026-12-16  (fetched → `leads/03-indiatoday-kamath.md`)
- **BL-COST** — Bloomberg original (Bloomberg Law copy, 16 Dec 2026 11:09 UTC, "World's Costliest Stock Futures Market Squeezes Traders in India"): https://news.bloomberglaw.com/private-equity/worlds-costliest-stock-futures-market-squeezes-traders-in-india  (paywalled; headline + dateline read)

Note on the India number: Mint prints **$552.46**; Business Today and Moneycontrol, both reading the same
Bloomberg-published report, print **≈$558.60**. Both are the same measure on the same day, so on screen we ship the
**ratio and the US/China anchors** (all three agree there) and cite India's cost as **"about $550 per $1 million"** —
see the "India level" row. Never show $552.46 AND $558.60 on the same slide.

## Fact table

| key | figure | source 1 | source 2 | status |
|---|---|---|---|---|
| india_cost | India: round-trip equity index-futures cost ≈ **$552.46–$558.60** per $1m notional (both say "about $550") | LM-COST ($552.46) | BT-COST + MC-COST ($558.60) | verified, shown as "≈$550" (two numbers, one basis — do not show both) |
| us_cost | US: **$2.08** per $1m notional, round-trip | LM-COST ($2.08) | BT-COST + MC-COST ($2.08); IT-COST ($2.08) | verified |
| china_cost | China: **$46** per $1m notional | LM-COST ($46) | BT-COST + MC-COST ($46) | verified |
| ratio_us | India ≈ **265×** the US | LM-COST (265×) | BT-COST + MC-COST (≈265×) | verified as a ratio; see next row |
| ratio_us_279 | "279 times" the US figure | BT-COST (headline, 279×) | MC-COST (279×) | **verified as the report's own ratio** — ship 265× or 279×, never both on one slide; the "$558.60 / $2.08" basis is the 279× |
| ratio_china | India ≈ **12×** China | LM-COST (12×) | MC-COST (12×) | verified |
| excluded | The cost counts **exchange + clearing fees, statutory taxes and levies**; it **excludes brokerage, market impact, capital gains tax** | LM-COST | MC-COST (same exclusion list) | verified |
| tax_cause | The jump follows **India's April 2026 hike in securities transaction tax (STT) on derivatives**, part of measures to cool a retail F&O boom | LM-COST (April hike) | MC-COST (April STT hike) | verified as the stated cause |
| stt_rate | The exact post-hike STT rate on futures | — | — | **DROPPED** — no source in the pack states the rate; do not put a % on screen |
| other_mkts | Next costliest after India: **Taiwan $44.66**, then **Hong Kong $17.63**; UK $9.26, Australia $9.22 | IT-COST (Taiwan 44.66, HK 17.63, UK 9.26, AU 9.22) | — (single outlet for this table) | **DROPPED from screen** — one source only; named in notes only |
| firms_squeezed | Trading firms are cutting India exposure: one firm's trading book contracted from a **peak of ₹200 crore to ~₹50 crore**, and it has been scaled back roughly **every fourth month over 18 months** | BT-COST (₹200cr → ₹50cr; every 4th month) | — (single outlet) | **DROPPED from screen** — one source only; evidence of the squeeze, verbatim from one outlet |
| response_options | Firms could **moderate expansion, allocate less capital to India, or shift to other financial centres** | LM-COST (same three options) | BT-COST (same three options) | verified as *stated possibility*, NOT a measured effect — label on screen as "possible", never as fact |
| hft_read | Read-through: tighter costs squeeze **high-frequency / market-maker firms**, whose thin margins (allegedly 1/100th of a cent per trade) can't absorb a 265× toll | BT-COST ("extremely thin profit margins") | LM-COST ("attracted global market makers and quant firms") | **interpretation, not a figure** — marked as possible effect; no number on screen |
| kamath | Zerodha's Nithin Kamath publicly called India's equity futures market **"essentially dead"** after the STT hike, citing the cost gap | IT-COST (Kamath quote) | LM-COST (context: STT hike preceded the cost gap) | verified as a named quote, attributed by name |

## Evidence vs possible effect (keep this boundary on the slides)

**Evidence (measured / stated by the report):** the per-$1m cost figures, the 265×/279× and 12× ratios, the
exclusion list, the April STT hike as the cause, the contraction in one trading firm's book.

**Possible effect (do NOT present as fact):** that high-frequency traders and market makers will leave or shrink in
India; that liquidity and spreads will widen; that retail F&O volumes fall further. These are stated as *what the
report says firms could do*, not what has happened. Mark them on screen with "possible" / "the report warns".

## The lens

Macro. One number — the **$552 toll on a $1 million round-trip** — is the price tag a foreign trading desk sees
before it decides whether India is worth building a business in. India made the toll 265× the US to cool a retail
F&O boom; the bill lands on the firms that supplied the liquidity, not on the retail traders it targeted. So the
story is: **India priced out its own market makers.**

## The stake (one line)

The cost you pay to trade India's index futures is now the highest on earth — 265× the US — and the firms that
make those markets are the ones quietly cutting back.

## The last line

India made the toll the highest in the world. The people who priced the market are the ones paying it.

## Structure
```
HOOK: One trade. One million dollars. Five hundred and fifty-two dollars of toll.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (contrast): India charges $552 to round-trip $1m of index futures; America charges $2.08. Same trade.
BODY 1 — insight: The toll counts exchange, clearing, taxes and levies — not brokerage — and India's April STT hike made it the world's costliest.
REHOOK 1: Twelve times China. Two hundred sixty-five times America.
BODY 2 — insight: Thin-margin market makers can't absorb a 265× toll, so the report says they may shrink India books, move capital, or leave.
CTA: Follow The Rupee Magazine — the price of trading India, explained. No buy or sell call.
```

## Art provenance (art-build, slides 2–8, flash)

One artist, one series: option a, 70s screen-print poster hand, ref = studio/posters/evening-2026-12-16-cover/assets/a-art.png.

| slide | file | route | seedream receipt |
|---|---|---|---|
| 2 | assets/seedream/slide-2.png | Seedream 5.5 (dola-seedream-5-5-261028), 1280x1600, ref a-art.png | assets/seedream/evening-2026-12-16-s2.seedream.json |
| 3 | assets/seedream/slide-3.png | Seedream 5.0 Flash (dola-seedream-5-0-flash-260915), ref a-art.png — cover's toll meter in a new pose | …-s3.seedream.json |
| 4 | assets/seedream/slide-4.png | Seedream 5.0 Flash, ref a-art.png | …-s4.seedream.json |
| 5 | assets/seedream/slide-5.png | REAL PHOTO, no AI: Wikimedia Commons "Nithin Kamath (Zerodha Broking Limited).jpg" (CC BY 2.0, Karthik Rangappa), downloaded to assets/photo/kamath-src.jpg (4000x6000, no upscale needed), 4:5 head-and-shoulders crop, riso duotone cobalt #1B44C2 + toll #F0435A on paper #FFF4D6, grain, misregistered second ink | — |
| 6 | assets/seedream/slide-6.png | Seedream 5.0 Flash, ref a-art.png | …-s6.seedream.json |
| 7 | assets/seedream/slide-7.png | Seedream 5.0 Flash, ref a-art.png | …-s7.seedream.json |
| 8 | assets/seedream/slide-8.png | Seedream 5.0 Flash, ref a-art.png — cover's gatehouse, end card, editor logo in HTML (no RM disc) | …-s8.seedream.json |

Pages: build/make_pages.py → build/slides.html (#s2…#s8, grammar.css), shots via tools/render_slides.py → build/slide-N.png, then engine/carousel.py.
leaderFace: Zerodha → Nithin Kamath, slide 5, photo assets/photo/kamath-src.jpg (engine/leaders.py check ✓).

Art 3 re-drawn once (still Seedream 5.0 Flash, same ref, same series) so the top band is calm paper for the
masthead: assets/seedream/evening-2026-12-16-s3b.png → assets/seedream/slide-3.png (receipt …-s3b.seedream.json).
Slides: slide 3 = g-pic.top (art top 52 %, text on ground below) + follow line on a paper toll ticket.
