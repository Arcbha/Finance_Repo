# Notes — evening-2026-12-15 (carousel) · stage: facts

**Story:** Evening deep dive, 2026-12-15: Bima Sugam goes live — who loses the middle?
**Candidate:** c1 (lens: sector) from `news/deepdive/2026-12-15/evening.json`
**Status:** facts verified. No slides, no art built (next stage).

## Lens
Sector. Everyone reads this as "cheaper insurance for you". The story is who loses the middle: for decades the agent sold the policy and earned the commission; from today the quotes of 18–19 insurers sit side by side on one screen anyone can open. But it opens with motor cover for brand-new vehicles only — used cars, renewals, health and life are not there yet — and the one listed internet insurance seller, Policybazaar's PB Fintech, was marked down on the day. The read is distribution economics.

## Stake (one line)
The agent's commission — and the commission-funded distribution machine every insurer and the listed aggregator were built on — is what is being tested, not just the price of a policy.

## Last line (working, for the script stage)
"Cheaper insurance is the easy headline. The harder question is whether the person who held your hand at claim time was ever free." → to be sharpened in the script; no buy/sell call anywhere.

## Facts table

| # | Figure | Value | Source 1 | Source 2 | Status |
|---|---|---|---|---|---|
| 1 | Go-live date / mode | Live 15 Dec 2026, beta | Livemint (15 Dec, 18:36 IST) | Moneycontrol (15 Dec) | **verified** |
| 2 | Beta scope | Motor insurance only; health and life listed "coming soon" | Livemint (15 Dec) | Moneycontrol (15 Dec) | **verified** |
| 3 | Motor scope | Private cars and two-wheelers | Livemint (15 Dec) | eletsonline (23 Nov 2026) | **verified** |
| 4 | Vehicles not covered yet | Used cars / renewals "expected to be added next" | Livemint (15 Dec) | — | as reported (single outlet) |
| 5 | Insurers on day one | Around 18–19 general insurers, third-party + own-damage | Business Standard (14 Dec) | Moneycontrol (15 Dec, line: "Around 18-19 general insurers are expected…") | **verified** |
| 6 | New motor framework | IRDAI four-tier (four-layer) motor framework takes effect 15 Dec 2026 | Livemint (15 Dec) | Moneycontrol (15 Dec) · Business Standard (14 Dec) | **verified** |
| 7 | Platform operator + capital | Bima Sugam India Federation: ₹500 cr authorised capital, ~₹310 cr paid-up | Business Standard (14 Dec) | Moneycontrol (15 Dec) | **verified** |
| 8 | Technology partner | Protean eGov Technologies | Business Standard (14 Dec) | Moneycontrol (15 Dec) | **verified** |
| 9 | Platform fee | Up to 5% of premium, paid to Bima Sugam; whether insurer or customer bears it is not yet decided | Livemint (15 Dec, quoting R. Balasundaram, advisory board member) | eletsonline (23 Nov 2026, "insurers pay a 5% platform fee") + theinsurancereporter ("Fees Capped at 5%") | **verified** (the "up to" and "who bears it" detail is Livemint only) |
| 10 | Commission on platform policies | No agent or broker commission on policies bought on the platform | eletsonline (23 Nov 2026, citing ET Now) | — (not restated in 15 Dec reports) | as reported (single outlet chain) — do not put a number on screen |
| 11 | PB Fintech close, 15 Dec 2026 | ₹1,206.40 | NSE bhavcopy (POLICYBZR, EQ, 15-Dec-2026) | Yahoo Finance POLICYBZR.NS | **verified** (identical to the paisa) |
| 12 | PB Fintech prev close (14 Dec) | ₹1,236.60 | NSE bhavcopy 14-Dec-2026 | Yahoo .NS | **verified** |
| 13 | PB Fintech day move | −₹30.20, −2.44% | NSE bhavcopy | Yahoo .NS | **verified** |
| 14 | Nifty 50 close, 15 Dec 2026 | 25,900.60, −30.90 (−0.12%) | NSE ind_close_all_15122026.csv | Yahoo ^NSEI | **verified** (benchmark) |
| 15 | Wait for the launch | Platform first proposed 2022; Jan 2023 target; deadlines missed June 2024, Aug 2024, April 2025, mid-2026 | Business Standard (14 Dec) | eletsonline (23 Nov 2026: "first proposed in 2022 with a January 2023 target", "wait of almost four years") | **verified** (two outlets, different phrasings) |

### Numbers NOT to use on screen
- **"PB Fintech closed at ₹1,200.70, down ₹28.80 (2.34%)"** — the Livemint text carries this, but the NSE bhavcopy and Yahoo .NS both give **1206.40** (prev 1236.60, −30.20, −2.44%). Publish the exchange-verified number only. Do **not** write "closed at ₹1,200".
- "600+ insurance products" and product-catalogue counts: not in either fetched article — unverified, do not use.
- "PB Fintech fell 2.5%": Market wire headlines on 15 Dec carried "PB Fintech shares fall 2.5% as Bima Sugam goes live" — direction agrees with the verified −2.44%; use the verified figures above.

## Prices
Verified and saved to `prices.json`:
- POLICYBZR (NSE, EQ): 11 Dec 1231.70 → 14 Dec 1236.60 → 15 Dec 1206.40 (NSE and Yahoo .NS agree on both 14 and 15 Dec).
- NIFTY 50: 14 Dec 25931.50 → 15 Dec 25900.60 (−0.12%).
- Day move: −30.20 / −2.44%. NSE exchanges were open on 15 Dec 2026. No estimate used anywhere.

## A chart is possible
PB Fintech's close verifies on both venues, so a one-day price beat (1236.60 → 1206.40, −2.44%) is available to the director if wanted — single point pair, no multi-day series needed.

## Sources (for the internals only — never name or show any outlet on screen)
- Livemint (15 Dec 2026): https://www.livemint.com/insurance/bima-sugam-goes-live-will-indias-new-insurance-marketplace-make-buying-policies-easier-11797335926703.html → `news/inbox/evening-2026-12-15/article.md`
- Moneycontrol (15 Dec 2026): https://www.moneycontrol.com/banking/bima-sugam-portal-goes-live-in-beta-mode-with-motor-insurance-article-14104522.html → `news/inbox/evening-2026-12-15/moneycontrol.md`
- Business Standard (14 Dec 2026): https://www.business-standard.com/finance/insurance/bima-sugam-likely-to-launch-motor-insurance-with-18-19-insurers-on-dec-15-126121401266_1.html → `news/inbox/evening-2026-12-15/business-standard.md`
- eletsonline BFSI (23 Nov 2026): https://bfsi.eletsonline.com/bima-sugam-motor-insurance/
- The Insurance Reporter (Nov 2026): https://theinsurancereporter.com/bima-sugam/bima-sugam-to-go-live-in-4-to-6-weeks-with-fees-capped-at-5/
- NSE bhavcopy 15 Dec 2026: https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_15122026.csv
- NSE bhavcopy 14 Dec 2026: https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_14122026.csv
- NSE index close 15 Dec 2026: https://nsearchives.nseindia.com/content/indices/ind_close_all_15122026.csv
- Yahoo Finance chart JSON: POLICYBZR.NS, ^NSEI (close 2026-12-15)
- Note: bimasugam.co.in returned HTTP 403 (geo-blocked from this runner) — no on-site facts were taken from it.

## Notes / caveats for the script stage
1. **"No commission" is the engine of the story but it rests on one chain** (eletsonline citing ET Now, 23 Nov). Phrase it as "policies sold on the platform carry no agent or broker commission — insurers pay it a platform fee of up to 5% instead", and do not attribute a number to commission earnings. The 5% is verified on two independent outlets (Livemint + eletsonline/theinsurancereporter).
2. **"Up to 5%"** — the cap, and the open question of who bears it (insurer or customer), are Livemint-only detail; the cap is corroborated. Say "up to 5%".
3. **Day-one insurer count is "around 18–19"** — keep the hedge. Do not write a hard "19 insurers".
4. **Beta scope** — motor only (verified); new private cars and two-wheelers (verified); renewals "expected next" (Livemint only — say "not yet" rather than promising a date). Health and life are shown as "coming soon" — say "not yet", do not put a date.
5. **PB Fintech is the one listed name.** Day move verified at −2.44%. Do not say "crashed" (a 2.4% fall in a −0.12% market is relative, not a crash). The benchmark makes it a ~2.3-point underperformance — safe to say "fell more than twice as much as the Nifty" (2.44 vs 0.12).
6. **No buy/sell call.** Nothing about PB Fintech's valuation, targets or the Federation's numbers should be framed as investment advice.
7. **Never name the outlet** on any card or in narration. Attribute in narration only as "reports say / the regulator's four-tier framework / insurance regulator" (IRDAI is the regulator's name — allowed as an institution; unless the director treats "IRDAI" as permitted — it is a public institution, not a news source).
8. Not-a-repeat: no deep dive in the last 7 days touched insurance / IRDAI / Bima Sugam (per evening.json c1). Angle and last-line must be checked against `studio/ledger/storyteller.json` in the script stage; ledger check to be run once the reel/carousel folder/script exists.

## Verification status summary
- Verified figures: 12 (rows 1, 2, 3, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15 → 13 rows).
- As reported, single outlet: rows 4, 10 — phrase with hedges, no numbers on screen.
- Dropped: "closed at ₹1,200.70 / −2.34%" (contradicted by NSE + Yahoo); "600+ products" (no source found).

## Remaining steps (next stages)
- Script stage: brief → last line → 3 hooks → beats → `## Structure` map → AV script + Narration; ledger check `python3 engine/ledger.py check evening-2026-12-15`; self-score in notes.md.
- Director: build slides/art from this notes.md; a PB Fintech one-day beat is possible from prices.json.
- Audit: `python3 engine/audit_digest.py evening-2026-12-15` after the build.
