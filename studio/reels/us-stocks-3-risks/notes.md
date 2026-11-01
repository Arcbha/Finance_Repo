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
| spoken: 10 Google shares, $240, ₹95, $280, ₹90 | Mint's hypothetical inputs | Mint: "if you buy 10 Google shares at $240 apiece when the exchange rate is ₹95 per dollar … rises to $280 and the rupee appreciates to ₹90 per dollar" | single source by nature (a hypothetical) — said once as "Say you buy …" (no source named on screen or in voice, T36), tag "EXAMPLE" |
| "₹2,28,000" (row 5, hero, unspoken) | 10 × 240 × 95 | Mint "your total investment is ₹2,28,000" | computed (prices.json example_invested_inr) |
| "$ +16.7%" (row 6, hero, unspoken) | (280−240)/240 = 16.67 % | Mint "a 16.67% gain in dollar terms" | computed |
| "₹ +10.5%" (row 9, hero, unspoken) | 24,000 / 2,28,000 = 10.53 % | Mint "a gain of ₹24,000 (10.5%)" | computed (10 × 280 × 90 = ₹2,52,000) |
| stack heights 90 : 95 (row 8, graphic only) | 0.9474 | Mint's rates | computed |
| "few buyers … sell for less" (spoken) | "smaller or lesser-known companies, may have limited buyers and sellers … low demand can force investors to sell at a significant discount" | Mint | qualitative claim, attributed to the article; no figure ships |
| "24 MONTHS" (row 12, hero) + "Sell within two years … India taxes the gain like your salary" + tag "SLAB RATE" | sold within 24 months → "added to your total income and taxed at your applicable slab rate" (the same slab as salary income) | Mint | Alice Blue 22 Oct 2026 · Upstox (upd. 14 May 2025) |
| Nasdaq benchmark (prices.json only) | +12.66 % | Nasdaq.com COMP | Yahoo ^IXIC |

## Assumptions / single-source items
- Mint's example inputs are a hypothetical (single source by nature); framed once as "Say you buy …" (a plain example, source unnamed per T36), never as real Google prices or a real rate.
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
- [x] 3 proof beats (rupee in depth, selling, tax), source never named on screen or in voice (T36), two-source facts, no buy/sell call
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
# Director — Phase B v2 (visual, estimated timings · rebuild 2026-10-31 to the craft floor T32–T35)

**Angle:** the gain you see in dollars is not the gain that lands in your Indian bank — one rupee's round trip.
**Visual idea:** one gold ₹ coin on a product-launch stage (black keynote stage ↔ white cyc) — it leaps to the US, turns into $, is weighed, exchanged, sold, taxed, and leaps home into your passbook.
**Signature:** `CoinLeap` — out 0–1.75 s (coin mid-leap off the breaking Nifty line onto the lit Nasdaq sign), back 41.5–47.6 s (same framing: $ coin leaps home, turns ₹ mid-air, lands in the open passbook, share arrow).

## What changed v1 → v2 (editor 2026-10-31)
- Grounds: CoinFlip, ExplainBuy, SellFloor, TaxClock on the white cyc; CoinLeap, ExplainFx on the black stage (mean colour Δ92 vs fed-fomc).
- Eased everything (T32): montage cards are 6-frame shutters on E.bez(.2,0,0,1) (clip wipe + light edge, mark slide/scale/blur settle, the card under sinks to .96) — no display swaps; every entrance via K.snapIn (slide + scale + blur, ease-out; exits ease-in-out); no raw lerp(…, P(…)). One deliberate single-frame cut: the statement → subtitle hand-off at 6.51 s.
- Kinetic end-to-end (T34): every shot before EndBrand is `props.kinetic` (pinned anchor + eased snaps/stagger): CoinLeap, UsMontage, CoinFlip, ExplainBuy, ExplainFx, SellFloor, TaxClock, CoinLeap.
- Explain first (T35): ExplainBuy (6.5–18.8 s, white) + ExplainFx (18.8–30.0 s, black), `props.explain`, one visual change per spoken step: headline → Google · 10 tiles · price floor · ₹ notes · YOU PAY ₹2,28,000 · two zoom pushes + tiles lift + $ +16.7% · balance swings on 'stronger' · ₹ coin swells on '₹90' · $ into the slot, 18 ₹ discs vs a dotted 19 (90 : 95) · missing disc red on 'fewer' · $ +16.7% bar · gold bar shrinks to scale on 'shrank' · ₹ +10.5%. No B-roll before 30.0 s; the v1 Nasdaq open B-roll is gone.
- Subtitles (T33): `captions.rhythm: "even"`; `slot` restyled — each 2–3-word group dispenses on the settle curve, words 2 frames apart, slot-line grows with the line. Cues 2–3 ("But your gain / is in dollars.") are `slot-cut`: one statement mid-frame, words eased in, held, one-frame hand-off to the band.
- B-roll after the explainer only: NYSE 30.0–32.75 · phone 34.95–37.35 · currency exchange 39.2–41.5 · ₹ coin on notes 41.5–44.2 (21 %).
- motionRef: montage (spec (a)), stepped zoom + still read (spec (c)), statement → subtitle hand-off (spec (b)).

## Asset list (T27)
nifty-line · nasdaq-sign · rupee-coin (repeatable: ₹ → $ → weighed → into slot → on SELL → on the clock → on the slab → home) · Meta/Nvidia/Tesla/Amazon marks · passbook · gain-ring · Google mark · 10 share tiles · price floor · rise pillars · ₹ notes · fx-balance · dollar-coin · fx-slot · old-stack outline · rupee-stack · gain bars · NYSE photo · ticker wall · SELL button · buyer column · price rail · price tag · phone photo · tax clock · tax slabs · payslip · fx photo · rupees photo · share arrow.

## Script lines
All 16 AV rows shown. Deviations: row 10–13 graphics share time with B-roll (needed for the 20 % B-roll floor after a 23.5 s uncovered explainer): "Sell within two years" plays over the phone (trading app) and the 24-month clock lands after it; row 15 ("comes home in rupees") plays over the ₹-coin photo, the drawn coin's landing follows on the CTA. Passbook opens (not closes) so the coin stays visible in the last frame.
