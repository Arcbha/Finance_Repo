# Notes — jio-ipo-netflix (free-hand version of jio-ipo · Phase B visual)

## Angle · visual idea · signature
- **Angle:** the biggest IPO in Indian history is a sliver. ₹30,213 Cr breaks Hyundai's record, yet it is 2.9% of Jio, and your way in is one ₹13,428 ticket.
- **Visual idea:** "the lot tile". One small rounded square = one lot, and the whole reel is built from it: the hook's field fills with thousands of tiles, the record is two tile towers, Jio is a 34 × 34 tile block, your lot is one tile that opens into a ticket, the price verdict is two tile stacks, and the retail window is a row of day tiles.
- **Signature:** `Sliver`. The record-breaking Jio tower collapses into one thin column while the rest of Jio fills in around it, right to left. It is one column of 34 (1/34 = 2.9%), with "2.9%" landing on the word. Then one tile of that sliver flies out and becomes your ticket.

## What's new vs the four previous Jio versions
- Previous versions: the original and camera used the CXMT layout (OpeningFigure → PhotoHero → Dock with a 4th tile → StatCard → NumberStack → EntityCard → SearchToChart → HeadlineProof). The ember/subtitle version stretched word play across the whole reel. The mix version was paper. All of them were a sequence of cards ("Discovery").
- This version has no Dock, StatCard, NumberStack, EntityCard, SearchToChart or OpeningFigure. Six reel-local shots (`shots/*.js`) carry one physical metaphor from start to finish. HeadlineProof moves up to prove the "biggest ever" claim instead of the dates. The price beat becomes a stock-vs-market split inside the stock's own bar. The end pays off the open loop (your ticket drops into the retail window).
- Look: ember theme (the previous reel, jio-ipo-camera, was noir), **plain** captions. The shots carry the reel, not the subtitles. 5 camera moves.
- Pattern breaks (with B-roll, once fetched): 0 s orange field → 2 s B-roll stack (Jio World Centre) → 4 s article → 6.4 s towers → 8.8 s whip + sliver → 11.2 s whip into the ticket → 14.3 s Ambani cameo → 16.6 s stamp slam → 17.4 s verdict → 21.7 s week → 26.4 s end.

## Shot per line
| # | Line | Shot | Anchors |
|---|---|---|---|
| 1 | ₹30,213 Cr. | **LotWall**: the figure oversize (2.3×) on the burnt-orange field, counting, while thousands of lot tiles ripple out; it settles to fit on "rupees" | value word:30,213 · valueEnd end:rupees |
| 2 | Jio Platforms goes public. | LotWall continues: the Jio logo roundel + label land on "Jio", the "Going public" pill on "public" (B-roll stack of Jio World Centre ×3 pending the fetch) | subject word:Jio · public word:public |
| 3 | India's biggest IPO, EVER. | HeadlineProof (focusPull): highlight "making it India's largest" in Mint's standfirst, tags "Fresh issue" / "No. 1 ever" | highlight word:biggest · tags IPO, EVER |
| 4 | It breaks Hyundai's 2024 record. | **RecordTowers**: Hyundai tower (to scale, figures:HYUNDAI_IPO) with a dashed record line; Jio's tiles stack past it, the line greys and is struck on "record" | rise breaks · old Hyundai's · record 2024 · break record |
| 5 | Yet it sells just 2.9% of Jio. | **Sliver** (signature) + whip on "Yet" | reveal sells · value just · valueEnd end:2.9 · sub Jio |
| 6–7 | One lot: 12 shares, ₹13,428. | **LotTicket**: a tile flies out of the sliver and opens into the ticket; 12 share tiles fill on "12 shares"; "× ₹1,119 per share"; ₹13,428 prints in four steps below the perforation (whip on "One") | shares 12 → end:shares · price 13,428 → end:rupees |
| 8 | RIL holders get a ₹2,500 Cr quota. | Same ticket: Mukesh Ambani cameo on R-I-L; a dashed "reserved" outline, then the quota stamp hovers, counts and slams on "quota" (punch) | ril R-I-L · quota 2,500 → end:crore · stamp quota |
| 9–10 | Since the price band, RIL is up 2.3%. The Nifty, 1.2%. | **MoveSplit**: Reliance and Nifty tile stacks to scale (prices:RELIANCE, prices:^NSEI). The Nifty's height is carried across Reliance's bar, so the lower tiles cool to grey ("Market move") and the top stays lit ("Stock move") | bar1 R-I-L → end:2.3 · bar2 Nifty → end:1.2 · verdict end:1.2+0.2 |
| 11–12 | Anchors bid today. Retail gets October 21 to 23. | **BidWeek**: Mon 19 – Fri 23 day tiles. 19 fills on "bid", the retail bracket opens on "Retail", the "Your lot ₹13,428" ticket drops in on "gets", and 21/22/23 light on their spoken dates (push) | bid · Retail · gets · twenty-first, to, twenty-third |
| end | | EndBrand (sweep) | end:twenty-third |

## On-screen figures (all `figures:`/`prices:` references, never typed)
JIO_ISSUE, HYUNDAI_IPO (on screen, not spoken; two sources), JIO_FRESH_STAKE, JIO_MCAP (₹10.3 lakh Cr; two sources), LOT, MIN_BID, PRICE_BAND_TOP (₹1,119), RIL_QUOTA, prices:RELIANCE, prices:^NSEI. The tile counts are drawn to scale: Hyundai is 111 of Jio's 120 tiles (27,870/30,213), the sliver is 1/34 of the block (2.94%), and the Nifty stack is 10 rows against Reliance's 20 (1.18/2.33).
Dates on screen: Mon 19 to Fri 23 Oct 2026 (19 Oct 2026 is a Monday), anchors 19 Oct, retail 21–23 Oct, band 14 Oct. All are from Phase A.

## Weak lines
- None need cutting at 26.4 s estimated. If the real take runs long, cut "Since the price band," first; MoveSplit's title already says it.

## B-roll / assets
- Stack: Commons "Jio World Centre, Mumbai.jpg", "Jio World Centre seen from Gate 11 entrance.jpg", "Dhirubhai Ambani Square, Mumbai.jpg" (all 4000×3000, via --photo-url). Cameo: Commons "Mukesh Ambani Receives CNBC India Business Award, 2007.jpg" (2790×1829, cutout). The Wikidata P18 "Mukesh Ambani.jpg" is only 268×355, so it fails P4.
- **Fetch failed:** upload.wikimedia.org returned HTTP 429 ("retry after 600 s") on all 4 photos across 4 spaced attempts (17:00–17:50). Planned without them: `shotlist.json` has `broll: []`. LotWall carries line 2 itself (the Jio logo roundel on "Jio", a "Going public" pill on "public"), and LotTicket's dashed "reserved" outline carries the R-I-L beat. The B-roll version is saved as `shotlist.broll.json` (stack + Ambani cameo). Once `python3 engine/assets.py jio-ipo-netflix` succeeds, check that the file names match (`photo-<id>.jpg`, cutout name) and copy it over shotlist.json.
- Jio logo: logo-jio.svg/png from the first jio-ipo fetch (sha256 matches). Its sources.json entries were restored by hand after a failed re-run had dropped them.
- Reliance Industries logo: no SVG or ≥800 px logo exists on Wikidata or ril.com, so it was dropped (not needed).

## Engine notes for Claude Code
- A library shot followed by a reel-local shot doesn't exit by itself (HeadlineProof only fades in). RecordTowers focus-pulls `layer.previousElementSibling` out over its first 0.35 s. A `prevOut` hook in the runtime would be cleaner.
- Punch moves zoom around the frame centre. The original punch on "EVER" pushed HeadlineProof's tag chip off the left edge, so it moved to "record" with x/y set.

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

## Pass 2 (editor: more B-roll, subtitle play, camera hooks · ref x-2112030785037594624)
- **B-roll beats (4 `full` cutaways, 7.7 s of 28.1 s ≈ 27%):** (1) "Jio Platforms goes public" 1.64→4.19: Jio World Centre fountain (orange, ember-matched) → Jio Digital Life store on "Platforms" → BSE tower on "public", inside an `inset` window (the stage shrinks into a framed photo). (2) "R-I-L holders get a" 14.27→15.49: Mukesh Ambani (Reliance, 2014 visit), named. (3) "Since the price band," 17.39→18.88: Dalal Street; MoveSplit now takes the frame on the second "R-I-L" (the critic's softest stretch shrinks by 1.5 s). (4) "Anchors bid today. Retail gets" 21.68→24.14: BSE bell ring on "Anchors" (in an `inset` window, chips), the crowd at the BSE ticker screen on "Retail"; BidWeek's 19 / bracket / lot / 21-22-23 now land on "October … twenty-third".
- **Captions: play**, pinned per cue: wipe (₹30,213 Cr) · karaoke (goes public, over the inset photo) · serif (*biggest*, ghost EVER on band) · run (Hyundai) · serif (*just*, ghost) · karaoke (One lot) · wipe (₹13,428) · karaoke (quota, over Ambani) · wipe (price band, over Dalal Street: the dark bar keeps it legible on a photo) · run (Nifty) · chips (Anchors bid today, around the bell-photo inset) · serif (*Retail*, ghost). Emphasis re-marked onto feeling words (public, just, One, quota, today, Retail); spoken numbers unchanged, script_check ✓, estimate re-run (same clock). Chips were tried on cue 1 too, but the 4th chip ("public.") lands on top of "Platforms" (engine chip scatter, see requests.md), so that cue is karaoke.
- **Camera:** `captions.camera: "phrase"` with levels [0, .07, .02, .10] (a re-frame on every cue outside a move; the default .13 plus BidWeek's own 1.07 key clipped "MON 19" off the left edge), plus 7 moves: inset (hook B-roll) · punch "record" · whip "Yet" · pull "sells" (fixes the Sliver hold) · whip "One" · punch "quota" · inset "Anchors". The calm pushes (India's, 13,428, Since, October) gave way to phrase steps and B-roll pushes.
- **MoveSplit verdict** → end:1.2 (on screen 0.77 s, was 0.57).
- **Photos** (Flickr CC, fetched from live.staticflickr.com sized renditions ≥1536 px short side; `_o` originals are CIDR-blocked; Wikimedia still 429; licences read off each photo page):
  - jwc-fountain · "Fountain of Joy", Dhirubhai Ambani Square (Jio World Centre) · Ashwin Kumar · CC BY-SA · https://www.flickr.com/photos/ashwinkumar/52082165481/
  - jio-store · "Jio Store" (Jio Digital Life, Goa) · joegoauk73 · CC BY-SA · https://www.flickr.com/photos/joegoauk73/39471168401/
  - bse-tower · "Bombay Stock Exchange" · Kumar Appaiah · CC BY-SA · https://www.flickr.com/photos/akumar/347951365/
  - bse-bell · "Chancellor at Bombay Stock Exchange" (bell ring) · HM Treasury · CC BY-NC-ND · https://www.flickr.com/photos/hmtreasury/4836882007/
  - bse-screen · "Bombay Stock Exchange" (crowd at the ticker screen) · Dan Harrelson · CC BY · https://www.flickr.com/photos/dharrels/8505016169/
  - dalal-street · "Dalal Street" · Niyantha Shekar · CC BY · https://www.flickr.com/photos/niyantha/2134072765/
  - ambani-visit · "Nick Clegg & Edward Davey at Reliance" (Mukesh Ambani centre-left) · UK in India / British High Commission · CC BY-NC-ND · https://www.flickr.com/photos/ukinindia/15044275571/ (ND: framed by object-position only, no cutout)
  - RIL newsroom (ril.com) images were all < 1200 px short side (best: AGM 2026, 1691×930), so not used. The four Wikimedia entries were dropped from assets.json (still 429).
- **Local shot changes:** none to shot files; anchors moved (LotWall logo/pill now during the count, HeadlineProof enters as the hook B-roll lifts, MoveSplit bar1 on the 2nd R-I-L, BidWeek beats on "October … the").
