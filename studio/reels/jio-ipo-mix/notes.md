# Notes — jio-ipo (Phase A)

## Variant "mix" (paper theme): angle, visual idea, signature
- **Angle:** the headline is a superlative, but the ticket is small. "Biggest", "EVER", "just" and "own" carry the feeling, and the figures stay in the shots. The tension: a record ₹30,213 Cr issue that sells just 2.9% of Jio.
- **Visual idea:** a front page being marked up in marigold. Proof comes first: the Mint lead line is highlighted on "goes public". Subtitle play sets the spoken words in newsprint type, with small sans lead-ins and large italic emphasis. Each figure then lands on its own surface, and the reel closes on the Jio mark with the retail dates.
- **Signature moment:** on "EVER" the Jio tile drops onto the IPO leaderboard as a huge ghost "EVER" fills a marigold band behind it, and a 0.14 camera punch lands on the same word. It is a banner headline written by the voice, built only from the library (Dock + captions.ghosts band + moves.punch).

## Variant techniques (2 sheets: x-2112030785037594624 subtitle play, x-2111713640881778688 product-launch label; chosen for the most contrast with the original's two cards)
- Subtitle play (small lead-in, big italic word) → `captions.style: "play"`, with emphasis moved off the numbers and onto the feeling words. Leans on F16 (an event on every spoken word) and V9 (one accent per line). It contradicts F9/F7 by design, and the engine now supports it.
- Ghost word on colour band → `ghosts: EVER (band)` at the signature, and `RETAIL` (no band) behind the closing logo as a bookend. Leans on F22 and F19 (the ghost lands on its spoken word).
- Camera punch-in/pull-out → `moves`: punch on EVER, whip on "Yet" (the turn into the field), pull on "13,428" (the reveal), slow push on "Retail". Only 4 moves, so it stays within F13 (one deliberate move) and V7.
- Label pair around a mark (product-launch card): this can't be built yet. The stand-in is PhotoHero with caption + label, and the request is FlankLabel in studio/requests.md.
- From the other two cards: the oversize opener is kept as a hook (not the signature this time), and the marker swipe goes on the HeadlineProof highlight.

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

## Phase B — variant mix (visual, estimated timings, theme paper)
| # | Line | Shot | Anchors (estimate) |
|---|---|---|---|
| 1 | ₹30,213 Cr. | OpeningFigure `oversize`, figures:JIO_ISSUE | value 0.35 · valueEnd 1.54 |
| 2 | Jio Platforms goes public. | HeadlineProof (proof first): Mint lead line "Jio Platforms' IPO will open", highlight [76,350,412,48], tags "Mint · 19 Oct" / "Fresh issue" | in 1.89 · tags 2.25/2.91 · highlight 3.23 |
| 3–4 | India's biggest IPO, EVER. / It breaks Hyundai's 2024 record. | Dock + ghost EVER band + punch (signature) | newcomer 5.35 · squeeze 6.57 · metric 7.03 · drain 8.35 |
| 5 | Yet it sells just 2.9% of Jio. | FieldFigure (one step, marigold field), whip on "Yet" | in 8.75 · value 9.92–10.09 |
| 6 | One lot: 12 shares, ₹13,428. | NumberStack LOT + MIN_BID, pull on 13,428 | 11.06 · 11.80/12.77 |
| 7 | RIL holders get their own ₹2,500 Cr quota. | EntityCard RIL typed | letters 14.27 · sub 15.70 · tag 17.03 |
| 8–9 | Since the price band, RIL is up 2.3%. The Nifty, 1.2%. | SearchToChart (morph), RIL vs Nifty | 17.66 → strike 21.88 |
| 10–11 | Anchors bid today. / Retail gets October 21 to 23. | PhotoHero logo-jio, caption "Anchors bid · 19 Oct", label "Retail · 21–23 Oct" on "October", ghost RETAIL, push | in 22.58 · label 24.41 · sheen 25.63 |
| end | | EndBrand (sweep) | 26.87 |
- The largest gap between content events is 1.49 s. Every at.in is in spoken order. 9 shots, 28.6 s, voice end 26.87 s.
- The split could not be built: SplitFigure caps chips at 6, and an honest split needs 12 × ₹1,119 = ₹13,428. Six chips would show a false sum, so NumberStack stands in. The request is in studio/requests.md.
- Script changes (no spoken number changed): emphasis moved to *public*, *_record*, *just*, *One*, *own*, *^up*, *today* and *Retail*, and taken off the figures. Line 7 now reads "get their *own* ₹2,500 Cr quota" (it adds "their own"). The estimate is 26.5 s and script_check passes.
- Weak lines: none need a cut at 26.9 s. "Anchors bid today." is still the first cut if the real take runs long, and PhotoHero would then come in on "Retail".
