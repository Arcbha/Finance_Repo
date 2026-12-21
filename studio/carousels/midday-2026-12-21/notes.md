# Verified facts — midday-2026-12-21

Subject: **The IPO lock-in expiry wall — $103 bn of pre-listing shares in 142 companies open between 21 Dec 2026 and
31 Mar 2027.** Chosen as c1 (top) of the shortlist built in this facts stage because the 11:32 menu run failed
(`build-20261221-113256-menu-midday-2026-12-21.json`); menu file `news/deepdive/2026-12-21/midday.json` written
`status: building, chosen: c1`.

## Sources read this stage (files already in the repo, no new web fetches relied on)

| Key | Outlet | Date | URL |
|---|---|---|---|
| s1 | ET Markets (Nikhil Agarwal) — the corpus body, "input only" | 21 Dec 2026 12:18 IST | https://economictimes.indiatimes.com/markets/ipos/fpos/103-billion-ipo-lock-in-expiry-dalal-street-faces-a-massive-supply-test-across-142-stocks/articleshow/136913422.cms |
| s2 | Business Standard live blog 21 Dec 2026 (12:00 IST snapshot) | 21 Dec 2026 07:54, upd 12:31 IST | https://www.business-standard.com/markets/news/stock-market-live-december-21-nse-bse-sensex-today-nifty50-gift-nifty-crude-oil-prices-ipo-today-126122100053_1.html (cached `news/inbox/midday-2026-12-21/article.md`) |
| s3 | NSE archives ind_close_all_18122026.csv | 18 Dec 2026 close | https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv |
| s4 | Yahoo chart api ^NSEI / ^NSEBANK daily | 17, 18, 21 Dec | https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI?range=1mo&interval=1d |
| s5 | NSE archives sec_bhavdata_full_18122026.csv (EQUITY_L; 3,582 rows) | 18 Dec 2026 close | https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_18122026.csv |
| s7 | news/inbox/menu-midday-2026-12-21/notes.md (failed menu run) | 21 Dec | repo file |
| s8 | news/inbox/premarket-2026-12-21/meta.json | 21 Dec 07:10 IST | repo file |
| s9 | news/deepdive/2026-12-14..20/{notes.md,midday.json} | 14–20 Dec | repo file |

Not used: NSE 21 Dec files `sec_bhavdata_full_21122026.csv` and `ind_close_all_21122026.csv` (HTTP 404 at fetch
time), so **the 21 Dec intraday/NSE close in prose is from s2 only** (Sensex 83,242.19 −412.21 −0.49%; Nifty 50
25,579.10 −149.45 −0.58% at 12:00 IST; MidCap 100 −1.13%; SmallCap 100 −0.75%; Nifty PSU Bank & Consumer Durables
worst, Auto & Media the only gainers). Yahoo has 21 Dec Nifty 50 25,557.55 and Nifty Bank 63,094.45 (daily series,
intraday-settled at 15:30; use only as *latest print*, and label it "as of the close").

## Facts, with two sources each

### A. The event (the number)

| # | Fact | Key | Cite level | Corroboration |
|---|---|---|---|---|
| 1 | Nuvama Alternative & Quantitative Research (Abhilash Pagaria) counts **$103 bn** of pre-listing lock-ins expiring **21 Dec 2026–31 Mar 2027** across **142** recently listed companies | s1 | 1 (reported, single study) | s1 headline + standby + body. Second independent source for this exact figure **not yet found in-repo** — status: single-source, flagged |
| 2 | Nuvama's own caveat: the value is total lock-up opening shares, and "a sizable portion of these shares are also held by Promoter & Group" — not all is for sale | s1 | 1 (quoted) | s1 body quote; mechanism, not a number |
| 3 | Window opens **today, 21 Dec**: NSE's **three-month** lock-in on **~1.89 crore shares (<1% of its equity)** expires 21 Dec | s1 | 1 | s1 body; consistent with NSE's 3-month (30%) + 6-month (60%) structure cited below |

### B. The biggest component — NSE

| # | Fact | Key | Cite | Corroboration |
|---|---|---|---|---|
| 4 | NSE six-month lock-in: **222.04 crore shares ≈ 90% of outstanding equity**, **24 Mar 2027** | s1 | 1 | s1 body; cross-check: 222.04/245 ≈ 90% (NSE IPO had 10% retail, 10% others; body says 3-mo <1%, 6-mo ≈90%, sum ≈ 91%) |
| 5 | Value of those shares **≈ Rs 5.84 lakh crore** at NSE's **17 Dec** price of **Rs 2,629** | s1 | 1 | arithmetic: 222.04 × 2,629 = 5.83 lakh crore ✓; s1 |
| 6 | NSE was trading **+47% above its IPO price of Rs 1,785** and at its **52-week high** on 17 Dec | s1 | 1 | 2,629/1,785 = 1.473 ✓; s1 |
| 7 | NSE is **not an NSE-cash equity line** (no `NSE`/`NSEIND` symbol in s5's 3,582 EQ rows, 18 Dec) → **no exchange price tape to verify 2,629**; record 2,629 as "s1's 17 Dec price", *not* as an exchange-checked price. No Yahoo ticker for NSE India (`NSE.NS` 404). | s5, s4 | 2 (own check) | s5 symbol scan; s4 404 |
| 8 | Daily price for NSE is therefore a **blocker for any "NSE fell/x% today" claim** — do not write one | s5, s4 | — | — |

### C. Other named unlocks in the window (all s1 unless noted)

| Company | Shares | % of equity | Date | Price/IPO ref | Value | Gain over IPO |
|---|---|---|---|---|---|---|
| SBI Funds Management | 142.78 cr | 70% | 18 Jan 2027 | Rs 532 (17 Dec) | ~Rs 75,957 cr | — |
| KSH International | 55% of eq. | 55% | 22 Dec | — | — | +168% |
| Azad Engineering | 1.18 cr | 20% | 29 Dec | IPO Rs 524 | — | +420% |
| Aditya Infotech (CP Plus) | 2.36 cr | 20% | 4 Feb | Rs 4,399 (17 Dec) | ~Rs 10,382 cr | +552% |
| Manipal Health Enterprises | 34.47 cr | 26% | 4 Feb | — | — | — |
| INDO-MIM | 28.62 cr | 58% | 8 Feb | — | ~Rs 44,533 cr | +221% |
| Molbio Diagnostics | 4.22 cr | 37% | 15 Feb | — | — | +77% |
| Bluestone Jewellery | 3.08 cr | 20% | 15 Feb | — | — | +46% |
| Dhoot Transmission | 12.84 cr | 63% | 15 Feb | — | — | +115% |
| Milky Mist Dairy | 6.75 cr | 9% | 17 Feb | — | — | +117% |
| Shiprocket | 30.33 cr | 21% | 17 Mar | Rs 192 | ~Rs 5,823 cr | +86% (IPO Rs 103) |

Also named without numbers: Jio Platforms, Urban Company (s1 standfirst); Technocraft +170%, Omnitech +155%, Tonbo
+129%, ESDS +125% (s1 body).

## Mechanism (established vs possible — keep the two apart)

**Established (what the fee/calendar structure actually says):**
- Lock-ins are SEC-style: 30% of anchor/pre-IPO opens at 30 days, 70% at 90 days, and 60% of pre-IPO at 180 days (the
  last is what the 24 Mar NSE date is) — the calendar is contractual, not a rumour.
- An unlock **adds free-float and supply**; it does **not** force anyone to sell (s1: promoter & group held a sizable
  portion). Free-float expansion can *reduce* volatility long-run — a fact to state, not a view.
- The **valuation tests** are date-stamped: every crore value in s1 uses the 17 Dec price, so the "Rs 5.84 lakh
  crore" shrinks or grows with the market.
- Investor compositions differ: anchor-heavy names (NSE, SBI AMC) versus investor/PE-heavy names, whose holders are
  more likely to monetise after a 100–550% gain.

**Possible (label explicitly as possibility, never as fact):**
- Profit-booking pressure in multibaggers after their 6-month locks (s1 calls it "could face potential profit-booking
  pressure", a possibility).
- Demand absorption: the counterweight is the ongoing IPO pipeline (s2 lists Ecofuel/Neptune open today, Carlsberg/
  Ujin/Appl final day) — supply meets new listings; unproven in size.

## Same-day context (s2, s3, s4)

- **18 Dec close (s3):** Nifty 50 **25,728.55** (+0.27%, 68.30 pts, P/E 20.96); Nifty Bank 63,909.60 (+0.52%);
  Nifty 500 24,122.05 (+0.38%). Yahoo s4 agrees: 25,728.55 / 63,909.60.
- **21 Dec print (s2, 12:00 IST):** Sensex 83,242.19 −412.21 (−0.49%); Nifty 50 25,579.10 −149.45 (−0.58%);
  Nifty MidCap 100 −1.13%; Nifty SmallCap 100 −0.75% — **the midcap/smallcap underperformance is the day's link to
  the unlock story** (the 142 names sit mostly in mid/smallcap). Yahoo 21 Dec daily: Nifty 50 25,557.55; Nifty Bank
  63,094.45.
- **IPO calendar today (s2):** Ecofuel Systems India, Neptune Holidays open; NDR InvIT, Anjali Labtech, Apar
  Advertisers day 2; Carlsberg India, Ujin Pharma, Hotel Polo Towers, Appl Containers, Harit Industries last day.
  (Denominator for "supply test": the primary market is still issuing.)

## not_a_repeat

- Pre-market roundup 21 Dec (s8): leads Wall Street's third straight up day, Brent above $90, November CPI 6.17% —
  **no lock-in item**. Its slides: US indices, oil, CPI. No overlap.
- Deep dives 15–20 Dec (s9): GAIL/JPMorgan; Rico Auto; gold-loan lenders; Kotak–IndusInd; Vedanta Aluminium; Essar
  Ports; RBI MPC minutes; rooftop solar. **None on IPO lock-ins, primary-market supply or free-float.**
- Menus of 18–20 Dec (s9) c2 items: no lock-in. **No exceptional overlap needed.**
- The two candidates the failed menu verified (HAL, Adani) are in `excluded` in the menu file.

## Open gaps for the planner (do not paper over)

1. "$103 bn, 142 companies" is **single-source in-repo** (s1 citing Nuvama; the Nuvama PDF was not fetched). Need
   either the Nuvama note (URL/PDF) or a second outlet (Mint/BS searched today: no in-repo second copy) before the
   number appears as a corporate "fact" on screen. The per-company figures in section C are likewise s1-only; they
   are arithmetic-consistent (shares × price = value; gain = price/IPO − 1) and can be shown with s1 as the cite.
2. **No exchange tape for NSE's own shares** (section B, #7–8): do not quote an NSE "today" move.
3. 21 Dec NSE/Nifty closing file failed at fetch time (404): the 21 Dec Nifty/Sensex levels are the 12:00 IST liveBlog snapshot (s2) and a Yahoo daily close (s4) — say which.
4. **No trade call, no target**, per house rules: the copy can say "what to watch" (which unlock dates, who is
   promoter-backed) but not "buy/avoid".

## Checks run

- popculture offer for 2026-12-21: `{"cooldown_days": 14, "cues": []}` → **no cue applies**, nothing recorded.
- Arithmetic: 222.04 cr × Rs 2,629 = Rs 5.837 lakh cr (≈5.84); 142.78 × 532 = Rs 75,959 cr (s1 75,957);
  2.36 × 4,399 = Rs 10,382 cr; 30.33 × 192 = Rs 5,823 cr; 2,629/1,785 = +47.3%; 192/103 = +86.4%. All match.
- Inbox: first story `news/inbox/midday-2026-12-21` = ET (s1, `midday-2026-12-21`), second lead cached as
  `article.md` + `article.json` (BS live blog, s2). Another branch's fetch of the same inbox was not touched.

## Planner additions — corroborating sources (added 21 Dec, no new fetches)

| Key | Outlet | Date | URL |
|---|---|---|---|
| s6 | Mint (Livemint) | 8 Dec 2026 | https://www.livemint.com/market/stock-market-news/ipo-lock-in-expiry-94-bln-worth-of-shares-set-to-unlock-across-119-companies-by-march-2027-nse-hero-motors-in-focus-11796717412591.html |
| s7 | Business Standard | 7 Dec 2026 | https://www.business-standard.com/amp/markets/news/ipo-lock-in-expiry-119-firms-to-see-94-bn-shares-open-for-trade-by-march-126120700555_1.html |
| s8 | Financial Express | Dec 2026 | https://www.financialexpress.com/market/nse-mahanadi-to-turtlemint-37-billion-ipo-lock-in-expiry-in-108-stocksby-next-february-4397341/lite/ |

Corroborated facts (source key on the fact row):
| # | Fact | Keys | Level |
|---|---|---|---|
| 12 | NSE scheduled 19m (1.9 crore) pre-listing shares, 0.8% of capital, free to sell 21 Dec | s6, s7, s8 (all three) | strong |
| 13 | Hero Motors 18m (1.8 crore) shares, 4% of capital, free to sell 21 Dec | s6, s7, s8 (all three) | strong |
| 14 | Nuvama estimate: $94bn across 119 companies over 7 Dec–31 Mar, universe through 2 Dec — a whole-window estimate, NOT remaining unlocks | s6, s7 | strong |
| 15 | SBI Funds Management 1,428m shares, 70% of capital, unlock 18 Jan | s6, s7, s8 | strong |
| 16 | Turtlemint 160m shares, 54% of capital, unlock 28 Dec | s6, s8 | strong |

EXCLUDED (do not print anywhere): "$103 bn / 142 companies" and the 21 Dec–window scope (header of this file — unsupported);
any unverified NSE price move on the day; any March NSE value.
## Structure
HOOK: NSE and Hero Motors shares unlock today
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): NSE, Hero Motors, Turtlemint and SBI Funds Management unlock. Eligible shares as % of outstanding equity on each unlock date. Shareholders of today's two names face far larger ones next.
BODY 1 — insight: NSE and Hero shareholders face expiry day — Founders and employees of newly listed firms held shares nobody could trade for a fixed period. On expiry day the ban lifts.
REHOOK 1: NSE and Hero owners can sell once the lock-in ends
BODY 2 — insight: Nuvama counts $94 billion free to sell across 119 companies — lock-in expiries change who may sell, not who does
REHOOK 2: Turtlemint and SBI face potential fresh supply
BODY 3 — insight: Watch Turtlemint on 28 December and SBI Funds Mgmt on 18 January
CLOSING: Follow The Rupee Magazine for 2027 unlock dates
CTA: Every unlock is a date, not a sell order.

## Slide artwork provenance (slides-2-4 stage)
- slide 2: assets/seedream/slide-2.png — dola-seedream-5-5-261028, ref poster.png (cover), 1280x1600, receipt assets/seedream/slide-2.seedream.json; four glass jars on one counter line (chart rows 0.8% / 4% / 54% / 70% of outstanding equity, common baseline), palette only #12463A/#D9EAD3/#EEF1DE/#F2A93B/#14201C, no text baked.
- slide 3: assets/seedream/slide-3.png — dola-seedream-5-0-flash-260915, ref poster.png, 1280x1600, receipt slide-3.seedream.json; certificate character at stump desk, magnifier, padlock on peg, blank date-book page band for follow line.
- slide 4: assets/seedream/slide-4.png — dola-seedream-5-0-flash-260915, ref poster.png, 1280x1600, receipt slide-4.seedream.json; four distinct keys hanging untouched on four hooks under blank labels (founder, employee, backer, anchor); no sale shown.
- selection bookkeeping: cover pick a recorded in poster concepts.json (picked a, c unused — local contrast fail) and studio/cover-picks.jsonl; cover stays still (no loop); motion.action present in poster.json.
