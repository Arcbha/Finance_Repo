# critic v3 · 2/2 · polymarket-india · ESCALATE · 1 blocker · 1 fix

This is a preview on estimated timings (voice 43.4 s, reel 45.1 s), so I ignored the stamp. style.txt has no ✗. Four of the five v3-1 fixes landed. The partial one is RollerShutters: Polymarket's sign and spotlight are now lit and Kalshi's sign is dim, but Kalshi's gate *interior* still glows at full strength from 4.5 to 9.6 s.

## Script (T19)
- **Hook ✓ · Re-hook ✓:** unchanged and strong.
- **Proof ✓:** now three beats. 1 May → "site went dark three weeks later" → "X account withheld". The jargon and the double "May" are gone, and 21 May is three weeks after 1 May.
- **Turn ✓ · Quotes ✓:** unchanged.
- **Payoff ✓:** closes the QUESTION.
- **CTA ✓:** one ask.
- **SEBI ✓ · Slop ✓.**
- **Minor (doc drift, not on screen):** three AV-table rows still describe the old cut:
  - The signature row reads "website / went / dark / May".
  - The gate tag reads "India: not on its own block list".
  - The B-roll row has the Wankhede bowl from the stands.

## Per shot
| # | shot | time | material | calm | one subject |
|---|---|---|---|---|---|
| 0 | PocketMarket | 0–4.5 | ✓ | ✓ | ✓ |
| 1 | RollerShutters | 4.5–10.3 | ✓ | ✓ | ✗ **The rival's light still competes.** The right gate's `.inner` sodium gradient sits at opacity 1 from entry. At 7.6–9.3 s the gate-floor luma is L/R ≈ 1.0 (target ≥ 1.5), so the eye goes to Kalshi's open, glowing doorway while the VO says "Polymarket never blocked India". |
| 2 | BreakerPanel | 10.3–14.0 | ~ two cards in the top third, an empty mid-frame (minor) | ✓ | ✓ |
| 3 | FloodlitBowl · lit | 14.0–16.8 | ✓ banks die on site/went/dark/later | ✓ | ✓ (URL strike still not visible; minor) |
| 4 | HeadlineProof | 16.8–19.8 | ✓ | ✓ | ✓ |
| 5 | ServiceTunnel + B-roll | 19.8–34.6 | ✓ The Wankhede daytime photo is gone. The IPL crowd photo is warm and brightly lit but reads as IPL. | ✓ | ✓ |
| 6 | FloodlitBowl · dark | 34.6–40.1 | ✓ | ✓ | ✓ |
| 7 | StandsPoll | 40.1–43.4 | ✓ crowd silhouettes read as people | ✓ YES 42.8 amber half, NO 43.24 blue half | ✓ |
| 8 | EndBrand | 43.4– | ✓ | ✓ | ✓ |

## T17 row by row
- **Ground ✓**
- **Light ✗:** shot 1, the right gate's interior is lit before "Kalshi".
- **Colour ✓ · Frame ✓**
- **Signature ✓:** I'd pause on it.
- **Subtitle ✓:** title design, no chips.
- **Story ✓ · People ✓**

## T9–T16
- **T9/T9b ✓:** comparison, signature ×2 (8.2 s), proof, three photos (none flashes) and the poll.
- **T11/T12 ✓:** camera v2; 0.92 reveals/s.
- **T13 ✓ · T14 ✓**
- **T15/T16 ✓:** frame 0 is moving and the re-hook lands at 4.47 s.
- **Viewer:** I stay past 3, 10 and 20 s. The old swipe point (69A) is cut.

## Left for the editor (ESCALATE — no third loop)
1. **SHOT: RollerShutters** (`shots/RollerShutters.js`, in the per-frame update next to `E.css(R.inner, …)`):
   - Set the right gate's `.inner` opacity to `0.2 * (1 - 0.8*d)` until `at.rightOn`.
   - Ramp it to `1 * (1 - 0.8*d)` over `rightOn → rightOn+0.2`, reusing lampR's flicker.
   - Leave the left `.inner` at 1.
   - Then re-check the gate floors at 7.6 s: target L/R ≥ 1.5. (T17 light, one subject.)

Minor notes (not blocking):
- **Poll hold:** the resolved poll, with both answers lit, holds only about 0.2 s before EndBrand sweeps in (`end:no`). Re-check after the voice.
- **Leftovers from v3-1:** the BreakerPanel mid-frame is empty, the FloodlitBowl strike-through is invisible, the Modi poster still sits at the edge of the Vaishnaw photo, and the AV table has the stale rows listed above.


---
Resolved after loop 2 by Claude Code (2026-10-29): Kalshi doorway .inner at 0.2 until rightOn, ramps with the sign flicker, dies with the shutter; gate floors at 7.6 s L/R = 3.25 (target ≥ 1.5). AV table rows updated. Re-rendered, audit PASS.
