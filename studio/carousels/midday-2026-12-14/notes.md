# midday-2026-12-14 · AJAX Engineering · notes (facts-plan)

Edition midday (12 Dec 2026 deep-dive slot, 8 slides) · lens **stock** · shape: **case-file / anomaly** (never-used angle tag: anomaly) ·
subject: AJAX Engineering (NSE: AJAXENGG), concrete equipment incl. self-loading concrete mixers (SLCM).

## Sources pulled (this stage)
- Article: `news/inbox/midday-2026-12-14/article.md` (Mint, 14 Dec 2026, plain fetch) + `news/deepdive/2026-12-14/midday.json` c1.
- Price source 1 (intended): **NSE bhavcopy refused** — `https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_11122026.csv`
  returned HTTP 403 "Access Denied" (twice, browser UA + Accept). NSE also refused BSE-adjacent API calls. So the bhavcopy is NOT a usable cell today.
- Price source 2: **Yahoo Finance chart, AJAXENGG.NS** (`query1.finance.yahoo.com/v8/finance/chart/AJAXENGG.NS`, daily OHLC, fetched 14 Dec 2026).
  Its Friday close 609.0499 matches the article's NSE close 609.05 to 0.0001 % — the two agree, so the price figures below ship.
- Company results: company site returned an empty 114-byte page (blocked); NSE/BSE announcement APIs refused. Result line items therefore
  rest on the article plus named-outlet headlines from Google News (Multibagg AI, scanx.trade, Autocar Professional, Kalkine Media).

## Facts table (two sources each, or flagged)
| # | Fact | Figure / date | Source A | Source B | Ship? |
|---|---|---|---|---|---|
| P1 | Friday 11 Dec close | ₹609.05 | Mint article ("Friday's NSE close ₹609.05") | Yahoo chart 2026-12-11 close 609.0499 | **ship** |
| P2 | Monday high vs Friday close | ₹670, ≈+10 % | Mint article ("high of ₹670 … nearly 10 %") | Yahoo 2026-12-14 intraday high 669.95 (+10.0 %) | **ship** |
| P3 | Box since late April | floor ₹511 · ceiling ₹625–635 | Mint (Sudeep Shah, SBI Securities: ₹511–625) | Yahoo OHLC 22 Apr–10 Dec: low 511.25 (13 May), high 635.00 (19 Nov) | **ship — say "₹511–635", ceiling disagreement shown here** |
| P4 | Retail SLCM share H1 FY27 | 75.5 % vs 70.7 %, **+480 bps** | Mint article | Multibagg AI, 14 Nov 2026 ("lifts retail SLCM share 480 basis points in H1 FY27"; "beyond its 75.5 % SLCM retail share") | **ship (480 bps; 75.5 %, 70.7 %)** |
| P5 | Q2 FY27 revenue | ₹487 crore, +9.5 % YoY | Mint article | Multibagg AI 14 Nov ("revenue reaches ₹487 crore") · scanx.trade 13 Nov | **ship** |
| P6 | Q2 FY27 PAT | ₹50.9 crore, **+30.4 %** YoY | Mint article | scanx.trade 13 Nov ("PAT up 30.4 % YoY to ₹50.9 crore") | **ship** |
| P7 | Interim CFO | Ganesh B J, effective 4 Dec 2026 | Mint article | Autocar Professional 4 Dec · scanx.trade 5 Dec ("appoints Ganesh B J as interim CFO effective Dec 4") | **ship (event, no figure)** |
| H1a | H1 FY27 revenue | ₹961.6 crore, +5.5 % | Mint article only | Kalkine Media "H1 FY27 Financial Results: Key Insights" names the print but no accessible number | single-source: **do not ship** |
| H1b | H1 FY27 PAT | ₹106.5 crore, +15.9 % | Mint article only | — | single-source: **do not ship** |
| H1c | H1 SLCM rev ₹783.5 cr · EBITDA ₹110.6 cr (+3.7 %) · margin 11.5 % (vs 11.7) · non-SLCM ₹103.5 cr · spares ₹74.6 cr | — | Mint article only | — | single-source: **do not ship** |
| H1d | Q2 EBITDA ₹51.5 cr (+13.7 %), margin 10.6 % (vs 10.2) | — | Mint article only | — | single-source: **do not ship** |
| X1 | Exports H1 growth | +48 % (Mint) vs +47 % (Multibagg) | Mint article | Multibagg AI 14 Nov | **disagree → do not ship** |
| X2 | Returns: YTD 8.89 % / 6-month 17 % (Mint) | vs Yahoo 10.35 % / 19.51 % | Mint article | Yahoo chart | **disagree → do not ship**; use levels, not % returns |
| X3 | Analyst target ₹720 (Bhosale) | — | Mint article only | — | single-source + advice-adjacent → **not on screen** |
| C1 | What the company is | concrete equipment maker, SLCM range | Mint article | Multibagg AI (SLCM/non-SLCM revenue mix) | ship |

**On-screen consequence:** the H1 "5.5 % revenue / +15.9 % PAT" pair is Mint-only, so the proof beats use the **Q2 pair** (₹487 crore revenue,
₹50.9 crore PAT, +30.4 %), which two outlets carry. Same mechanism, defensible cells. **Planner decision flagged** (see bottom).

## Lens · stake · last line
- **Lens:** stock — one name, the retail holder's money.
- **Stake (one line):** if you own this small-cap, today's 10 % was not the company's news — it was a seven-month ceiling giving way, and
  the file under it says profit is compounding while revenue crawls.
- **Question:** is Monday's 10 % the business, or the box?
- **Angle:** anomaly — a share-gainer in a soft market that the price only noticed this week.
- **Last line (no CTA):** "The chart broke out. The revenue didn't."
- **Hook chosen:** "Seven months boxed between ₹511 and ₹635. This morning it broke." — opens on a place, not a company + number; new opening
  words (ledger: no "your", "if you own", "nifty's", "nine fifty five"); the box is the receipt for the stake.
  Rejected: "Ten percent in one morning, on a five-point-five percent year." (5.5 % is Mint-only today — unshippable hook);
  "A concrete-mixer maker just broke out." (announcement, no stakes).
- **Beats (BUT / THEREFORE, no "and then"):**
  1. AJAX Engineering sells concrete equipment — including self-loading mixers that mix and pour on site.
  2. H1 was soft, THEREFORE the stock sat still: ₹511 to ₹635 since April, no takers.
  3. BUT it was winning the shelf: retail SLCM share 70.7 % → 75.5 %, +480 bps in H1.
  4. THEREFORE Q2 profit outran the top line — ₹50.9 crore, +30.4 %, on ₹487 crore revenue.
  5. YET none of that moved the price for seven months.
  6. THEN Monday: high ₹670, +10 % on Friday's ₹609.05 close.
  7. BUT four days before the breakout, the CFO changed.
  8. Last: the chart broke out. The revenue didn't.

## Structure (map, 8 slides)
| # | Job | Content |
|---|---|---|
| 1 | cover | "Seven months boxed. One morning out." + AJAXENGG; signature object = the mixer drum |
| 2 | densest payoff | ₹609.05 Friday · ₹670 high · +10 % · box ₹511–635 broken — four numbers, one frame |
| 3 | signature + follow nudge | the 480 bps share shift (70.7 → 75.5) acted out by the cover object in a new action; "Follow The Rupee Magazine" as a tag-size footer |
| 4 | layer 1 — share | 70.7 % → 75.5 % of retail SLCM: it sold more of a smaller market |
| 5 | layer 2 — profit | ₹487 crore revenue, ₹50.9 crore profit, +30.4 %: profit grew ~3× the top line in Q2 |
| 6 | layer 3 — the quiet change | timeline: 4 Dec interim CFO Ganesh B J → 14 Dec the ₹625–635 ceiling gives way (no cause claimed) |
| 7 | closing | "The chart broke out. The revenue didn't." — no CTA line |
| 8 | solo follow | one reason from this story, no figures: "We read the file the rally didn't." |

## Fresh brief (sameness + taste)
- `python3 engine/sameness.py brief midday-2026-12-14` → **resting: none**; last 5 posts (evening-2026-12-11, midday-2026-12-11,
  postmarket-2026-12-10, premarket-2026-12-09, premarket-2026-12-08) look nothing like a one-name chart story. Visual receipt:
  `studio/carousels/midday-2026-12-14/recent.jpg`.
- `python3 engine/schedule.py art taste midday-2026-12-14` → `studio/carousels/midday-2026-12-14/taste-sheet.jpg` + `taste.json`
  (127 pictures, 126 bookmarks, 31 used).
- `python3 engine/film_style.py suggest midday-2026-12-14 --carousel` → `studio/carousels/midday-2026-12-14/film-style.suggest.json`
  (top: Caption News / Edit & Documentary, story "price-move") — director's call, not mine.
- `python3 engine/motif.py ledger` → last two posts used round/no-round style motifs; no numeral-bleed box motif in the last two.

## Pop-culture
`python3 engine/popculture.py offer` returned **no cues** (shelf empty) → `popculture.json` = `{"cue": null, "why": "shelf empty"}`.

## Open items for the planner
- H1 figures (5.5 % revenue, 15.9 % PAT, ₹961.6 cr, ₹106.5 cr, margin lines) are **Mint-only** after NSE/BSE refused. Planned around with
  the two-source Q2 pair, but the slide-5 layer now reads "+30.4 % profit on +9.5 % revenue (Q2)" instead of the H1 contrast. Say if you want
  the H1 sentence restored (needs a primary filing URL).
- Box ceiling: analyst ₹625 vs Yahoo intraday high ₹635 (19 Nov). Storyboard says "₹511–635"; swap to ₹625 if you want the analyst's round level.
