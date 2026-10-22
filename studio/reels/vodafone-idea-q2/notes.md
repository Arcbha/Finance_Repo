# Notes — vodafone-idea-q2

## Idea (3 lines)
- **Angle:** the headline sells "up 20% in six months"; the tension is that Vi already gave most of it back — ₹9.55 → ₹15.60 (7 Sep) → ₹11.64 (21 Oct), and both broker targets (UBS ₹14.50, Centrum ₹13) sit below the September high. Q2 FY27 results in mid-November are the open loop.
- **Visual idea:** the stock read like a phone's network UI — a speed-test dial for the price, signal bars for the targets, a cell-coverage hex map as the canvas. The script never says so (T8): it reads plain prices.
- **Signature:** SpeedDial — a speed-test gauge whose needle swings to ₹9.55, ₹15.60, ₹11.64 on the three spoken prices; a peak-hold tick stays at ₹15.60 and the arc the needle gave back glows in loss tone ("round trip" in one frame).

## Techniques (2 cards)
- x-2112030785037594624 (Subtitle play 1): small lead-in + big italic serif ("round trip", "mid-November", "below"); chips around an inset for the targets line — leans on P9, T3, T4.
- x-2110086295242625024 (Motion fluidity): a figure that outgrows its frame → the AGR cut lands in the FieldFigure; skip the racing rows — leans on F19, F22, F15.

## Shot plan (line → shot)
1. "₹9.55. Then ₹15.60. Now ₹11.64." → SpeedDial (reel-local signature), needle lands on each price's end word.
2. "Vodafone Idea's round trip." → HeadlineProof (Mint headline crop from 01.jpg), tags Mint · 22 Oct.
3. "In April, the government cut its AGR bill…" → B-roll full: Sanchar Bhawan (DoT) → FieldFigure, texture `towerwaves` (new), ₹23,649 Cr at valueEnd.
4. "The stock ran to a September peak." → B-roll full: Vi tower + Vi store.
5. "Since then, down 25.4 percent." → StatCard, prices:IDEA_SLIDE (7 Sep → 21 Oct).
6. "Six months on, still up 21.9 percent. The Nifty, down 7.2." → SearchToChart IDEA vs Nifty 50 (21 Apr → 21 Oct), verdict.
7. "Q2 results land by mid-November." → B-roll full/cameo: Abhijit Kishore (Vi CEO), name tag.
8. "UBS targets ₹14.50. Centrum, ₹13. Both sit below the September high." → SignalBars (reel-local): four signal bars = ₹11.64 now / ₹13 Centrum / ₹14.50 UBS / ₹15.60 Sep high (dashed); a level line from the peak shows both targets under it.
9. "November decides the next leg." → EndBrand.
Look: theme ember (previous reel noir); captions play, camera phrase, rotation serif/karaoke/wipe/chips; background `cell-coverage` (new).

## Sources & spoken numbers
- Closes (NSE bhavcopy + Yahoo, identical): IDEA 21 Apr 2026 ₹9.55 · 7 Sep 2026 ₹15.60 · 21 Oct 2026 ₹11.64; Nifty 50 21 Apr 24,576.60 · 21 Oct 22,811.35. 22 Oct excluded: the article was published at 10:57 IST, mid-session, so 21 Oct is the last full close.
- AGR: DoT communication dated 30 Apr 2026 finalised dues at ₹64,046 Cr vs ₹87,695 Cr provisional, a ₹23,649 Cr cut — Free Press Journal, Analytics Insight, Sahi.
- Targets: UBS ₹14.50 (Neutral), Centrum ₹13 (Neutral) — Business Today 5 Oct 2026 + Mint 22 Oct 2026.
- "Q2" = Q2 FY27 (Jul–Sep 2026 quarter); results date not announced, market expects mid-November (Mint 22 Oct 2026).
- Not used (single source): Sumeet Bagadia's stop-loss ₹10 and targets ₹14/₹16; ICICI Sec ~10 lakh subscriber adds; ₹45,000 Cr capex (two sources, but cut for length).
- Mint article URL not found (livemint blocks search here); screenshots 01–02 stand in for it.

## Phase B (visual, estimated timings)
- Script trim for length (32.5 → 31.0 s est.): "crore rupees" → "crore", "Six months on, still up 21.9 percent" → "Six months: still up 21.9", "Both sit below" → "Both below", break 0.65 → 0.55. Spoken numbers unchanged.
- Shots: SpeedDial (local, 0–4.8) → HeadlineProof → FieldFigure/towerwaves (AGR ₹23,649 Cr) → StatCard (−25.4% since 7 Sep) → SearchToChart (IDEA +21.9% vs Nifty −7.2%) → SignalBars (local, 22.2–31.4) → EndBrand. Reel-local share ≈ 42%.
- B-roll (full, colour): North Block "Government of India" 7.3–10.0 · Vodafone/Idea store, New Delhi 11.8–14.2 · phone call at a market stall 20.4–23.5 · man on phone 29.4–31.3 → ≈10.1 s of 33.1 s (≈31%).
- Photo sources (Flickr): north-block https://www.flickr.com/photos/ (id 48037456816) · Vodafone/Idea store in Zamrudpur https://www.flickr.com/photos/noahax/14553871558/ · phone-market id 26702173960 · phone-wall id 52300332786. Python urllib got HTTP 429 from live.staticflickr.com while curl got 200, so three files were curl-downloaded and ingested via assets.py from file://, then sources.json and asset-ledger.json source fields were rewritten to the Flickr URLs.
- Not used: Abhijit Kishore (CEO) — press photos top out at 1262×710 (Outlook Business), below the 1200 px short side (P4). Vi 5G sign (Deccan Herald) only 600 px. Outlook "vodafone" lobby image is AI-generated (filename ChatGPT-Image…) — rejected.
- Headline: assets/headline.png = 01.jpg cropped to headline + standfirst (AI hero image excluded), upscaled 2.5× (source is only 436 px wide, so it may look soft — builder to judge on the still).
- Watch on stills: SpeedDial peak label position at the 15.60 tick; SignalBars value labels vs the inset move at "fourteen"; ghost "round trip" over HeadlineProof.

## Critic loop 1 (director items)
- FieldFigure → AgrField (local, towerwaves texture): ₹23,649 Cr counts on its words, then "₹87,695 Cr → ₹64,046 Cr" (figures:AGR_DUES) with the old bill struck.
- StatCard + SearchToChart → SpeedResult (local): speed-test result rows — "Since the high" −25.4% (IDEA_SLIDE), then "Vodafone Idea" +21.9% vs "Nifty 50" −7.2%, all computed from prices.json; plain labels, no verdict chips. Whip on "Six" dropped (no shot change there); punch 0.08 on "Nifty" (snap before the Nifty count starts on "down").
- broll[3] phone-wall → photo-mast (red/white lattice telecom mast, portrait, Flickr 31622977571). broll[1] gets a second photo on "September": Vodafone Store street front with auto-rickshaws (Flickr 16112985239) — fills the 11.8 s gap with a real event. Both curl → file:// → assets.py (urllib 429), sources rewritten to the Flickr URLs.
- Ghosts: + "ran"; "below" band removed. SpeedDial: "₹15.60 · 7 Sep high" label now appears only once the needle leaves the high.
