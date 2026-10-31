# us-stocks-3-risks — storyteller notes (Phase A, v2 rewrite 2026-10-31; v1 notes → notes-v1.md)

Editor's verdict on v1: "script English written the AI way with a lot of slop … the example is explained in a weird
way … graphics should be more explanatory, and once explained then do B-roll" (T31, T33, T35).
Article re-read by curl 2026-10-31 (WebFetch blocked by livemint.com): example, liquidity and tax paragraphs quoted below match.

## What changed v1 → v2
- Cut every listicle frame and slop line: "a few taps away", "Mint flags three risks that can eat your gain", "That's just the first", "Even a clean exit".
- The currency example is now 6 steps, one number per step, in graphic order (AV rows 4–9, all EXPLAIN, no B-roll); first B-roll at row 10.
- Plain gloss for jargon: "slab rate" → "taxed like your salary"; "rupee appreciates" → "the rupee gets stronger … so each dollar brings home fewer rupees".
- CTA from "which one would hurt you most" (needed the three-risk listicle) → "Send this to a friend buying US stocks."

## Facts used (two sources each)
| on screen / spoken | value | source 1 | source 2 |
|---|---|---|---|
| "NIFTY −11.8%" (row 1, hero, unspoken) | 26,129.60 → 23,053.10 = −11.77 % | NSE ind_close_all 31122025 / 30102026 | Yahoo ^NSEI (identical) · Mint "nearly 12%" |
| spoken: 10 Google shares, $240, ₹95, $280, ₹90 | Mint's hypothetical inputs | Mint: "if you buy 10 Google shares at $240 apiece when the exchange rate is ₹95 per dollar … rises to $280 and the rupee appreciates to ₹90 per dollar" | single source by nature (a hypothetical) — said once as "In Mint's example", tag "MINT'S EXAMPLE" |
| "₹2,28,000" (row 5, hero, unspoken) | 10 × 240 × 95 | Mint "your total investment is ₹2,28,000" | computed (prices.json example_invested_inr) |
| "$ +16.7%" (row 6, hero, unspoken) | (280−240)/240 = 16.67 % | Mint "a 16.67% gain in dollar terms" | computed |
| "₹ +10.5%" (row 9, hero, unspoken) | 24,000 / 2,28,000 = 10.53 % | Mint "a gain of ₹24,000 (10.5%)" | computed (10 × 280 × 90 = ₹2,52,000) |
| stack heights 90 : 95 (row 8, graphic only) | 0.9474 | Mint's rates | computed |
| "few buyers … sell for less" (spoken) | "smaller or lesser-known companies, may have limited buyers and sellers … low demand can force investors to sell at a significant discount" | Mint | qualitative claim, attributed to the article; no figure ships |
| "24 MONTHS" (row 12, hero) + "Sell too soon … taxed like your salary" + tag "SLAB RATE" | sold within 24 months → "added to your total income and taxed at your applicable slab rate" (the same slab as salary income) | Mint | Alice Blue 22 Oct 2026 · Upstox (upd. 14 May 2025) |
| Nasdaq benchmark (prices.json only) | +12.66 % | Nasdaq.com COMP | Yahoo ^IXIC |

## Assumptions / single-source items
- Mint's example inputs are a hypothetical (single source by nature); framed once as "Mint's example", never as real Google prices or a real rate.
- "Taxed like your salary" = taxed at your income-tax slab rate (the gain is added to total income — salary is taxed on the same slabs). Simplification; the 12.5 % > 24-month rate is not used.
- Liquidity risk is Mint's qualitative claim; no figure.
- Brand marks in row 2 (Meta, Nvidia, Tesla, Amazon) are named in Mint (Amazon, Meta, Tesla; Nvidia in the headline); unspoken.
- Payslip, balance, exchange slot, passbook, share-arrow are drawn objects, not claims.

## Every-time checklist
- [x] LENS: listicle of 3 risks → one rupee round trip told step by step
- [x] Last line written first ("You left the Nifty for dollars, but your gain comes home in rupees."); loops into "Nifty's falling…", and the final frame reverses frame 0's coin leap (V11)
- [x] Beats one per line with BUT / THEREFORE; zero "and then"; 4 "but" turns (gain is in dollars · rupee gets stronger · gain shrank · comes home in rupees)
- [x] Jagged edge: clauses 2–7 words, sentences 6 · 5 · 13 · 6 · 8 · 7 · 8 · 12 · 11 · 12 · 8 words (written)
- [x] Voice-note test: no listicle frames, no app-ad idiom, no journalese; "taxed like your salary", "brings home fewer rupees"
- [x] Hook names Nifty + US stocks + the viewer's move in 7 words; frame 0 shows the coin leaving the Nifty
- [x] Full sentences; no punch fragment
- [x] 3 proof beats (rupee in depth, selling, tax), Mint named once, two-source facts, no buy/sell call
- [x] One CTA grown from the last line (share with the friend making the same move)

## Self-score
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 |
| Stake: the viewer's money, said plainly | 5 |
| Specific: every line has this story's noun or number | 5 |
| Flow: each line earns the next | 4 |
| Spoken: voice-note tone | 4 |
| Dance: BUT / THEREFORE | 4 |
| Rhythm: jagged, one long builder | 4 |
| Lens: category of one | 4 |
| Last line: shareable alone, loops to line 1 | 4 |
| Slop-free | 5 |
| Payoff closes the QUESTION | 4 |
| One natural CTA | 4 |

## Checks (v2)
`npm run vo -- us-stocks-3-risks --studio --estimate` → 49.81 s total, voice ends 47.61 s, 22 cues, 21 breaks · `python3 engine/script_check.py us-stocks-3-risks` → ✓ script passes. No paid VO run.
Director: the Phase B notes below were built on v1 (rows renumbered, passbook now row 3, explainer rows 4–9 replace FxSlot, B-roll before row 10 must go).

---
# Director — Phase B (visual, estimated timings)

**Angle:** the gain you see in dollars is not the gain that lands in your Indian bank — one rupee's round trip, three bites on the way home.
**Visual idea:** a single drawn gold ₹ coin is the whole reel's actor on a product-launch stage (black keynote stage ↔ white cyc, shutter-flipped at every cut); it leaps, flips to $, gets bitten, slides, and comes home smaller.
**Signature:** `CoinLeap` — the coin leaping between the red, breaking Nifty 50 line and the lit Nasdaq sign (0–4.1 s out; 35.3–37.8 s back, bitten, a home pin drops); `CoinHome` answers frame 0 in its framing (V11).

## Frame-0 candidates (T26) — picked #1
1. **KEPT** — black stage: the ₹ coin mid-leap (spinning) off the end of the red Nifty 50 line, whose last segment is cracking away, toward a lit Nasdaq lightbox top-right; "NIFTY 50 / −11.8%" (computed from prices.json) under it. One action, readable muted.
2. The pinned word "US" already over a Meta card, a ₹ coin snapping in as the first montage asset (rejected: brand-first, loses the Nifty stake).
3. A ₹ coin half-swallowed by the black exchange slab's slot, the slab's display already flipping to $ (rejected: needs the currency idea explained before the stake).

## Look
Theme `launch` (previous reel noir; no ember/violet/paper). Background `keynote-cyc` (new): black stage with drifting key light + per-shot coloured spill (Nasdaq blue, Nifty red, gold) ↔ white infinity cove, vertical shutter wipe with a light edge on each shot change. Subtitle `slot` (new, 100% of cues): sense groups rise out of their own slots at 44 px, accent slot-line under the cue; `slot-lift` builds rows 5 and 15's statements mid-frame and drops them into the band (hand-off, one element, never two copies).
Type ladder (T29): hero 170 · heading 80 · subtitle 44 · tag 26 (audit measured [27, 44, 85, 177]). Coin glyphs are strokes, not type.

## Kinetic beat (T28) — UsMontage 4.1–8.0 s
"US" pinned at hero size (difference blend: inverts on each card); Meta · Nvidia · Tesla · SpaceX · Microsoft · Amazon snap on Meta / Nvidia / even / SpaceX / are / now (black↔white launch cards), 2-frame flicker burst of all six on one white ground (6.47–6.91), still read on a real phone (photo-phone.jpg) with one thumb tap. Audit: 12 snaps in 3.9 s.
Repeatable asset: `rupee-coin` (same data-asset in every shot), ×5 runs: leaps → on the sign → bite outlines close → ₹→$ (bigger) → $→₹ (smaller, bite 1) → bite 1 slides off → $ on SELL, price tag, ramp, bite 2 → flies home onto the ITR, clock, slab, bite 3 → leaps back, home pin → labelled RUPEE · EXIT · TAX with its old outline.

## Assets (34 distinct on screen, longest wait 4.9 s)
nifty-line · rupee-coin · nasdaq-sign (logo-nasdaq-inc) · photo-nasdaq · 6 brand marks · photo-phone · headline.png · bite-marks · fx-slab · fx-board · logo-google · google-shares · photo-fx · fx-receipt · bitten-piece · photo-nyse · ticker-wall · empty-bids · sell-button · price-tag · discount-ramp · itr-form · tax-clock · tax-slabs · home-pin · photo-rupees · coin-ghost · comment-bubble (+ EndBrand).
Passbook (AV row 16) replaced by the B-roll photo of a ₹10 coin on ₹500 notes (same idea, real world).

## B-roll (22%, 4 photos) — sources (assets/sources.json)
- photo-nasdaq — Times Square, Nasdaq MarketSite sign: https://images.unsplash.com/photo-1518103800393-ad559c4061f9 (Unsplash; Bloomberg's article photo not fetchable — P12)
- photo-fx — currency exchange counter: https://images.unsplash.com/photo-1552474764-aa694c105be2
- photo-nyse — NYSE facade with flags: https://images.unsplash.com/photo-1778406466505-6129d0555557
- photo-rupees — ₹10 coin on ₹500 notes: https://images.unsplash.com/photo-1565374392032-8007fb37c26e
- photo-phone (montage asset, not B-roll) — https://images.unsplash.com/photo-1613442368724-5bea257f8cbd
- Logos: Wikimedia Commons via Wikidata (assets/sources.json). Headline: Playwright crop of the Mint article.
All upright on assets/contact.jpg (T14).

## Reel-local shots (learner: promotion candidates)
`0-kit.js` (coin, ground, background keynote-cyc, capStyles slot / slot-lift) · `CoinLeap` (signature) · `UsMontage` (kinetic) · `CoinBites` (×2) · `FxSlot` · `SellFloor` · `TaxClock` · `CoinHome`.
Note: CoinLeap/CoinHome take `shape` = the 11 NIFTY50 closes copied from prices.json for geometry only (prices refs carry first/last, not the points); the on-screen % is `prices:NIFTY50`.
Camera v2: whip at 'In' (12.26), punches at 'first' (22.58) and 'discount' (27.68), pull at 'You' (35.59) — 4 accents ≥ 5 s apart.
Weak line flag: none to cut; row 16 is carried by B-roll rather than the passbook.

## Checks (estimated timings)
compile ✓ · 11 shots · 45.96 s · render `--allow-estimate` ✓ · style-audit PASS (motion 3.87, cinema 2.67, signature cinema 2.81, B-roll 22%, assets 34, kinetic 12 snaps, ladder 4 steps). Fixed in pass 2: flicker burst moved onto one ground (motion 4.57 → 3.87), "US"/"TAX CLOCK" boxes inside x 110–846, HeadlineProof source dropped (8 → 3 shot words).

## Critic loop 1 fixes (director, 2026-10-30)
- Hand-off: `slot-cut` cue mode in shots/0-kit.js (cues 4, 14): statement built by sense group at the 80 px step, centred y≈1110 (49 % H would land on the Mint card / Nifty line), still ≥ 1.0 s, one-frame cut to the next cue shown whole. `slot-lift` removed.
- UsMontage: 5 cards on a 0.53/0.47 s metronome from "Meta"−0.533 (Microsoft dropped), then one 15 Hz stepped zoom (spec (c) ratios) through SpaceX into the phone, phone still 1.46 s with the tap.
- Captions over full photos: shared bottom scrim + capDark accents (K.photoCov). CoinHome labels 44 px white. FxSlot $→₹ figures no longer overlap. Nasdaq focus 0% 30%.
- Motion vs reference for the hand-off fails on cadence by construction: the reference statement scene runs 3.27 s, ours is set by the VO (2.0 s / 2.54 s). Learner: hand-off beats may need a still-read + peak-share check rather than cadence.
