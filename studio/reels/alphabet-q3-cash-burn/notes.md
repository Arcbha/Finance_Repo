# alphabet-q3-cash-burn — notes

## Storyteller v3 (2026-10-30, editor: "opening shot not interesting · don't explain scales · too much text with subtitles"; T23–T26)
- Old script kept as script-v2.md (v1.1). Narration kept except: hook rewritten; "its free cash flow, the cash left over after all its spending" (avoids a second "paying" next to the hook); "InvestorPlace analyst Luke Lango" (VO, screen and notes now say the same words — "quoted by Fortune" lives here only). Last line and CTA unchanged; the loop now closes on the cash machine.
- Frame-0 ideas (T26): (1) KEPT — a Google-"G" cash machine swallowing ₹ notes, "WHO PAYS?", line "Is your Nasdaq fund paying for Google's AI?" — an everyday object doing the opposite of its job, readable muted in 0.5 s, literally true (Alphabet takes cash in from new shareholders: $12.4 bn of new stock in Q3, 8-K), and the same machine closes the loop; (2) a lock-screen "SIP debited · Nasdaq 100 fund" text sliding into a Google server-rack slot — familiar, needs reading; (3) Google's search box typing "who pays for google's AI?" — text to read, riddle line, fakes Google's UI.
- T23: every AV row ≤ 6 on-screen words (≤ 4-word heading + one figure/tag); glosses moved to VO/subtitle (FCF meaning, buybacks, the fund, Lango's outlet is spoken). T24: no bars or heights anywhere — the machine pays out / swallows (direction only) and sizes live in the figures; the ₹6 sliver is 6 % of the ₹100 note's width, honest by construction. Quote card cut to "…SHAREHOLDERS' MONEY…" (the full quote is the subtitle). Fortune proof cropped to masthead + date.
- **Data, final:** 29 Oct closes are in. GOOGL $283.82 (Nasdaq.com historical row 10/29/2026 = Yahoo GOOGL chart 283.82; prev $324.89 both) → H2 = −12.6 % close vs close (`figures.googl_close_29oct_usd`, computed −12.64 %). Nasdaq 100 29,402.51 (Nasdaq.com quote/NDX info + summary, marketStatus Closed, −1.38 %; Yahoo ^NDX 29,402.508; prev 29,813.16 both) → pale tag −1.4 % (`figures.ndx_close_29oct`, computed −1.38 %). Nasdaq.com's NDX historical endpoint had not added 29 Oct yet at fetch (30 Oct), so the quote endpoint is the Nasdaq source. Close beats the intraday low (−13.7 %) as the hero: a final number, not a moment. The intraday-low figures are marked SUPERSEDED in prices.json. Both series now run 29 Sep → 29 Oct (23 closes, all checked). Not claimed: "worst day since listing" (no two sources found for the close).
- Estimate: 52.3 s (voice 49.7 s), 21 cues; script_check ✓.

### Checklist (v3)
- [x] LENS unchanged · [x] last line first, loops to line 1 (the hook asks "paying?", the last line answers "you're one of those shareholders") and to frame 0 (same machine)
- [x] BUT / THEREFORE chain, 0 "and then": 2 spoken BUTs + 4 SO/THEREFORE; the hook→context link is a THEREFORE (the question needs the cash story)
- [x] Jagged: 8 · 19 · 13 · 10 · 20 · 15 · 13 · 5 · 4 words
- [x] Hook names subject (Google's AI) + stake (your Nasdaq fund) in 8 words; frame 0 shows money going INTO Google
- [x] Full sentences; one ≤ 4-word piece (the CTA) · [x] ≤ 3 proofs, quote verbatim, two-source facts, no buy/sell call · [x] one CTA from the last line

### Self-score (v3)
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 5 |
| Stake: the viewer's money, said plainly | 5 |
| Specific | 4 |
| Flow | 5 |
| Spoken | 4 |
| Dance | 4 |
| Rhythm | 4 |
| Lens | 5 |
| Last line loops | 5 |
| Slop-free | 4 |
| Payoff closes the QUESTION | 5 |
| One natural CTA | 4 |

## v1 notes (2026-10-29) — superseded where v3 above says so

## Article
- Mint (livemint.com app), 29 Oct 2026, citing Reuters + LSEG. URL not found: livemint.com refuses our fetcher (search + fetch blocked), and no headline screenshot exists — facts were taken from the six screenshots and re-sourced elsewhere; nothing on screen rests on the screenshots alone. Section heads seen: "Alphabet's AI spending drives free cash flow into negative territory", "Google Cloud offset weaker advertising revenue".

## Facts (each with two independent sources)
| figure / claim | on screen / VO | source 1 | source 2 |
|---|---|---|---|
| Q3 2026 (Jul–Sep) free cash flow −$9.1 billion (−$9,065 m) | H1 hero | Alphabet Q3 2026 release, SEC 8-K ex-99.1, FCF table: (9,065) — sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm | Fortune 2026-10-28 ("negative $9.1 billion"); also AP/CTV, Mint (LSEG) |
| Q2 2026 (Apr–Jun) FCF −$5.9 billion, first negative quarter since listing | row 6 label; VO "last quarter it did" | 8-K ex-99.1 FCF table: (5,855) · Reuters via Mint: "first time … negative in 22 years as a public company" | Axios 2026-07-23 (FactSet): first negative-FCF quarter "since then-Google went public back in 2004" |
| Listed in 2004 (Aug 2004), 22 years | VO "Since it listed in 2004"; row 3 | Yahoo Finance GOOGL meta firstTradeDate = 19 Aug 2004 | Axios/FactSet "went public back in 2004" |
| "deepest hole ever" (H1 sub-label) | row 8 | only two negative FCF quarters ever (above), −9,065 < −5,855 — 8-K | Fortune: −$9.1bn vs −$5.9bn |
| FCF = operating cash − capex (gloss "cash left after paying for everything") | row 4 | 8-K ex-99.1: "net cash provided by operating activities less capital expenditures" | AP/CTV: "a measure called free cash flow, after its purchases of property and equipment topped US$51 billion"; HNGN: "the money left after that investment" |
| Spending to rise significantly in 2027 ("next year") | row 11, VO | HNGN 2026-10-29: 2027 would be "significantly" higher | CNBC 2026-10-28 headline "…expects significant increase in 2027"; Fortune: capex to rise in 2027 |
| No buybacks in 2026 | row 12, VO "stopped buying back shares" | 8-K ex-99.1 cash-flow statement: repurchases of stock Q3 2026 = 0, YTD 2026 = 0 (YTD 2025 = $39,810 m) | HNGN: "Alphabet bought back no stock during the quarter" |
| Selling new shares | row 13, VO | 8-K: proceeds from issuance of common stock $12,371 m in Q3, $42,870 m YTD | HNGN: "$12 billion of new shares"; Fortune: "$84.8 billion in equity in June, including $10 billion from Berkshire Hathaway" |
| Alphabet = about ₹6 of every ₹100 in a Nasdaq 100 fund (5.93%) | H3 hero | stockanalysis.com NSE:MON100 holdings: GOOGL 3.07% + GOOG 2.86% = 5.93% | sharpely.in MON100 portfolio as of 30 Sep 2026: Class A 3.07% + Class C 2.86%; cross-check Invesco QQQ (stockanalysis) 5.69% |
| "Alphabet, the company that owns Google" | row 9–10 | 8-K ex-99.1 (Alphabet; segments Google Services, Google Cloud) | AP/CTV "the company behind Google and YouTube"; Mint "parent company of Google" |
- The 100 in "₹6 of every ₹100" is the per-100 base of the 5.93% weight; 2004 is the listing year above.

## Prices (prices.json)
- GOOGL closes 29 Sep → 28 Oct 2026: Nasdaq.com (api.nasdaq.com historical — the listing exchange) and Yahoo Finance GOOGL agree on all 22 points (max diff 0.0015%, 20 Oct 340.275 vs 340.28). NSE n/a: Alphabet is not NSE-listed; Nasdaq is the exchange source.
- **(v1, superseded by v3 Data) Did the 13% hold at the close? Not verifiable yet.** At fetch (17:41 UTC = 13:41 ET, Thu 29 Oct) the US market was still open (Nasdaq.com marketStatus "Open"; close is 16:00 ET = 20:00 UTC). Live: −12.9% (Nasdaq $282.95, Yahoo $282.94). Day low $280.36 on both = −13.7% vs the $324.89 Wed close (computed, in figures). AP had it at −12.2% at 10 am ET; CNBC "13% in early trading"; HNGN "about 10% premarket". So the script does not say "13%", "worst day ever" or any closing move: H2 is the intraday low, labelled as the low. After 20:00 UTC re-pull both sources: if the close is worse than the low or the day low moved, update `intraday` + checks (the VO doesn't change — no number is spoken).
- **Benchmark (critic 1): Nasdaq 100 (^NDX)**, series `NDX` in prices.json (`benchmark: {GOOGL: NDX}`). 22 closes 29 Sep → 28 Oct: Nasdaq.com (api.nasdaq.com historical, assetclass=index, fetched 19:21 UTC) and Yahoo Finance ^NDX history (19:21 UTC) agree on all 22 (max diff 0.0007%, 6 Oct 31,224.69 vs 31,224.47). Month: 30,339.33 → 29,813.16 (−1.7%) vs GOOGL 340.92 → 324.89 (−4.7%).
- **Benchmark on 29 Oct:** day LOW 29,257.05 vs the 29,813.16 Wed close = −1.87% (`figures:ndx_intraday_low`, computed) — same basis as the GOOGL hero (low vs low). Sources: Yahoo ^NDX (low 29,257.05, as of 15:21:30 ET) and Investing.com (day's range 29,257.05–29,517.80, prev 29,813.16, as of 15:16). Nasdaq.com quote API returned 503 at 19:22 UTC, so Investing.com is the second source for the 29 Oct reading. Live reads were −1.65% (Yahoo 15:21 ET) / −1.75% (Investing 15:16) — moving, not used. QQQ cross-check −1.68% / −1.72% (stockanalysis / Yahoo, 15:21–15:22 ET). Tag: "Nasdaq 100, same day: −1.9% at its low", unspoken. The day low can still be broken before 16:00 ET: re-pull with the close.
- **(superseded by v3 Data) 29 Oct close re-check (critic 1): still PENDING** at 19:22 UTC (15:22 ET, market open until 20:00 UTC). GOOGL day low 280.36 unchanged on Yahoo (last 282.53, −13.04%) and stockanalysis.com (282.59, −13.02%); recorded in `series.GOOGL.intraday.recheck`. H2 stays the intraday low. When the close lands: if it is near the low, the close becomes the better fact (a final number, not a moment) — swap H2 and the NDX tag to close-vs-close together, both two-source.
- Not used: "worst single-day drop since listing" (conditional on the close — Mint/AP both say "if sustained"/"on track"); the LSEG "close to break-even" expectation (CNBC had −$2.70 bn expected — the two estimates disagree).

## Quote
- Luke Lango, tech-stock analyst at InvestorPlace (InvestorPlace author page; Stansberry lists him as InvestorPlace's lead tech analyst), note after the results, quoted by Fortune 2026-10-28: "Alphabet is now funding the AI buildout with shareholders' money instead of its own cash." We quote the exact tail ("with shareholders' money instead of its own cash"), attributed by name. **Single source** (Fortune only; a search found no second outlet) — allowed as an attributed view (HOOKS §3), flagged.

## Editor's points V10–V12 — how the script proves each
- **V12 context on first appearance:** Google → "burning cash on AI" + the stake (your Nasdaq fund); free cash flow → glossed in the same sentence ("the cash left after paying for everything") and on screen (cash in − data centres, chips = left over); 2004 → "since it listed"; "last quarter / this quarter" → on-screen "Apr–Jun 2026 / Jul–Sep 2026"; Thursday → "Thu 29 Oct · the day after its results"; Alphabet → "the company that owns Google" in VO and tag; next year → "2027 · spending to 'increase significantly'"; buybacks → "using spare cash to buy its own shares back from the market"; Luke Lango → "tech-stock analyst at InvestorPlace (quoted by Fortune)"; Nasdaq 100 fund → "the 100 biggest Nasdaq companies, sold by Indian fund houses"; why Alphabet matters to an Indian → H3 "₹6 of every ₹100".
- **V11 chain + loop:** every link is BUT or THEREFORE (beat chain in script.md: 3 BUT incl. the hook→context contrast, 4 THEREFORE, zero "and then"); each line answers the one before (never negative → but it did → so the stock fell → but it'll spend more → so it sells shares → so it's shareholders' money → so it's yours). The hook's open loop "your Nasdaq fund may be paying" closes on the last line "you're one of those shareholders", and the visual loop closes too: frame 0 = Google's cash gauge + empty pipe to "YOUR NASDAQ 100 FUND?" + "WHO PAYS?"; final frame = the same gauge and framing, the pipe lit and carrying ₹ from the fund, "WHO PAYS? / SHAREHOLDERS. YOU'RE ONE." (critic 1: "YOU DO." over-claimed; the screen now says exactly what the VO says)
- **V10 one number, one place:** the three heroes (−$9.1 billion, −13.7%, ₹6 of every ₹100) are never spoken; each VO line is a full sentence without the figure, so the caption reads as the hero's subtitle. (Tried a caption-empty alias `{|minus nine billion dollars}` first — the estimate put the raw braces in captions.json, so the engine doesn't support an empty left side; the unspoken-hero phrasing replaced it.)

## Every-time checklist
- [x] LENS written: AI-bubble crash → the cash machine now runs on shareholders' money, and you're a shareholder
- [x] Last line written first, shareable alone, loops into line 1 ("may be paying" → "you're one of those shareholders")
- [x] Beats one per line with BUT / THEREFORE; zero "and then"; 3 BUT turns — two spoken ("But last quarter it did", "But Google plans to spend even more") plus the hook→context contrast (burning cash now vs never below zero since 2004) — and 4 SO/THEREFORE
- [x] Jagged edge: sentence lengths 15 · 19 · 13 · 11 · 20 · 15 · 14 · 5 · 4 — one long builder (the buyback line), never three alike
- [x] Voice-note test: "the hole got even deeper", "investors dumped Alphabet" — no press-release words
- [x] Hook names the subject (Google) and the stake (your Nasdaq fund) in one listen; frame 0 shows the gauge going below zero
- [x] Full spoken sentences — the only ≤ 4-word piece is the CTA "Comment yes or no."
- [x] Stakes (T15), 3 proof beats (FCF · price · funding), quote in the source's words, two-source facts, no buy/sell call (the CTA asks an opinion)
- [x] One CTA that grows from the last line (you're a shareholder → would you fund it?)
- T8: the gauge/pipe metaphor is never said in the VO. T13: no sector named, so no players beat.

## Self-score
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 |
| Stake: is it the viewer's money, said plainly? | 5 |
| Specific: every line has this story's noun or number | 4 |
| Flow: each line earns the next | 5 |
| Spoken: voice-note-to-a-friend tone | 4 |
| Dance: every beat linked by BUT / THEREFORE | 5 |
| Rhythm: jagged edge, one long builder | 4 |
| Lens: a category of one | 5 |
| Last line: shareable alone, loops to line 1 | 5 |
| Slop-free | 4 |
| Payoff closes the QUESTION | 5 |
| One natural CTA | 4 |

## Assumptions / open items
- (v3) The 29 Oct close is final: H2 = close vs close, −12.6 % (see v3 Data).
- Lango quote is single-source (Fortune).
- Nasdaq 100 weight is Motilal Oswal's NSE ETF (MON100) portfolio on 30 Sep 2026; other Indian Nasdaq 100 FoFs track the same index (QQQ 5.69% cross-check) — "about ₹6" holds for both.
- Length runs ~52 s estimated, above the 35–45 s sweet spot but inside 30–60 s; the end beat's tail adds ~2 s.

# Director v4 — kinetic rebuild (Phase B visual, estimated timings, 2026-10-30; T27–T29 on top of v3)
- **Angle / idea / signature unchanged:** the machine that always paid Google's shareholders now eats their money; one object (the Google cash machine in the monsoon night); `AtmNight` opens and closes the loop. v4 adds a kinetic AI beat, 26 tagged assets, one repeatable ₹ note and a four-size type ladder with subtitle hand-offs.

## Asset list (T27 — written before the build; 26 distinct for 51.8 s, a new one at most every 4.6 s)
| # | asset (`data-asset` / file) | first in (s) | where |
|---|---|---|---|
| 1 | atm | 0.0 | AtmNight open (returns in AtmYears, AtmShares, close) |
| 2 | rupee-note (repeatable) | 0.0 | swallowed at frame 0 |
| 3 | photo-google-ipo-2004.jpg | 3.7 | B-roll |
| 4 | photo-mayes-aisle.jpg | 7.4 | B-roll |
| 5 | receipt | 11.7 | AtmYears: the machine prints a slip on 'zero'; its last row prints red on 'did' |
| 6 | photo-council-bluffs-hall.jpg | 14.7 | B-roll |
| 7 | headline-red.png | 19.2 | HeadlineProof |
| 8 | price-ridge | 21.0 | PriceCliff |
| 9 | logo-google.svg | 21.5 | PriceCliff (the wordmark names the stock; the subtitle says "Alphabet") |
| 10–18 | tpu-chip · server-rack · fibre-bundle · cooling-fan · hbm-memory · power-pylon · transformer · cooling-tower · data-centre | 24.0–27.2 | BuildOut (kinetic), one every 0.4 s |
| 19 | shutter | 28.8 | AtmShares |
| 20 | share-certificate | 31.7 | AtmShares |
| 21 | lcd-glass | 33.1 | QuoteScreen |
| 22 | quote-mark | 33.2 | QuoteScreen (drawn, not a glyph) |
| 23 | photo-new-albany-aerial.jpg | 34.7 | B-roll (moved from the 2027 line to "Lango calls that paying for AI") |
| 24 | cash-cassette | 38.6 | QuoteScreen: "instead of its own cash" — the machine's own cassette slides out, empty |
| 25 | rupee-sliver | 43.2 | RupeeNote: the 6 % lights in Google's colours and becomes its own object |
| 26 | debit-card | 46.6 | AtmNight close: your card glides into the reader |
| 27 | yes-no-keys | 49.0 | AtmNight close: ENTER / CANCEL light on 'yes' / 'no' |

## Kinetic beat (T28)
- `BuildOut` 24.0–28.4 s, `props.kinetic: true`: "AI" pinned at heading size (+ tag "2027") never moves; nine drawn pieces of the AI build-out snap in beneath it every 0.4 s, each on its own colour field, parts staggering 0.07 s with E.eBack; the data-centre hall holds 27.2–28.4 s as the still read. Snap cuts only inside it; it enters and leaves by focus pull (whip on 'so' into AtmShares).
- Replaces the v3 B-roll on the 2027 line (New Albany moved to the Lango line, B-roll stays 4 photos).

## Repeatable asset (T28): the ₹100 note, one name (`rupee-note`), five states
1. frame 0: swallowed by the slot · 2. AtmYears: paid out, piles on the tray, pulled back in · 3. AtmShares: flows back in while certificates print out · 4. RupeeNote: your ₹100 under a lamp, its 6 % torn off in Google's colours · 5. close: notes ride the tray and each sliver is swallowed.

## Type ladder (T29) — four sizes, `E.TY` in shots/0-kit.js
- hero 150 (−$9.1, −12.6 %, ₹6) · heading 84 ("AI", year roll, ZERO stamp) · subtitle 52 (every caption, fixed — the emboss style no longer resizes; WHO PAYS?, BUYBACKS, BILLION, OF EVERY ₹100, APR–JUN 2026) · tag 28 (FREE CASH FLOW, 2027, NASDAQ 100 −1.4 %).
- Hand-offs: frame 0 the glass asks WHO PAYS? at the subtitle size, the subtitle carries the hook; cue 15 ("with shareholders' money") lands ON the QuoteScreen glass word by word and cue 16 drops into the band; cue 19 ("Would you fund Google's AI?") lands on the closing machine's glass after your card goes in, cue 20 drops into the band. New capStyle `glass` (the caption itself tracks the glass, so the words are never on screen twice).
- Echoes removed: "NEW SHARES" (AtmShares), "ALPHABET" (now the wordmark), "INVESTORPLACE / LUKE LANGO" name card, "YOUR FUND" (RupeeNote), "SHAREHOLDERS. YOU'RE ONE." (close; the picture answers: your money, your card).
- Serif accent cues dropped (one subtitle size reel-wide).
- Result (render 2, estimated timings): style audit PASS — 27 assets (longest wait 4.6 s), kinetic 10 snaps in 4.4 s (7 cuts inside the beat, 0 outside), type ladder 4 steps [29, 52, 87, 154] px with no echo, B-roll 21 %, mean motion 2.97. Render 1 failed only Type ladder (5 steps: heroes at 180 split from a ~139 px engine step); heroes went to 150.
- Not done: India B-roll for "If you own a Nasdaq 100 fund from India" (Outlook/BusinessToday Mumbai monsoon photos are ≤ 1024 px; Unsplash/Pexels search blocked). Critic minor 1 (close slivers) partly: slivers light earlier and brighter; the debit card now carries the payoff.

# Director v3 — Phase B (visual, estimated timings, 2026-10-30; T23–T26, V10, V11)
- **Angle:** the machine that always paid Google's shareholders now eats their money — and an Indian Nasdaq 100 SIP is feeding it.
- **Visual idea:** one object, no diagrams: a street cash machine wearing Google's "G" in the rain (theme noir, own ground `monsoon-kerb`). Its slot only pays out or swallows: direction, never size; every heading is on its own screen.
- **Signature:** `AtmNight` — frame 0 (0–3.8 s: notes sucked into the slot, "WHO PAYS?" on the screen) and the final frame (45.4–50.1 s: same framing; pull back from the slot shows 6 % slivers torn from your ₹100s riding its tray, screen answers "SHAREHOLDERS. YOU'RE ONE."; CTA in the caption only) = 8.4 s.

## Frame-0 candidates (T26)
1. **KEPT — the cash machine that eats money.** A street ATM with Google's G, its slot swallowing ₹ notes, "WHO PAYS?" on its screen. An everyday object doing the opposite of its job reads muted at 0.5 s with two words, it is literally true (Alphabet now takes cash in from new shareholders), and the same machine closes the loop.
2. **The SIP text.** A lock screen buzzes "SIP debited · Nasdaq 100 fund" and the notification slides into a Google server rack's slot. Personal, but every finance reel opens on a phone and the notification is text to read before it surprises.
3. **Google's search box asks itself** "who pays for google's AI?" with a blinking cursor. Clever, but it is a sentence to read (T23), a riddle, and it fakes Google's UI.

## Shots (7 reel-local + HeadlineProof + EndBrand)
AtmNight(open) → [B-roll: Google's 2004 Nasdaq listing] → AtmYears (golden payouts pile up, screen FREE CASH FLOW + year roll 2004→2026; light falls; stutter on 'But'; reverses on 'did', APR–JUN 2026; [B-roll Mayes aisle on "the cash left over after all its spending"], [B-roll Council Bluffs hall, tag JUL–SEP 2026]; H1 −$9.1 BILLION outgrows the red screen on 'deeper') → HeadlineProof (Fortune, only the line "as cash flow stays deep red", tag 28 OCT) → PriceCliff (ALPHABET, H2 −12.6% close vs close, pale NASDAQ 100 −1.4%; no axis, dates or prices) → [B-roll New Albany, tag 2027] → AtmShares (two last payouts, shutter slams, ZERO stamped on BUYBACKS; NEW SHARES: certificates out, cash in) → QuoteScreen (macro on the machine's screen: INVESTORPLACE / LUKE LANGO, then "…SHAREHOLDERS' MONEY…") → RupeeNote (your ₹100, a 48-of-800-px sliver lights in Google's colours and tears off; YOUR FUND; H3 ₹6 / OF EVERY ₹100 on 'you're') → AtmNight(close) → EndBrand.
- Subtitle: own `emboss` capStyle (bank-card raised lettering + glint) on 18/21 cues; serif on 'zero' and 'you're'; wipe over the 2027 photo. Camera v2: punch after −$9.1 bn settles, whips on 'so' (photo → machine) and 'If' (screen → note); the close's pull is the shot's own keys.
- B-roll 4 photos, 12.6 s (24 %): 2004 IPO (Chris Hondros / Getty via Fortune, https://fortune.com/2015/08/19/google-public-ipo-11-years/ og:image https://fortune.com/img-assets/wp-content/uploads/2015/08/gettyimages-51192828.jpg), Mayes County aisle, Council Bluffs hall, New Albany aerial (Google data-centre gallery). All upright on contact.jpg. No Lango photo ≥ 1200 px (InvestorPlace author photo is 179 px) — his name is on the machine's screen instead.
- Word budget: max 5 shot-text words at once (PriceCliff: ALPHABET · −12.6% · NASDAQ 100 −1.4%). No scale/method note anywhere: the cash machine has no level; the ₹6 is a sliver exactly 6 % of the note's width.
- Heroes never spoken or captioned (V10): H1 under the caption "deeper."; H2 under "investors dumped Alphabet, / the company that owns Google."; H3 lands after the "Nasdaq 100 fund" cue ends.
- prices.json changed (29 Oct close): shots/0-series.js regenerated; H2 and the Nasdaq tag come from figures.googl_close_29oct_usd / ndx_close_29oct (compile computes −12.64 % / −1.38 %).
- Dropped from v2: CashGauge, FundPipe, CashTerm, QuarterWell, BuybackLedger, AnalystNote (every gloss, footnote and card description).
- Promotion candidates if published: AtmNight/AtmYears/AtmShares (the cash-machine kit), RupeeNote (share-as-sliver), caption `emboss`.

# Director v2 — Phase B (2026-10-29) — superseded by v3 above
- **Angle:** Google's cash machine now runs below zero and refills with shareholders' money — and an Indian Nasdaq 100 SIP is one of the pipes feeding it.
- **Visual idea:** one object carries it: Google's cash left over after spending, as a lit sight glass in a dark boiler room (theme ember, own ground `boiler-room`); 22 years of quarters become a row of green lamps above the same ZERO, the cliff is the price, the pipe is your fund.
- **Signature:** `CashGauge` — frame 0 (0–2.7 s: the level drains through ZERO into red, "GOOGLE IS BURNING CASH ON AI") and the payoff (45.1–51.3 s: same glass, same tight framing, "WHO PAYS? / SHAREHOLDERS. / YOU'RE ONE.", pull-back reveals ₹ coins running in from YOUR NASDAQ 100 FUND, on 'shareholders' the level climbs back through ZERO into green, + ₹6 of every ₹100; CTA in captions only) = 8.8 s.

## Shots (all reel-local except HeadlineProof / EndBrand)
CashGauge(open) → FundPipe(ask, pull reveal, "WHO PAYS?") → CashTerm (year rail since 2004 + FREE CASH FLOW written as a sum) → QuarterWell (lamps, ZERO, two red quarters to scale, H1) → HeadlineProof (Fortune, 28 Oct) → PriceCliff (H2 computed from the 28 Oct close and the 29 Oct low) → BuybackLedger (2025 YES → 2026 NONE; NEW SHARES, certificates drop) → AnalystNote (Lango + his words) → FundPipe(fill) → CashGauge(close) → EndBrand.
- Subtitle: own `stencil` capStyle on 18/21 cues; serif on 'zero' and 'you're', wipe over the 2027 photo. Camera v2: punch 'dumped' (0.06), whips on 'Analyst' and 'you're' (cuts), pulls built into the two FundPipe/CashGauge reveals.
- B-roll (3 photos, ~20 %): Mayes County aisle (10.6–13.1), Council Bluffs hall (16.4–20.0), New Albany aerial (26.0–30.4). All Google's own data-centre gallery (https://www.google.com/about/datacenters/gallery/), upright on contact.jpg.
- Headline: Fortune 2026-10-28 https://fortune.com/2026/10/28/alphabet-google-stock-drops-cloud-revenue-doubles-free-cash-flow-negative/ (Washington Times 29 Oct headline 403'd the fetcher; Mint unreachable). Logo: gstatic Google SVG, fetched by hand (Wikimedia 429).

## V10–V12 on screen
- V10: H1 −$9.1 billion (caption "deeper."), H2 −13.7% (captions "So on Thursday… / the company that owns Google."), H3 ₹6 of every ₹100 lands only at 46.8 s, after the "Nasdaq 100 fund" cue has ended (caption "you're one of those shareholders."). Years on screen stay < 140 px.
- V11: the hook question ("YOUR NASDAQ 100 FUND?" + "WHO PAYS?") returns at 42 s as "YOUR NASDAQ 100 FUND" and is answered on the frame-0 glass: "WHO PAYS? / SHAREHOLDERS. / YOU'RE ONE.", coins flowing, the level rising through ZERO into green on 'shareholders' (critic 1).
- V12: gauge labelled "CASH LEFT OVER AFTER SPENDING" with LEFT OVER / ZERO / OVERSPENT (critic 1: "spare cash below zero" read as Google out of cash); term shown as a sum; quarters dated (Apr–Jun / Jul–Sep 2026, "first time ever", "its deepest hole ever"); "Alphabet · the company that owns Google"; "Thu 29 Oct · day after results"; buybacks / new shares each with one plain line; Lango "tech-stock analyst · InvestorPlace, quoted by Fortune"; fund card "the 100 biggest Nasdaq companies · bought through Indian fund houses"; every photo tagged with place + why.

## Director's changes / assumptions
- Added `figures.googl_intraday_low_usd` (280.36, prev 324.89; same Nasdaq.com + Yahoo values already in checks) so H2 is computed, not typed. Re-pull after the close as the storyteller notes.
- Lango's role: resolved in critic loop 1 — script and screen both say "tech-stock analyst at InvestorPlace (quoted by Fortune)".
- AV row 3's year strip kept; AV row 9's price draw moved one word later ('dumped') to make room for the mandatory HeadlineProof on 'Thursday'.
- Positive quarter lamps are all one height (they say "above zero", not size; no two-source quarterly series); the two red bars are to scale with each other (−5.9 / −9.1, 8-K). Footnote on screen: "red bars drawn to scale".
- Benchmark: resolved in critic loop 1 — two-source Nasdaq 100 (^NDX) series in prices.json; pale tag "Nasdaq 100, same day: −1.9% at its low" under the price hero.
- No photo of Lango (largest found 384 px < 1200 px); no 2004 IPO photo ≥ 1200 px reachable.
- Critic 1 fixes (director): gauge wording (all four appearances via the shared gaugeKit); close frame = gauge + ₹6 + fund card, vote pills and on-frame CTA removed, level rises through ZERO to green on 'shareholders'; PriceCliff ridge = all 22 GOOGL closes (read from prices.json in the shot, endpoints checked against compile) + pale "Nasdaq 100, same day: −1.9% at its low" from figures:ndx_intraday_low (computed, unspoken); QuarterWell note "one lamp per quarter · green lamps not to scale · red bars to scale with each other" 24 px / 70%; ₹6 sub split "of your fund is in Alphabet / as of 30 Sep 2026" (no wrap).
