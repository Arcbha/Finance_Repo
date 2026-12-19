# critic 2/2 · us-stocks-3-risks · PASS · 0 blockers · 0 fixes

Judged: audit/style.txt (all ✓, incl. Motion vs reference for all three borrowed beats), audit/style-sheet.jpg, fresh render renders/us-stocks-3-risks.mp4 (frames at 9.5–10.3, 37.3–38.2, 5.5–8.0 at 15 Hz, 3.0, 17.0, 41.9–45.5).

## Loop-1 blockers, checked on the frames
1. **Hand-off (b): FIXED.** HeadlineProof 9.5–10.0 s: "But Mint flags / three risks" built whole at 80 px, white/blue accent, centred at ≈58 % H, still for the full window; at 10.1 s ONE frame swaps it for the 44 px subtitle "that can eat your gain." in the band (shutter wipe passes at the same moment, no glide). CoinLeap 37.3–37.8 s: "You left the / Nifty for dollars," still 2.2 s (only the coin animates), then at 37.9 s one hard cut to the photo B-roll with the 44 px subtitle "but your gain still comes home in rupees." Size and position change in the same frame, no tween. Reads as statement → subtitle.
2. **Flicker (c): FIXED.** 5.5–8.0 s at 15 Hz: Tesla, then SpaceX only; the SpaceX mark is zoomed in steps (small → PACEX → ACEX, accelerating then braking), then the phone card grows from the same centre to full frame in 4 steps and holds ≈1.7 s with the tap ring on 3M. One zoom, one long hold. No Meta/Tesla/Microsoft flashes in the zoom.
3. **Subtitle over photos: FIXED.** 17.0 s: "but the rupee gets stronger while you hold," white on a bottom scrim, accent in light tint, legible over the CURRENCY/EXCHA lettering. 3.0 s Nasdaq: "so you're eyeing US stocks?" with light-tint accent, legible. 37.9 s banknote photo: legible.
4. **Payoff labels: FIXED.** 41.9–44 s: RUPEE / EXIT / TAX at 44 px, white, full opacity, each on its own bite, clear of coin and red line; the comment bubble pops without new words. A muted viewer can map bite → risk. Final frame: EndBrand answers frame 0 with the same coin device already seen at CoinHome.

## Steps 13–15 once more
- **Context, chain, loop, text budget:** max 4 shot words at once (audit ✓). No scale or method notes, no glosses. Frame 0 is an image (red breaking line, lit Nasdaq, coin), not a diagram. Chain holds: stake → Mint proof → three bites → each risk → "You left the Nifty for dollars" → CoinHome with the three bites named. V10 ✓ (0 repeats).
- **Kinetic, assets, type:** pinned "US" over snapping marks (1.84 snaps/s), repeating rupee-coin ×5 changing state (whole, bitten ×3, sliver, bitten at home). 34 assets. 4 size steps; statements hand off into the subtitle with no echo.
- **Motion vs reference:** all three beats pass. Cadence 0.467 vs 0.533 s (inside ±0.08), zoom still tail 1.73 = 1.73 s, hand-off still 2.2 s vs 0.93 s with a clean cut. The statement is held longer than the reference, which is a legitimate read hold rather than a defect.

## Per-shot table (material / calm / subject)
| shot | material | calm | subject | note |
|---|---|---|---|---|
| 0 CoinLeap out | ✓ | ✓ | ✓ | strong frame 0 |
| 1 UsMontage | ✓ | ✓ | ✓ | one stepped zoom into the phone, then a hold |
| 2 HeadlineProof | ✓ | ✓ | ✓ | statement then one-frame hand-off |
| 3 CoinBites (1) | ✓ | ✓ | ✓ | spotlight, coin, dotted bites |
| 4 FxSlot | ✓ | ✓ | ✓ | $ → ₹ clear muted; photo cutaway now legible |
| 5 CoinBites (2) | ✓ | ✓ | ✓ | |
| 6 SellFloor | ✓ | ✓ | ✓ | weakest muted read, carried by "few buyers" (loop-1 minor, unchanged) |
| 7 TaxClock | ✓ | ✓ | ✓ | |
| 8 CoinLeap back | ✓ | ✓ | ✓ | statement then one-frame hand-off |
| 9 CoinHome | ✓ | ✓ | ✓ | labels legible, answers frame 0 |
| 10 EndBrand | ✓ | ✓ | ✓ | standard |

## Netflix or Discovery
Black stage / white cove, one lit coin, full-bleed photos with scrim, slot subtitle as the reel's own type. Netflix side on every row. Not a re-skin of alphabet-q3-cash-burn or the paper-card reels.

## Minor notes (not blockers)
- The dark caption-band slab under CoinLeap and CoinHome (below ≈63 % H) has a visible hard top edge; a softer gradient would remove the "plate" feel.
- Nasdaq B-roll still crops the "N" ("asdaq" at 3.0 s); `broll[0].focus` "0% 30%" (loop-1 minor, not applied).

## Fixes
None.
