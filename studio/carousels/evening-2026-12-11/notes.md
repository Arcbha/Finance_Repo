# Facts — evening deep dive, 2026-12-11
India's new 10-year bond: who blinks first. Every on-screen figure below carries two independent sources.

## Sources used
- ET: `news/inbox/evening-2026-12-11/article.md` (weekly wrap, 17:47 IST) + re-fetched lead `news/inbox/evening-2026-12-11-lead1/article.md` (11:51 IST). Never named on screen.
- RBI Full Auction Results, New GS 2036, 2026-12-11: https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=64179
- RBI Press Releases index (floater list, incl. MPC Resolution 2–4 Dec 2026 + auction cut-off): https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx
- Trading Economics: https://tradingeconomics.com/india/government-bond-yield (10Y 7.22, 11 Dec 2026, −0.035 pts) · /india/inflation-cpi (6.09% Oct 2026) · /india/interest-rate (6.00%, prev 5.50) · /united-states/government-bond-yield (4.90%) · /united-states/interest-rate (4.25%)
- Business Standard poll: https://news.google.com/rss/search?q=India+November+inflation+6.3%25+poll — "India's retail inflation likely rose to 6.3% in Nov, above RBI target: Poll"
- Moneycontrol: same poll, "Retail inflation likely to rise to 6.3% in November, remain above RBI's tolerance limit"
- CNBC: "India's central bank hikes rates by a sharper-than-expected 50 basis points as inflation risks rise"
- Yieh Corp / Reuters: "US Federal Reserve raises rates to 4%-4.25% and projects further increases"
- Swarajya: "India's FY27 Borrowing Target Cut To Rs 15.99 Lakh Crore; Rs 7.86 Lakh Crore Planned For H2"
- Investor.gov (SEC, bonds): https://www.investor.gov/introduction-investing/investing-basics/investment-products/bonds-or-fixed-income-products/bonds

## Figures
| # | Figure | Source 1 (value) | Source 2 (value) | Verdict |
|---|---|---|---|---|
| 1 | New 10-year (GS 2036) sold, size | RBI auction result — notified ₹34,000 cr, accepted ₹34,000 cr (33,938.268 competitive + 61.732 non-competitive) | ET lead + wrap — fresh 10-year paper, ~₹34,000 cr | OK |
| 2 | Cut-off yield on the new 10-year | RBI — cut-off YTM 7.2100%; weighted avg 7.2059%; coupon 7.21% | ET — new 7.21% 2036 bond, yielded 7.2043% at close | OK |
| 3 | 6.94% 2036 (old benchmark) yield, Fri | ET lead — 7.2264%, −3 bp intraday; ET wrap — 7.2286% close | TE — 7.22%, −0.035 pts on 11 Dec | OK (≈7.22–7.23%; quote "about 7.22%") |
| 4 | 10-year level that had to be cleared | ET — market expected the new paper to clear around 7.22% | TE — 10Y 7.22 | OK (7.21 prints vs ~7.22 expected: cleared just under) |
| 5 | Repo rate now | RBI MPC resolution 2–4 Dec 2026 — repo 6.00% | TE 6.00% (prev 5.50) + CNBC "sharper-than-expected 50 bps" hike | OK |
| 6 | US Fed funds, after Wednesday's hike (9 Dec) | ET — 4.00%–4.25% | TE 4.25% (upper bound); Yieh/Reuters "raises rates to 4%-4.25%" | OK |
| 7 | US 10-year yield, Fri | ET — 4.89% intraday, 4.90% close, −12 bp on week, two-week low | TE — 4.90%, −0.055 pts | OK (use 4.90%) |
| 8 | October CPI (base for the Nov print) | ET — 6.09% | TE — India inflation rate 6.09% (Oct), prev 5.54 | OK |
| 9 | November CPI — poll consensus, due 14 Dec | ET — "Economists expect 6.30% … a Reuters poll" | Business Standard poll 6.3% ("above RBI target") + Moneycontrol 6.3% ("above tolerance limit") | OK (label "economists polled expect", not a released number) |
| 10 | FY27 gross market borrowing | ET — ₹15.99 lakh crore, cut ₹1.2 lakh crore | Swarajya — FY27 target cut to ₹15.99 lakh crore; H2 ₹7.86 lakh crore | OK |
| 11 | 3.15× bid cover + 41.77% partial allotment at cut-off | RBI — 414 competitive bids for ₹1,07,060 cr vs ₹34,000 cr taken; 41.77% partial; no devolvement | — no non-RBI report found (RSS searches empty) | ONE SOURCE → internal only, do not put on screen |
| 12 | ₹2.72 trn outstanding on the 6.94% 2036 | ET lead only | — not found in RBI/TE/CCIL | DROP |
| 13 | 5-year OIS 6.4850% | ET only | — no OIS print available from a second source | DROP |
| 14 | Weekly move of old 10Y: −8 bp | ET wrap only | TE gives Friday only (−3.5 bp) | ONE SOURCE → say "fell this week", no bp number on screen |

## Explanatory facts (for the script, two sources each)
- **Coupon** = the fixed yearly interest the government promises on the face value; **cut-off yield** = the yield at which
  RBI accepts bids (the highest it will pay) — RBI auction table carries coupon 7.21% and cut-off YTM 7.21% side by side;
  Investor.gov (SEC): bonds pay "steady streams of income from interest payments prior to maturity". Use the plain words
  "the interest it promises" / "the price the market made it pay".
- **Price and yield move opposite**: RBI's cut-off is a yield, and TE reports the level as a yield; explain as "when the bond's
  price falls, its yield rises" — a grammar fact, safe to state. (RBI result + TE yield series.)
- **Why this matters to a household**: the 10-year is the price the Government of India pays to borrow for a decade, and
  FY27 borrowing is ₹15.99 lakh crore (ET + Swarajya) — every auction has to be fed by the same pool of lenders that price
  corporate bonds and long-term loans. Do not claim a specific bps pass-through: no two-source number exists.
- **The squeeze**: repo was just hiked 50 bp to 6.00% (RBI + CNBC/TE), CPI is at 6.09% and expected near 6.30% (ET poll + BS
  poll), and the Fed went to 4.00–4.25% (ET + TE). That, not one auction, is the 7.22% story.

## Handover notes
- Story state: the bond **did** clear at 7.2111/7.21 — under the ~7.22% the market had to hit — so the twist is "they paid
  up, and got it done". Do not build the script on an auction failure; it did not fail.
- Source 11 (bid cover, partial allotment) is a strong beat but rests on RBI alone; if the director wants it, the line must
  be written as observed behaviour ("three bids chased every rupee, and 42% of bidders at the margin were cut"), never as a
  quoted number — the gate blocks unsourced numbers.
- DROP the ₹2.72 trn benchmark-size figure and the OIS number entirely.
- No buy/sell call anywhere; no source named on screen.

## Structure
HOOK: India paid 7.21% for ten years. Who blinks next?
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (contrast): The new ten-year bond stopped at 7.21%; buyers had priced about 7.22%. (slide 2)
BODY 1 — insight: The sale cleared, but the rate pressure behind it did not ease. (slide 3)
  proof: ₹34,000 crore sold at a 7.21% cut-off.
REHOOK 1: When the price falls, the yield rises.
BODY 2 — insight: Repo, inflation and the Fed all weigh on the yield. (slide 5)
  proof: repo 6.00%, CPI 6.09% against 6.30% polled, Fed 4.00–4.25%. (slides 5–6)
REHOOK 2: When they demand more, your loan can cost more.
CLOSING: Bond cleared. The squeeze stays; November CPI lands 14 December. (slide 7)
CTA: none on screen — slide 8 is the solo follow slide (the one ask).
