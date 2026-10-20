# spacex-earnings — director notes (Phase A)

## Angle · visual idea · signature
- **Angle:** SpaceX is a rocket company paid for by a satellite dish. It sits 34% below its June peak, the last results night cost it 13.6% in a day, and tonight at 2 AM India time Starlink has to show it can pay for an $18.4 billion-a-quarter AI build-out.
- **Visual idea:** the reel is a **launch webcast**: noir telemetry (graphite, white, acid lime), the share price flown as a rocket's flight path, readouts in place of cards, real launch/Starlink/Musk photos as the cutaways.
- **Signature (reel-local `Trajectory.js`, Phase B):** the SPCX price drawn as a flight path. The altitude readout counts in dollars from the first second, the line climbs to an APOGEE pin ($225.64 · 16 Jun), arcs down, and **−34%** lands big as the readout settles at $147.96. A dashed "IPO $135" pad line sits at the bottom (the stock is still above it). The line keeps the August dip, so the "Last time…" line can return to it. Opening device = the trajectory (not OpeningFigure), so the order is fresh.

## Techniques (2 cards)
- `x-2112030785037594624` (Subtitle play 1): **small lead-in + big italic serif word** (captions play, serif on feeling words: *peak*, *India*, *double*, *data centre*) · **words on chips around a framed inset** (one `inset` move on "Starlink carries it" with a chips cue) · **camera punch-in/pull-out** (`captions.camera: phrase`, low levels). Leans on P9, P10, T3, T4.
- `x-2110086295242625024` (Motion fluidity): **oversized figure overflows the frame**: the −34% in the signature enters at ~140% and settles. Leans on F22 (hardest figure in the first second) and F19 (it lands at the end of its spoken figure).

## Planned shot per line (estimate ≈ 30 s; B-roll ≈ 10 s ≈ 32%)
| # | Line | Shot | B-roll |
|---|---|---|---|
| 1 | SpaceX shares are down 34% from their June *peak*. | **Trajectory** (signature, reel-local): readout counting at t:0, apogee $225.64, −34% lands on `end:percent` | — |
| 2 | Tonight, Musk's company reports again, at 2 AM *India* time. | HeadlineProof (Mint crop, highlight "Elon Musk firm to declare earnings today", `faces` Musk on "Musk's") → tag chips "Q3 · 20 Oct", "2:00 AM IST" | HeadlineProof `faces` Musk cutout (`photo-musk-cutout.png`) counts as the cameo |
| 3 | Last time, the stock fell 13.6% the *next* day. | StatCard `figures:Q2_REACTION` ("4 Aug results → 5 Aug close") lands on `end:percent#2` | full: `photo-launch` (night Falcon 9) on "Last time", out before the figure |
| 4 | Since day one, SpaceX is *down* 8.1%. | SearchToChart "SPCX vs Nasdaq" (series prices:SPCX, prices:^IXIC), bar1End on "percent" | — |
| 5 | The Nasdaq is *up* 2.1%. | SearchToChart toggle + bar2, verdict "Stock move / Market move" | full: `photo-nasdaq` (Times Square tower) on "Nasdaq", 1.0 s |
| 6 | *Starlink* carries it. | (bridge) | full: `photo-dish-launch` (dish under a launch streak) + `photo-sats` on "Starlink"; `inset` move + chips cue |
| 7 | $4.3 billion in revenue, up 66%. | NumberStack: Connectivity revenue `figures:STARLINK_REV` (+66% YoY chip) | — |
| 8 | 12 million subscribers, *double* last year. | NumberStack row 2 `figures:SUBSCRIBERS` (2× chip) | cameo: `photo-dish` |
| 9 | But spending hit $18.4 billion, mostly on *AI*. | FieldFigure (noir lime field) `figures:CAPEX`, the run of numbers that matters most: $4.3B → $18.4B | full: `photo-datacentre` on "AI" (after the figure lands) |
| 10 | Can the dish pay for the *data centre*? | full B-roll pair `photo-dish` → `photo-datacentre` (the open loop paid off) | full |
| — | end | EndBrand at `end:centre` | — |

Look: theme **noir** (previous reel jio-ipo-netflix was ember). Captions `play`, rotation [serif, karaoke, wipe, chips, run], `camera: "phrase"` levels ≈ [0,.04,.02,.05], ghosts: "APOGEE" (line 1), {"word":"AI","band":true}. Moves ≤6: whip into HeadlineProof, punch on "next", inset on "Starlink", pull on "18.4", push under the last line.
Weak line if cut is needed (voice pass): #5 can merge into #4's verdict; #8 is the first cut after that.

## Sources — every spoken number
| Spoken | prices.json | Sources |
|---|---|---|
| 34% | figures.DRAWDOWN (−34.4, computed: 16 Jun intraday high $225.64 → 19 Oct close $147.96) | Yahoo Finance + Nasdaq.com (high and close agree to the cent); Mint 20 Oct (35%, rounded), Euronews 19 Oct (35.3% on the 16 Oct close $146.03) |
| 2 AM | figures.RESULTS_IST (4:30 pm ET Tue 20 Oct = 2:00 am IST Wed 21 Oct) | Mint 20 Oct; teslanorth.com 16 Oct |
| 13.6% | series SPCX_Q2 + figures.Q2_REACTION (4 Aug close $125.33 → 5 Aug close $108.27) | Yahoo + Nasdaq.com; Q2 release after the 4 Aug close: t-online 4 Aug 22:54, XTB 5 Aug |
| 8.1% | series SPCX (12 Jun first close $160.95 → 19 Oct $147.96) | Yahoo + Nasdaq.com |
| 2.1% | series ^IXIC (12 Jun 25,888.84 → 19 Oct 26,430.89) | Yahoo (^IXIC) + Nasdaq.com (COMP) |
| $4.3 billion, 66% | figures.STARLINK_REV / STARLINK_GROWTH (Connectivity segment, Q2 2026, $4.291bn, +66% YoY) | Mint; XTB; telecomlead; Benton (66%) |
| 12 million | figures.SUBSCRIBERS (doubled YoY) | Mint; XTB; telecomlead |
| $18.4 billion | figures.CAPEX (Q2 2026 capex $18.369bn, most of it AI infrastructure) | XTB ($18.4bn); telecomlead ($18.369bn, of which AI $15.828bn) |
URLs: Mint https://www.livemint.com/market/stock-market-news/spacex-shares-down-35-from-ipo-listing-peak-elon-musk-firm-to-declare-earnings-today-when-where-to-check-online-11792477309523.html · Euronews https://www.euronews.com/2026/10/19/musk-pledges-spacex-shares-to-every-us-child-in-potential-107bn-giveaway · XTB https://www.xtb.com/en/market-analysis/spacex-shares-drop-6-after-earnings-is-space-no-longer-enough-for-wall-street · telecomlead https://telecomlead.com/satellite/spacex-q2-2026-revenue-jumps-92-to-7-8-bn-as-starlink-subscribers-double-to-12-mn-ai-capex-hits-15-8-bn-127124 · teslanorth https://teslanorth.com/2026/10/16/spacex-q3-2026-results-webcast/ · t-online https://www.t-online.de/finanzen/boerse/ticker/musks-spacex-mit-verlust-in-erstem-quartal-an-der-boerse/0DBA0800D03655FA/ · Benton https://www.benton.org/headlines/spacex-reports-second-quarter-2026-results · Yahoo https://finance.yahoo.com/quote/SPCX/history/ · Nasdaq https://www.nasdaq.com/market-activity/stocks/spcx/historical

## Assumptions / open items
- The price sources are Nasdaq.com and Yahoo Finance; NSE does not apply. In `checks`, the `nse` field holds the Nasdaq.com value (duplicated in `nasdaq`) so the checker's schema passes.
- 16 Jun close disagrees (Yahoo $211.39 vs Nasdaq $201.80), so it is omitted from the plotted series. The peak is the intraday high $225.64, which both sources agree on. The signature's apogee pin is labelled "intraday high".
- The headline crop says "Down 35%" while the voice says 34%. Mint rounded on an older close; 34.4% is the 19 Oct close. Highlight the "earnings today" phrase, not the 35%.
- "Since day one" = the first close on 12 Jun ($160.95), not the $135 IPO price. The stock is still +9.6% over the IPO price (figures.IPO_PRICE, two sources). That shows only as the dashed pad line, not spoken.
- The Musk "share for every US child" pledge (Euronews $10.7bn, Mint $10.5bn) has two outlets but the figures disagree. It is not used.
- Mint's Connectivity operating income ($1.7bn, +79%) is not used: the $1.7bn has only one clean source (Benton confirms +79% only).
- Hawthorne HQ photo (flickr 52321921735, kelifornia) failed: live.staticflickr.com returned HTTP 429 to engine/assets.py on five tries (curl got 200). It is dropped from assets.json and logged under `failed` in assets/sources.json. Retry later if wanted.
- Photos are Flickr (SpaceX official, Gage Skidmore, community). Source URLs are in assets/sources.json (P12: licences assumed held).

## Cut (coordinator, estimate 36.1 s → 29.5 s)
- Lines 4+5 folded into one verdict line (SearchToChart keeps bar1 on "8.1", toggle + bar2 on "Nasdaq … 2.1"; the Nasdaq-tower cutaway sits on "Nasdaq").
- Line 8 (12 million subscribers) dropped. The NumberStack becomes a single row ($4.3B, +66% chip), with the dish cameo moved onto "Starlink carries it". SUBSCRIBERS stays in prices.json, unspoken.
- Hook and line 2 tightened ("SpaceX is down…", "Tonight it reports…"). The HeadlineProof Musk face now lands on "reports" instead of "Musk's".

## Phase B (visual, estimate)
- Shots: Trajectory (reel-local signature, `shots/Trajectory.js`, promotable) → HeadlineProof (+ Musk face) → StatCard (Q2 night −13.6%) → SearchToChart → NumberStack (2 rows: $4.3 bn, +66%) → FieldFigure ($18.4 bn) → EndBrand.
- B-roll: 4 full beats (launch · Nasdaq tower · dish+launch streak → satellite train · data centre → dish → data centre) ≈ 27% + headline face.
- Captions play, rotation serif/karaoke/wipe/chips/run (cue 3 pinned to run so the chips don't cover the chart), camera phrase at low levels, ghost band "AI". Moves: whip, punch, inset, pull, push (5).
- Anchor note: `#n` counts the nth occurrence after the shot's `in`, which is why the verdict anchors are offsets from "Starlink".

## Pass 2 — own vocabulary (P13), shots/Orbit.js
- background `orbit-deck` (starfield + Earth limb that sinks as the reel climbs + altitude ladder) replaces the plain gradient.
- texture `starlink-shells` replaces the chip-cell squares in the $18.4 bn FieldFigure.
- captions: `telemetry` (LIVE + mission clock lower third, scrambled-readout lock-in) for 6 cues, `events` (flight-event rail) for cues 4–5; old styles kept: serif (hook only). Ghost band dropped.
- transition `star-streak-handover`: stars pan/streak at every shot change. Promote all four if published.
- Critic p2-1 fixes: StatCard → `NextDayClock`, SearchToChart → `GoNoGo`, NumberStack → `StarlinkTrain` (all reel-local, figures via prices:/figures: refs). Telemetry scramble locks in 0.12 s. Style audit: PASS, own shots 60%.

## Known issue (editor, 2026-10-20) — not re-rendered
- 9.9–10.1 s: telemetry caption scrambles '13.6%' (shows 'ZF.C%'); punch at 'six' motion-blurs the counting −13.x% and the T+ clock (doubled digits). Fix on the voice pass: no scramble on figure tokens; move the punch after the count lands. → PLAYBOOK T7.
