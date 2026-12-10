# Desk pass — picks, postmarket-2026-12-10

**Verdict: PASS with 3 changes** (all applied in `notes.md` / `meta.json`). The five picks are the right eight
slides: one event, why, what moved, which stocks, what to watch. No slot is a summary, nothing sells, nothing
repeats the 9 December post ("Nifty stood still. Underneath, the money split.") — today's subject is different
because the *evidence* is different (the Fed's 2027 dots, India's close, SAIL's OFS).

| pick | useful today | fresh | balanced | sourced | safe | verdict |
|---|---|---|---|---|---|---|
| 1 Fed hikes, India's close falls | 2 | 2 | 2 | 2 → fixed | 2 | **keep** — first Indian close after a Fed night is the post-market's job. Sensex re-based, see change 2 |
| 2 why it fell: IT and metal sold, banks held | 2 | 2 | 2 | 2 | 2 | **keep** — Bank Nifty, VIX and all four sector %s now two-sourced; Reliance/JSW re-based |
| 3 SAIL OFS | 2 | 2 | 2 (stock-specific) | 2 | 2 | **keep** — best single slide in the set; "diluted" wrong, see change 3 |
| 4 Encube, HPL Electric, PC Jeweller, NSE, SpiceJet | 1 | 2 | 1 | 2 | 2 | **keep, lowest score** — a grab-bag: the listing pop and HPL are the day's stories, NSE's ₹6-lakh-crore market cap is context, not news. Do not let it grow to a seventh item |
| 5 flows, Asia, rupee, Brent, tomorrow | 2 | 2 | 2 | 2 → fixed | 2 | **keep** — but no 10 December flow figure exists, see change 3. Keep "the same three forces decide whether the Nifty holds 25,700" as *what to watch*, never as a call |

Scores: 0 = fails, 1 = weak, 2 = strong (desk playbook, five criteria).

## Change 1 — NSE's official snapshot is now the second source (figures cleared for screen)

`archives.nseindia.com/.../ind_close_all_10122026.csv` is still 404, but **`nseindia.com/api/allIndices` answers
with the 2026-12-10 15:40 snapshot** and returns every index to the paisa. Yahoo prints and NSE agree exactly, so
the "Yahoo-only" flag is dead for all of these. **Cleared for screen, two sources each:**

- Nifty 50 **25,719.45, −243.90, −0.94%**
- **Nifty Bank 63,869.55, −426.40, −0.66%** (was Yahoo-only)
- **India VIX 14.52, +0.48%** (was kept off screen — now on)
- Nifty IT **−1.85%** (34,495.10) · Nifty Metal **−1.62%** (11,744.85) · Nifty Auto **−0.08%** (28,235.90) ·
  Nifty PSU Bank **−0.09%** (9,790.10) — all four sector %s were Yahoo-only, now NSE-confirmed

**Kept off screen, decided per figure:**

- **Breadth counts.** NSE's 15:40 header says 2,625 up / 6,947 down / 6 unchanged (whole exchange); ET's intraday
  line said 1,500 / 964 / 157 (cash-EQ, mid-session). Two different universes, neither close-dated and
  two-sourced → no count on screen. Words only: "more NSE stocks fell than rose."
- **10-year G-sec 7.27%** — one source, still off screen.
- **FII/DII for 10 December — does not exist.** NSE's `/api/fiidiiTradeReact` newest row is 09-Dec-2026
  (FII/FPI +₹3,412.23 cr, DII −₹654.44 cr). No 10 Dec flow figure may appear in any form. The 9 December print is
  now *two*-sourced (NSE + niftytrader, per premarket-2026-12-10 CUTS #2) and may go on slide 7 **only labelled
  "Wednesday 9 December"**, alongside a plain line that today's provisional numbers were not out at the close.

## Change 2 — where a feed and the outlet disagree, the two agreeing feeds win

- **Sensex: 83,968.29 / −544.16 / −0.64%** (Yahoo ^BSESN and TradingView BSE:SENSEX identical, off Wednesday's
  84,512.45). ET's copy says 83,840 / −673 / −0.80% and ET's own headline says 694 points — an outlet disagreeing
  with itself by 21 points is the weaker source, and these same feeds reproduce NSE's Nifty and Nifty Bank to the
  paisa, so they are not lagging today. **ET's 83,840 line is off screen; do not mix the two.**
- **Reliance Industries 3.48% and JSW Steel 3.21%** down (₹1,278.80 / ₹1,315.00, both feeds identical), not ET's
  "about 4% each". **Mphasis −2.57% and Coforge −1.89%** added: these are the 2–4 listed dollar-earners the macro
  rule needs on the slide that explains *why* tech fell, with the P&L line beside them (they are paid in dollars by
  US clients, so a higher-for-longer dollar rate clips both the demand and the rupee value of that revenue).

## Change 3 — copy fixes in the picks

- **SAIL: "existing shareholders were diluted at a discount" is wrong.** An OFS sells the government's own shares;
  no new shares are issued and the company receives nothing. Replaced with: the government offered part of its own
  holding below the ruling price, so a large block came into the market and the price fell to meet it; the company
  itself took in no money.
- Flows line on slide 7 amended as in change 1; the SAIL numbers themselves (OFS 7%, ₹4,279 crore, floor ₹148,
  ~9% discount, close ₹158.74 / −2.2% off ₹162.25) stand, feed + outlet.

## Notes for the build (not changes)

- Cover: do not re-use the morning post's framing ("The Fed hiked. Asia bought anyway."). The post's tension is
  India's close — Fed's 2027 dots hitting dollar-earning tech — not the hike itself.
- Slot 3 carries the named companies **first**, then the cause; "if you hold this stock" language is banned.
- Encube: ₹657 issue, NSE ₹945 (+43.8%), BSE ₹950 (+44.6%), high ₹970 (+47.6%), market cap ₹28,968 crore — keep the
  two-exchange pair so the pop reads as a listing gain, not a trade.
- KOSPI: ET 5,355.56 (+1.80%) vs Yahoo 5,351.09 (+1.71%) differ → on screen use "up about 1.8%", not two decimals.
- `article.md` §2 still prints ET's 83,840 / −673 / −0.80%; **notes.md supersedes it** for artwork (desk did not
  edit the article, per brief).
