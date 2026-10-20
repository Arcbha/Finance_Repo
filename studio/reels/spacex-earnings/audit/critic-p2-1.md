# critic p2 1/2 · spacex-earnings · FIX

**Verdict: FIX** · 1 blocker (machine: Creativity / stagnation, stale SearchToChart) · 4 fixes.
Craft is clean. The new world (orbit-deck, telemetry captions) is clearly new. The middle of the reel, though, is still the house template on a starfield.

## Viewer pass (Netflix, not Discovery)
- **0–3 s: stays.** The reel-own Trajectory flight path, with −34.4% landing on "thirty-four" over the Earth limb. Fresh and on-story.
- **3–10 s: stays.** The whip into the Mint headline with Musk, the LIVE T+ telemetry lower third, then the launch-night photo. The webcast feel is strong here.
- **10–20 s: this is where a returning viewer swipes, around 14–17 s.** StatCard (−13.6%) is followed by SearchToChart (SPCX vs Nasdaq). That card is the same layout, toggle, bar pair and noir/lime skin as cxmt-broll's SearchToChart at 20.9 s, and golden's before that. The space world vanishes behind a generic dark card for about 7.6 s. A first-time viewer stays, thanks to the photos at 12.2 s and 18.3 s, but anyone who watched the last reels has seen this frame.
- **20–24 s: soft.** NumberStack is a plain dark card. Row 2 ("Growth, year on year") is empty while the +66.0% chip already shows in row 1 (the minor note carried from pass 1).
- **24–31 s: stays.** The lime field with starlink-shells is the best frame in the reel, then the dish and data-centre photos, then EndBrand.
- **Pattern breaks:** every 2–4 s. ✓
- **Freshness:** shot order is 0.5 vs jio-ipo-subtitle ✓, but 87% of the runtime is stock cards.

## Novelty (P13)
| device | reads as new on screen? |
|---|---|
| orbit-deck | ✓ starfield and Earth limb visible on every A-roll frame; nothing like jio-ipo-netflix's cream paper |
| starlink-shells | ✓ orbital rings and trains on the $18.4 bn field; clearly this story's own |
| caption-telemetry | ✓ LIVE pip + T+ clock + growing rule. Scramble glyphs show mid-lock in stills ("tim1.", "0N9"); acceptable if each word locks within about 0.15 s |
| caption-events | ✓ T+ stamped dot rail at 15.7–19.9 s |
| star-streak-handover | not judgeable from stills; the pan share (4.7%) and reversals (0.54/s) are in budget |
Nothing repeats the previous reel. ✓

## Stagnation (vs jio-ipo-netflix, cxmt-broll, jio-ipo-mix)
- jio-ipo-netflix was almost all own shots (LotWall, RecordTowers, Sliver, LotTicket, MoveSplit, BidWeek). This reel regresses to stock.
- **SearchToChart is a blocker.** It is the cxmt-broll frame with new numbers.
- StatCard and NumberStack are not flagged stale, but they are the same template. Together with SearchToChart they cover 8.6–23.7 s, which is half the reel.
- Own-shot share now: Trajectory 0–3.96 s = 13%. Replacing SearchToChart alone (12.04–19.67 s) brings it to about 37%. Replacing all three middle cards brings it to about 60%.

## Machine checks → cause
| ✗ check | cause |
|---|---|
| Creativity 13% own · stale SearchToChart | shots 2, 3, 4 are library cards; shot 3 ran in 2 of the last 3 reels |

## Per shot
| # | shot | same material? | same calm? | one subject? |
|---|---|---|---|---|
| 0 | Trajectory (local) | ✓ | ✓ | ✓ −34.4% |
| 1 | HeadlineProof | ✓ | ✓ whip, one highlight | ✓ |
| 2 | StatCard | ✓ | ✓ | ✓ but a generic card, off-world |
| 3 | SearchToChart | ✓ | ✓ | ✓ but **stale** (cxmt-broll clone) |
| 4 | NumberStack | ✓ | ✓ | ~ growth chip early, duplicates the empty row 2 |
| 5 | FieldFigure + starlink-shells | ✓ | ✓ | ✓ $18.4 bn |
| 6 | EndBrand | ✓ | ✓ sweep | ✓ |

v1 failures: no plates, no clutter, no template labels, hero figure in the first second. ✓

## Fixes
1. SHOT: SearchToChart → new reel-local `GoNoGo` (shots/GoNoGo.js) · a mission-control "GO / NO-GO poll" console on the orbit-deck: two station rows, "SPACEX · SPCX" and "NASDAQ · ^IXIC", each with a status lamp and one figure computed from prices:SPCX / prices:^IXIC (12 Jun → 19 Oct). The SpaceX row counts to −8.1% and its lamp goes red "NO-GO"; the Nasdaq row counts to +2.1% and its lamp goes green "GO". Then the SpaceX row dims and a thin rule strikes it. Anchors: `in`, `row1`, `row1End`, `row2`, `row2End`, `strike`. One hero size (the active row's figure); Inter, ≤ 650 weight · because Creativity ✗: stale SearchToChart (ran in 2 of the last 3 reels). This alone lifts the own share to about 37%.
2. SHOT: StatCard → new reel-local `NextDayClock` (shots/NextDayClock.js) · the webcast mission clock as the subject: "Q2 RESULTS · 4 AUG" with a T+ clock that runs to "T+1 DAY · 5 AUG CLOSE", then −13.6% lands as the readout, and the altitude ladder on the margin drops one notch. It rhymes with tonight's "2 AM India time". Anchors: `in`, `clock`, `value` · because Stagnation: a generic stock card in the space world's slot; it raises the own share toward 48%.
3. SHOT: NumberStack → new reel-local `StarlinkTrain` (shots/StarlinkTrain.js) · one Starlink satellite train crosses the frame. Its length first matches last year's run (ghost dots), then grows by 66% on "sixty-six". $4.3 bn is the single hero, and "+66% YoY" is a small label at the train's head. This removes the duplicated early chip. Values come from figures:STARLINK_REV and figures:STARLINK_GROWTH. Anchors: `in`, `value`, `valueEnd`, `grow`, `growEnd` · because Stagnation, and the NumberStack early-chip duplicate (minor carried from pass 1).
4. shots[2..4] (shot list, after the director delivers) · type → `NextDayClock` / `GoNoGo` / `StarlinkTrain`, keeping each shot's current `in` transition and timing. Anchors:
   - shot 2: `{"in":"word:fell","clock":"word:next","value":"word:13.6"}`
   - shot 3: `{"in":"word:Since-0.2","row1":"word:eight","row1End":"end:one#2","row2":"word:two#1","row2End":"end:one#3","strike":"word:Starlink-0.3"}`
   - shot 4: `{"in":"word:4.3-0.25","value":"word:4.3","valueEnd":"end:dollars","grow":"word:sixty-six","growEnd":"end:percent"}`

   Add the three types to `localShots` and re-run style-audit · because Creativity target ≥ 35% own and no stale cards. Figures must still match prices.json.

Minor (not fixes): check that the telemetry scramble locks each word within about 0.15 s, so stills never read as typos ("tim1.", "0N9"). Timing runs on the estimated take; re-check after the voice.
