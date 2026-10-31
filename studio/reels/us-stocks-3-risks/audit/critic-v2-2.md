# critic v2 2/2 · us-stocks-3-risks · ESCALATE · 2 blocker(s) · 3 fixes

Judged: audit/style.txt (all ✓), style-sheet.jpg, renders/us-stocks-3-risks.mp4 scrubbed at 2 Hz for the whole 50.5 s, 15 Hz strip across the 3.6–4.4 s hand-off, full-res stills at 13.0, 16.6, 25.7, 41.3, 45.6 s.

## Loop-1 blockers, checked on the frames
1. B-roll over the explainers: RESOLVED. Phone and coin-on-notes photos are gone. TaxClock now shows from "Sell within two years," (clock hand sweeps, 24 MONTHS readable while the voice says two years), then the slab ladder + salary slip on "taxes the gain like your salary." B-roll is 10 %, two photos, first one at 30 s after both explainers. The payoff line now has the coin landing on a passbook page with a green credit tick on "rupees".
2. Subtitle breaks on function words: MOSTLY RESOLVED. Lines read by sense ("and India taxes the gain / like your salary.", "You left the Nifty / for dollars,", "but your gain / comes home in rupees"). Residual (minor): transient reveal groups still hang for ~0.4 s on "Send this to", "can have", "So each dollar brings", "but your gain comes". Not a blocker.
3. Dissolve at 3.8–4.1 s: RESOLVED. The 15 Hz strip shows Amazon + "US" held clean, then one-frame cut to the ₹ coin on white; no overlap. The only pop, as audited.
4. ExplainBuy multiplication: RESOLVED. A tile-size $ coin slides onto a lavender ₹ note stack (reads as notes), flips to ₹, the stack resolves into YOU PAY ₹2,28,000 beneath the 10 tiles. A muted viewer gets 10 shares × dollar × rupee-price = one rupee total.
5. ExplainFx "fewer": RESOLVED (reads). The 18-disc stack sits just under its dashed outline and a red dotted 19th disc hovers above it. It floats ~100 px above the gap rather than on it (minor).

## Blockers remaining
1. **Exchange-booth photo (broll[1], 40.0–42.8 s) fights the film (T8, T17).** The mono crop is a black-stage look, good, but the cover-crop leaves huge white lettering "NCY … BETTER RA[TE] … EXCHA" across the top third and a ghost "CURRENCY EXCHA / 交换" band right where the subtitle sits (subtitle text overlaps "CURRENCY"). A giant "BETTER RATE" sign in the reel about getting fewer rupees contradicts the line, and the signage is louder than the two people, so the shot has no one subject and the subtitle loses contrast. It is the one Discovery-side moment in the reel. Colour was fixed; the lettering was not.
2. **ExplainBuy collision (≈15.3–19 s, T31 craft floor).** When the tiles step up one notch for "$ +16.7 %" (stepped zoom), the top tile row touches/overlaps the Google mark: the descender of the "g" is cut by the tiles (still at 16.6 s). At 13 s there is a clean ~30 px gap, so the step-up eats it. On the longest explainer, on the logo the whole reel is built on, this reads unfinished.

## Per-shot table (material / calm / subject)
| # | shot | span | material | calm | subject | note |
|---|---|---|---|---|---|---|
| 0 | CoinLeap out | 0–1.75 | ✓ | ✓ | ✓ | arresting frame 0, stake readable muted |
| 1 | UsMontage | 1.75–4.1 | ✓ | ✓ | ✓ | white/black flips on the metronome; clean exit |
| 2 | CoinFlip | 4.1–6.4 | ✓ | ✓ | ✓ | the one cut; coin flip ₹→$ is the best small beat |
| 3 | ExplainBuy | 6.5–18.8 | ✓ | ✓ | ✓ | picture-led; logo/tile collision at step-up is blocker 2 |
| 4 | ExplainFx | 18.8–30.0 | ✓ | ✓ | ✓ | balance, drop, stack, shrinking bar all land muted; subtitle slab top edge still hard (minor) |
| 5 | SellFloor (+ NYSE) | 30.0–35.0 | ✓ | ✓ | ✓ | NYSE still generic for "smaller" stocks, acceptable; tag stepping down reads |
| 6 | TaxClock | 35.0–39.8 | ✓ | ✓ | ✓ | fixed; 24 MONTHS lands with "two years" |
| B | exchange booth | 40.0–42.8 | ✗ | ✓ | ✗ | blocker 1 |
| 7 | CoinLeap back | 42.8–47.6 | ✓ | ✓ | ✓ | loop closes; −11.8 % hero baseline sits on the subtitle slab edge and its bottom is clipped (minor, fix 3) |
| 8 | EndBrand | 47.6–50.5 | ✓ | ✓ | ✓ | standard |

## Steps 13–16
- Context/chain: every shot adds to the last; frame 0 (coin off the red Nifty line toward Nasdaq) is answered by the coin landing back on the line with a passbook. No on-screen glosses, text ≤ 5 words. V10 ✓, V11 ✓.
- Kinetic/type: pinned US over snapping logos, 10-tile stagger, balance swing, coin-stack build, ₹/$ bars; coin returns six times in new states. One type system, four sizes. ✓
- Craft floor: entrances and exits ease; the only pop is the deliberate 4.0 s cut. Worked example is explained graphically, uncovered, before any photo. ✓
- Script read aloud: plain, no listicle or journalese; "Sell within two years," makes the 24-month clock concrete; "so you get stuck selling cheap" is plain. CTA natural. ✓
- Netflix vs Discovery: ground, light, colour, signature, subtitle and people rows are Netflix except the booth photo's signage (blocker 1).
- Premium product-launch film all the way through? Yes for 0–40 s and 42.8–50.5 s. The two defects are local and small to fix; neither is an idea problem.

## Fixes
- broll[1] (exchange booth) · images → a mono photo of a person at a forex counter or teller window with no legible large lettering (fetch with `engine/assets.py us-stocks-3-risks --photo "..."`, check contact.jpg), keep `tone: mono`, `at`/`out` unchanged so the share stays 10 % · because T8 / T17 (signage competes with the subtitle and says "BETTER RATE")
- SHOT: ExplainBuy · when the tiles step up for "$ +16.7 %", move the Google mark and "MINT'S EXAMPLE" tag up with the grid (or lift the tiles ≤ 12 px) so a gap of ≥ 24 px stays between the logo and the top tile row for the whole 15–19 s step · because T31
- SHOT: CoinLeap (shown at 42.8–47.6 s) · lift the −11.8 % hero by ~16 px so its baseline clears the subtitle slab edge · because T31 (minor)

## For the editor (ESCALATE: what is left)
- Blockers 1 and 2 above. Both are small and mechanical; with them done the reel is a PASS on this critic's reading. No idea-level or script change is needed.
- Minor, no action required: transient subtitle groups hanging on "to / can have / brings / comes" (ENGINE request, not blocking: avoid ending a reveal group on a function word); red 19th disc could sit nearer the gap; subtitle slab top edge on dark shots.
