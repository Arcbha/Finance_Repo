# Notes — jio-ipo (Phase A)

## Angle · visual idea · signature
- **Angle:** the biggest number in Indian IPO history shrinks, shot by shot, to the one line a retail investor actually pays: ₹30,213 Cr, a 2.9% sliver of Jio, then ₹13,428 for one lot.
- **Visual idea:** "record to receipt". Each shot's figure gets smaller and closer to the viewer's wallet: oversize issue size, then the leaderboard Dock, then the 2.9% stake card, then the one-lot NumberStack, then the RIL quota, then the RIL vs Nifty verdict.
- **Signature moment:** OpeningFigure `oversize`. "₹30,213 Cr" enters too big for the frame, bleeding off both edges, then settles to 300px on "rupees". The number literally won't fit, just as the issue doesn't fit the old record. It is built from the library, so no SIGNATURE REQUEST.

## Techniques (2 cards)
- `x-2110086295242625024` · **Oversized figure overflows the frame** → OpeningFigure `oversize: true` on the hook. Leans on F22 (hardest figure first) and F8 (settles to the 300/450 opening figure).
- `x-2111659324254900224` · **Headline typed on the voice** → EntityCard `letters: "RIL"`, typed on the spoken R-I-L. Leans on F19 (typed letters land on their own word).
- `x-2111659324254900224` · **Marker swipe under key words** → HeadlineProof highlight drawn on "October 21" in Mint's lead paragraph. Leans on F23. Its **slide swap every 1–2s** cadence backs V8/F16: one line, one shot, about 10 shots.
- Skipped: the racing word rows (they break F13/F15) and the slab glitch wipe (it breaks F17: zero hard cuts).

## Planned shot per line
| # | Line | Shot | Anchor idea |
|---|---|---|---|
| 1 | ₹30,213 Cr. | OpeningFigure `oversize`, value figures:JIO_ISSUE, subject "Jio Platforms IPO" | value on "30,213", valueEnd end:rupees#1 |
| 2 | Jio Platforms goes public. | PhotoHero logo-jio (focusPull), label "Reliance's digital arm" | in word:Jio#1, label word:public |
| 3–4 | India's biggest IPO, EVER. / It breaks Hyundai's 2024 record. | Dock: players Paytm · LIC · Hyundai, newcomer **Jio**, tag "New No. 1", metric "Hyundai record · ₹27,870 Cr (2024)" | newcomer word:EVER, squeeze word:breaks, metric word:Hyundai's, drain word:record |
| 5 | Yet it sells just 2.9% of Jio. | StatCard (morph from the Jio tile): title "On sale", value figures:JIO_FRESH_STAKE, sub "of a ₹10.3 lakh Cr company" | in word:sells |
| 6 | One lot: 12 shares, ₹13,428. | NumberStack, title "One lot", rows LOT (12 shares) + MIN_BID (₹13,428), sub "at ₹1,119, top of band" | values on 12 / 13,428; valuesEnd end:rupees |
| 7 | RIL holders get a ₹2,500 Cr quota. | EntityCard letters "RIL", sub "Reliance Industries · parent", tag "₹2,500 Cr quota" | letters words:R,I,L; tag word:quota |
| 8–9 | Since the price band, RIL is up 2.3%. The Nifty, 1.2%. | SearchToChart, title "Since the band · 14→19 Oct", query "RIL vs Nifty", series prices:RELIANCE + prices:^NSEI, verdict ["Stock move","Market move"] | query on "price band", send word:RIL#2, bar1End end:2.3, toggle word:Nifty |
| 10–11 | Anchors bid today. / Retail gets October 21 to 23. | HeadlineProof (focusPull), Mint lead-paragraph crop, tags ["Anchors · 19 Oct", "Retail · 21–23 Oct"], highlight on "October 21" | tags words:Anchors,Retail; highlight word:October |
| end | | EndBrand (sweep) | end:<last kept word> |

## Weak lines (for the editor)
- "Anchors bid today." is the first cut if the estimate runs over 32 s. HeadlineProof then rides line 11 alone.
- Line 2 is short (~1.3 s). It can merge into line 3 if the Dock needs more room.

## Prices (RIL vs Nifty)
- Window: 14 Oct close (the band was announced at 8:48 PM IST that evening, per PTI/ThePrint) → 19 Oct close (today, the anchor day). RIL 1,174.60 → 1,202.00 = +2.33%. Nifty 22,622.70 → 22,888.95 = +1.18%. The engine computes these. The script's 2.3% and 1.2% match.
- Reaction day for context: 15 Oct, RIL +3.44% vs Nifty +1.66%. On 19 Oct itself: RIL −0.76%, Nifty −1.11%.
- NSE source: the www.nseindia.com site and API returned 403. Closes come from NSE's own archives instead: `nsearchives.nseindia.com/products/content/sec_bhavdata_full_DDMMYYYY.csv` (RELIANCE EQ close) and `nsearchives.nseindia.com/content/indices/ind_close_all_DDMMYYYY.csv` (Nifty 50). Yahoo: `query1.finance.yahoo.com/v8/finance/chart/RELIANCE.NS` and `^NSEI`. All 8 checks agree exactly (0.00%).
- Corporate actions in the window: none (Yahoo div/split events empty). Traded every session.

## Figures not used (single-sourced or "reportedly")
- ₹2.5 lakh Cr anchor commitments, Allianz/BlackRock/GIC interest: "reportedly", Mint only.
- "$100 bn valuation" and "500 mn customers" (Chokhani's X post): sources give 524 mn (Mar-26 qtr, ETV/ThePrint) vs 533.3 mn (30 Jun 2026, Chittorgarh). Kept off screen.
- Kotak's ₹30,188 Cr vs ₹30,213 Cr: the gap is the employee discount (₹54 × 46,94,835 shares ≈ ₹25.35 Cr). The reel uses the gross ₹30,213 Cr (4 sources).
- Listing date (28 vs 29 Oct) and the RIL quota cut-off (held on 13 vs 14 Oct): sources conflict, so neither is in the script.

## Dock players (names only, no figures on screen)
- Paytm (₹18,300 Cr, 2021) and LIC (~₹20,557 Cr, 2022) are the previous largest IPOs, below Hyundai. The tiles show names only, and the size values are visual ordering.

## Assets
- Article: Mint URL above. Logos: Jio (hero, line 2) and Reliance Industries (backup for line 7). Photo: Mukesh Ambani cutout, an alternative hero for line 2 if the editor prefers a person. The source URLs are recorded by engine/assets.py.

## Phase B (visual, estimated timings)
- Compile blocked only by the missing `assets/logo-jio.png` (shot 2, PhotoHero). Re-run `python3 engine/compile.py jio-ipo` once engine/assets.py has fetched it. A test compile without that one shot passed (8 shots, 28.0s, every at.in in spoken order); that test build was deleted.
- HeadlineProof highlight: not the headline.json rect (first headline line, "Salute Mukesh Ambani", which is never spoken). It uses "October 21" in Mint's lead paragraph, [494, 350, 180, 46] px measured on headline.png, drawn on the spoken "October".
- Dock metric reads "Hyundai's 2024 record" with no figure (P6: no typed number). The ₹27,870 Cr stays in prices.json and off screen.
- StatCard has only an `in` anchor, so 2.9% lands at "just" (9.44s), 0.48s before it is spoken. Landing on the word itself would leave a 1.9s gap after the Dock drain.
- SearchToChart: the script never says "stock move" or "market move", so the verdict and strike sit in the 0.75s break after "1.2%" (21.01 / 21.21 / 21.41). RIL +2.33% vs Nifty +1.18% means about half of the move is market. The editor should check that the verdict reads fairly.
- HeadlineProof: the Retail tag lands at the end of "twenty-first" (25.16), which keeps every gap ≤1.5s. The tag reads "21–23 Oct", so it shows 0.5s before "twenty-third" is spoken.
- `#n` counts occurrences after the shot's start, not from the beginning of the reel. That is why the anchors are `end:rupees` (NumberStack) and `word:R-I-L` (SearchToChart), not #2.
- Weak lines: none need cutting at 26.4s. "Anchors bid today." is still the first cut if the real take runs long.
