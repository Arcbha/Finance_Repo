# Notes — jio-ipo-subtitle (variant of jio-ipo · subtitle play · theme ember)

## Variant: angle · visual idea · signature
- **Angle:** two words carry the story, EVER and *just*. The voice says this is the biggest IPO India has ever had, then admits it sells just 2.9% of Jio and that one lot costs ₹13,428. The record is huge, but the slice on sale is small.
- **Visual idea:** "the voice is the headline". The captions are the protagonist, in `play` style on the ember theme. Each line has one feeling word set big in italic serif (wants, public, EVER, breaks, just, One, own, up, Nifty, today, Retail), and the figures stay small. Under the words sit calm cards, one per thought.
- **Signature moment:** "EVER" as a giant ghost word on the burnt-orange band behind the Jio mark. The captions turn to field colours on the band, and a punch (0.14) lands on the spoken EVER. The Hyundai record card follows and then morphs into the 2.9% card, so the record shrinks to the slice under the ghost "just".

## Variant techniques (1 card: x-2112030785037594624, "Subtitle play 1")
- **Small lead-in, big italic serif word** → `captions.style: "play"`, emphasis moved from numbers to words. It deliberately overrides F9 (plain centred captions) for this variant. It leans on F16 (words land on their spoken time, so caption changes are the content events) and F19.
- **Ghost word on colour band** → `ghosts`: EVER (band), just, Retail. Three is the maximum, and only EVER gets the band, so there is one signature.
- **Camera punch-in / pull-out** → only 3 moves: punch on EVER, pull on "just" (the reveal of 2.9%), and a slow push on "Retail". They lean on F13 (one calm move) and V7. The card's hard cuts are skipped (F17).
- Second card (x-2110086295242625024, used by the original) is not used. The oversize opening was dropped on purpose so that EVER is the only big hit.

## Variant script changes (every spoken number identical: 30,213 crore · 2024 · 2.9% · 12 · 13,428 · 2,500 crore · 2.3% · 1.2% · October 21 to 23)
- L1 "₹30,213 Cr." → "Jio *wants* ₹30,213 Cr.", which gives the hook a word to go big. The figure still lands at 1.0 s.
- L2 "Jio Platforms goes public." → "Reliance's digital arm goes *public*." This avoids saying Jio twice in a row; the Jio mark is on screen.
- L3: the emphasis moves from *biggest* to *EVER* (the ghost word).
- L4: the emphasis moves from Hyundai's (loss tone) to *breaks*.
- L5: the emphasis moves from 2.9% to *just*.
- L6 "One lot: 12 shares, <break 0.2> ₹13,428." → "*One* lot: 12 shares, for ₹13,428." It is now one clause, so the figure no longer sits in a cue with no word to go big.
- L7: "get a" → "get their *own*" (a reserved quota for RIL holders).
- L8: the emphasis moves to *^up*. L9: emphasis on *Nifty*. L10: emphasis on *today*. L11: the emphasis moves from the dates to *Retail*.
- Estimated voice 28.1 s (27.8 s spoken). `script_check` ✓.

## Variant shot plan (estimated timings; 9 shots, 29.8 s)
| Line | Shot | Anchors (resolved) |
|---|---|---|
| Jio wants ₹30,213 Cr. | OpeningFigure (no oversize) figures:JIO_ISSUE | value 1.00 · valueEnd 2.19 |
| Reliance's digital arm goes public. / India's biggest IPO, EVER. | PhotoHero logo-jio, label "Jio Platforms"; behind it the ghost EVER on the band + a punch | in 2.64 · label 4.41 · ghost/punch 6.53 |
| It breaks Hyundai's 2024 record. | StatCard "The record it breaks" figures:HYUNDAI_IPO (₹27,870 Cr, two sources, not spoken) | in 7.74 |
| Yet it sells just 2.9% of Jio. | StatCard morph → "Jio on sale" figures:JIO_FRESH_STAKE; ghost "just" + a pull | in 10.67 · pull 10.77 |
| One lot: 12 shares, for ₹13,428. | NumberStack "One lot": LOT, MIN_BID | values 12.98 / 14.01 · ends 13.68 / 14.80 |
| RIL holders get their own ₹2,500 Cr quota. | EntityCard RIL, tag "Reserved quota" (no typed figure; the caption carries ₹2,500 Cr) | in 15.20 · letters 15.50 · sub 15.76 · tag 16.94 |
| Since the price band… / The Nifty, 1.2%. | SearchToChart morph, prices:RELIANCE vs prices:^NSEI | query 19.10 · send 20.58 · bar1End 21.40 · toggle 21.93 · bar2End 22.61 · verdict 22.66/22.86 · strike 23.01 |
| Anchors bid today. / Retail gets October 21 to 23. | HeadlineProof (Mint, highlight "October 21"); ghost "Retail" + a slow push | in 23.38 · tags 24.17 / 26.86 · highlight 25.64 · push 24.86 |
| end | EndBrand sweep | 28.10 |

## Variant open points
- The PhotoHero holds 5.1 s (2.64–7.74). Its shot events are 2.64, 4.41 and 6.53 (ghost), and the caption words land in between, so no gap is longer than 1.5 s once the captions count. If the editor wants a tighter cadence, "Reliance's digital arm goes public." is the first line to cut.
- The SearchToChart verdict and strike sit in the 0.75 s break after "1.2%". The strike lands 0.37 s before the HeadlineProof focus pull, so re-check that the verdict is readable on the real take.
- The HYUNDAI_IPO figure is on screen but not spoken. It is backed by two sources in prices.json (P6).
- The "Retail" ghost sits behind the HeadlineProof card. If the card hides it in the preview, drop it from `ghosts` (EVER stays the signature).

---
# Original jio-ipo notes (Phase A facts and sources apply unchanged)

## Angle · visual idea · signature (original jio-ipo)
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
