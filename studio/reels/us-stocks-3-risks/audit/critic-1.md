# critic 1/2 · us-stocks-3-risks · FIX · 4 blockers · 5 fixes

Judged: audit/style.txt (all ✓), style-sheet.jpg, the rendered mp4 (frames sampled at 3–10 Hz), stills 0.0 / 6.75 / 17.0 / 36.6 / 42.0 / 44.6, motion/spec.md beats (b) and (c), alphabet-q3-cash-burn sheet (previous reel).

## Verdict
New visual language: YES. Black keynote stage / white cove with shutter wipes, the one coin that returns, the slot subtitle and the inverting "US" montage read as a product-launch reel and look nothing like alphabet-q3-cash-burn (ATM, bokeh) or the earlier paper-card reels. The kinetic beat (4.1–8.0 s) has the reference cadence (0.533 s) and the pinned word reads. Machine checks are clean.
Does it feel like the Sol reference? Partly. Beat (a) yes. Beats (b) and (c) are only matched on the audit numbers, not on what the viewer sees (details below). Four blockers.

## Blockers
1. **Hand-off (b) is a glide, not a hand-off.** HeadlineProof "But Mint flags three risks" (8.0–10 s) and CoinLeap "You left the Nifty for dollars" (35.3–37.8 s) are built at subtitle size, at ≈58 % H (not 49 %), and then slide down to the band over ≥0.6 s (three consecutive 0.3 s samples at 36.x: y 505 → 527 → 560 of 640). The spec's hand-off: statement bigger than the subtitle, centred at 49 % H, fully built and **still ≥ 0.73 s**, then ONE hard cut where position and size change in the same frame, no tween. Here there is no still read, no size step and no cut. The statement and the subtitle are the same line in the same size, so there is nothing to hand off.
2. **Flicker (c) is a cut sequence of different marks.** At 6.5–6.8 s the montage flashes Meta, Tesla, SpaceX, Microsoft at 0.1 s each, then the phone. Spec (c): "not a cut sequence of different shots; it is one zoom drawn at 15 Hz, accelerating then braking, then a long hold." Also the phone still is ≈1.1 s (6.9–8.0), the reference holds 1.23 s; the audit's "still tail 1.0 s" passes only because its target is the 0.13 s of beat (a).
3. **Subtitle contrast over photo B-roll.** At 17.0 s the accent word "stronger" is blue on the blue signage and sits on top of the "CURRENCY" lettering; the second line runs over the huge orange "EXCHA". There is no scrim. Same weaker problem on the Nasdaq photo (accent "US stocks" over the dark car, 2.5–4.1 s). Text over changing luminance needs a scrim, and the accent must hold ≥ 3:1 on the photo.
4. **The payoff labels are the smallest, faintest text in the reel.** Final CoinHome (41.7–44 s): "RUPEE · EXIT · TAX" are ≈27 px, pink at partial opacity, on a red glow. This is the only place the three bites are named, so a muted first-time viewer cannot map bite → risk. V11 payoff must read at a glance.

## Per-shot table (same material / same calm / one subject)
| shot | material | calm | subject | note |
|---|---|---|---|---|
| 0 CoinLeap out | ✓ | ✓ | ✓ | strong frame 0: red breaking line, lit Nasdaq, coin. Coin is ~140 px and its ₹ is edge-on and illegible at t=0 (reads "ᴍH"); readable by 0.3 s. Minor. |
| 1 UsMontage | ✓ | ✓ | ✓ | cadence right, black/white inversion works. Pinned "US" is 0.2 W wide (ref 0.35 W) and the marks sit small on blank cards, so it is quieter than the reference. Blocker 2 at its tail. |
| 2 HeadlineProof | ✓ | ✓ | ✓ | clean; blocker 1. |
| 3 CoinBites (1) | ✓ | ✓ | ✓ | best shot: spotlight, coin, three dotted bite outlines. |
| 4 FxSlot | ✓ | ✓ | ✓ | $ +16.7% → ₹ +10.5% is clear muted. Photo cutaway is heavy (blocker 3). For 1–2 frames "+16.7%" collides with the incoming "+10.5%" and the small coin (18.6 s). |
| 5 CoinBites (2) | ✓ | ✓ | ✓ | "That's just the first." lands. |
| 6 SellFloor | ✓ | ✓ | ✓ | the weakest risk to read muted: wall of tiles, grey SELL pill, tag, ramp. The words "few buyers" carry it. Minor. |
| 7 TaxClock | ✓ | ✓ | ✓ | 24 MONTHS clock plus ITR form is clear. |
| 8 CoinLeap back | ✓ | ✓ | ✓ | mirrors frame 0; blocker 1. |
| 9 CoinHome | ✓ | ✓ | ✓ | answers frame 0 (same line, same sign, same coin, now bitten ×3, comment bubble pops); blocker 4. |
| 10 EndBrand | ✓ | ✓ | ✓ | standard. |

## Questions asked
- **Reads as a new visual language, not a re-skin?** Yes (Freshness 0.24, colour Δ98 / Δ114, 92 % own shots). Devices are on screen: keynote-cyc stage, slot subtitle, inverting pinned word, coin round trip.
- **Hand-off vs spec (b)?** Fails (blocker 1).
- **Flicker vs spec (c)?** Fails (blocker 2).
- **Three risks clear to a muted first-time viewer?** Currency: clear. Tax: clear. Liquidity: the least clear, carried by the subtitle. They are not named until the last frame, which is why blocker 4 matters.
- **Last frame answers frame 0?** Yes, via CoinHome (the EndBrand card follows, as in golden).
- **Swipe-away moment:** none before 20 s; the 8–10 s statement (slow glide, nothing to see) is the weakest second; the 17–18.5 s heavy photo is the next.

## Fixes
- SHOT: HeadlineProof + CoinLeap(back) statement hand-off (blocker 1) · build the statement word by word at the 85 px ladder step (two lines allowed), centred at y≈49 % H, white, still for ≥ 0.73 s once complete (for HeadlineProof, the Mint card holds above it at ≤ 35 % H); then ONE hard cut (no glide, no tween) to the 44 px subtitle in the band, shown whole from its first frame. Remove the `slot-lift` glide for cues 4 and 14 and replace it with this cut (ENGINE if `slot-lift` cannot cut: add a `slot-cut` cue mode with that behaviour). Because spec (b); T29.
- SHOT: UsMontage flicker (blocker 2) · replace the 6.5–6.8 s Meta/Tesla/SpaceX/Microsoft flashes with ONE stepped zoom on the last mark (Amazon) into the phone tab: 14 states of 0.067 s, per-step scale ratios 1.012, 1.058, 1.115, 1.172, 1.25, 1.329, 1.365, 1.27, 1.142, 1.076, 1.042, 1.023, 1.011, 1.003 (total ≈ ×5), ending on the phone; then hold the phone still ≥ 1.23 s (thumb tap inside it). Because spec (c).
- ENGINE: slot subtitle over `broll` full photos (blocker 3) · add a bottom scrim (black 0→55 % over the lowest 30 % of the frame) and switch accent words to the `capDark` light tint (≥ 3:1) whenever a photo is behind the cue. Check at 17.0 s and 2.5–4.1 s. Because T-contrast / legibility.
- SHOT: CoinHome labels (blocker 4) · raise "RUPEE", "EXIT", "TAX" from 27 px to the 44 px ladder step, full opacity, white (or the bite's own colour at ≥ 4.5:1), kept off the coin and the red line; each appears on its own bite as it fills. No new words, no new size step. Because V11.
- SHOT: UsMontage pinned word (minor, pick up if the others land) · set the pinned "US" at the existing 177 px step (≈0.4 W, ref 0.35 W) and enlarge each mark to ≥ 0.6 W so the montage reads as full-bleed cards like the reference; keep ≤ 4 size steps. Because T28 / motion-spec (a).

## Minor notes (not blockers)
- Frame 0 coin: make the ₹ face-on for the first 0.2 s so frame 0 reads as a coin. "−11.8%" has no period on screen; show it through the line (e.g. the line's start dot dated "Jan"), not through added words.
- Subtitle orphans "away." alone on line 2 at 7.4 s.
- Nasdaq B-roll crops the N ("asdaq"); `broll[0].focus` to "0% 30%".

If loop 2 still shows blockers 1 or 2 (the sheet shows a glide or a cut sequence), ESCALATE to the editor.
