# critic v3 · 1/2 · polymarket-india · FIX · 5 blockers · 5 fixes

This is a preview on estimated timings (45.9 s of voice), so I ignored the stamp. style.txt has no ✗. Earlier critic-1/2 files judged the old 33 s cut and don't carry over.

## Script (T19, read as a 25-year-old IPL bettor in Indore)
- **Hook ✓:** "Your cricket bet still goes through. That's the problem." It's 6 words, works with zero context, matches frame 0 (phone, cricket market, YES tap) and opens a loop.
- **Re-hook ✓:** "India blocked Polymarket. Polymarket never blocked India. Rival Kalshi did." This chiasmus is the best line in the reel.
- **Proof ✗ (blocker):** the proof runs four platform facts in a row (10.4–22.6 s, 12 s), and none of them mentions "you".
  - "MeitY named Polymarket under Section 69A" is ministry jargon to a bettor. It's the 4th proof point where the skill allows 2–3, and it's where I'd swipe (13.8–17.3 s).
  - "Since 1 May … dark in May" says "May" twice, and the chronology blurs.
- **Turn ✓:** "Banks can't process bets. Users slip in by VPN, with USDC." This is concrete and is about the viewer's money.
- **Quotes ✓:** both are faithful to notes.md. Vaishnaw's line is the Business Today headline verbatim. Kharge's "will go offshore" condenses "forced to play on offshore servers".
- **Payoff ✓:** "Who protects your money there? … No Indian rule comes with you." It closes "That's the problem".
- **CTA ✓:** there is one ask, and it's natural.
- **SEBI ✓:** no buy/sell call.
- **Slop ✓:** no banned phrases, and no line could be swapped into another reel.

## Per shot (0-based)
| # | shot | time | same material | same calm | one subject |
|---|---|---|---|---|---|
| 0 | PocketMarket | 0–4.5 | ✓ | ✓ tap → pay row → shutter | ✓ |
| 1 | RollerShutters | 4.5–10.3 | ✓ | ✓ | ✗ **Light is inverted:** from 5.2 to 9.4 s Kalshi's gate glows brighter than Polymarket's, which is supposed to be the open one. The tag "India not on its own block list" is tiny and ambiguous ("its"?). |
| 2 | BreakerPanel | 10.3–17.3 | ~ a 2×2 card grid, the most slide-like frame | ✓ | ✓ but carries the jargon line |
| 3 | FloodlitBowl · lit | 17.3–19.3 | ✓ | ✓ punch on "dark" | ✓ (strike-through of the URL not visible at 18.9 s; minor) |
| 4 | HeadlineProof | 19.3–22.3 | ✓ | ✓ | ✓ |
| 5 | ServiceTunnel (+ B-roll 27.4–37.1) | 22.3–37.1 | ✓ a gate grille, BARRED, the tunnel, the USDC coin | ✓ | ✓ It reads cleanly muted. The B-roll tail breaks it: Wankhede at 35.7–37.1 s is a **daytime** Test-match photo (blue sky, whites). That's off-world and not IPL. |
| 6 | FloodlitBowl · dark | 37.1–42.6 | ✓ | ✓ one pull | ✓ |
| 7 | StandsPoll | 42.6–45.9 | ✓ | ✗ **Yes/No collapse:** YES (45.29) and NO (45.39) light 0.1 s apart, so the half-stand wave never reads. The stands look like a starfield, not people. | ✓ |
| 8 | EndBrand | 45.9– | ✓ | ✓ | ✓ |

## T17, row by row
- **Ground ✓:** a violet night ground.
- **Light ✗:** the daytime Wankhede photo, and the inverted gates.
- **Colour ✗:** the Wankhede photo's blue sky and green grass.
- **Frame ✓**
- **Signature ✓:** I would pause on the bowl going dark. It appears twice, 7.4 s in total.
- **Subtitle ✓:** sodium, with a key word at 2× and no chips. It's title design.
- **Story ~:** a 69A sag.
- **People ✓:** two ministers and the crowd.

## T9–T16
- **T9/T9b mix ✓:** proof, comparison, signature, B-roll and the poll. The photo run (27.4–37.1 s) is acceptable once it's three photos, each ≥ 2.5 s (fix 2).
- **T11/T12 ✓:** one zoom direction per shot; 0.94 reveals/s.
- **T13 ✓:** Polymarket vs Kalshi.
- **T14 ✓:** all photos upright.
- **T15/T16 ✓:** frame 0 is moving and the re-hook lands at 4.5 s. Minor: the stake ("Blocked in India") is only on screen at 4.1 s.
- **Viewer:** I stay past 3 s and 10 s. The swipe point is 13.8–17.3 s (69A).

## Fixes
1. **DIRECTOR · script:** apply each change below exactly. (T19 flow: proof capped at 3, jargon cut.)
   - **[proof] narration:** delete `MeitY named Polymarket under Section {69A|sixty-nine A}. <break time="0.3s" />`. Replace `The website went *dark* in May.` with `Polymarket's site went *dark* three weeks later.` The source is notes.md (block order 21 May).
   - **Delete:** the AV row for "MeitY named Polymarket under Section 69A."
   - **Shot 2 BreakerPanel props.breakers:** keep the first two only.
   - **Shot 2 BreakerPanel anchors:** trips → `["word:May","word:banned"]`, warns → `["word:money"]`.
   - **Shot 3 FloodlitBowl anchors:** in → `word:site-0.6`, board → `word:site`, cuts → `["word:site","word:went","word:dark","word:later"]`.
   - **Then:** re-run the estimate.
2. **broll[2] (IPL crowd):** set images → `["assets/photo-fans.jpg"]` and at → `["word:go-0.1"]`. Keep out → `word:money#2`. This drops the daytime Wankhede photo. (T17 light/colour, T9: no 1 s photo flashes.)
3. **Shot 1 (RollerShutters) · props.left.tag:** set to `"Still open to India"`. (T8 plain fact; the current tag's "its" is ambiguous.)
4. **SHOT: RollerShutters.** From `leftOn` to the end of the shot, the left (Polymarket) gate is the lit one: warm spill out of the open shutter at ≥ 1.5× the right gate's luma. Kalshi's gate stays dim until `rightOn` and goes dark at `rightShut`. Today it's inverted from 5.2 to 9.4 s. (T17 light, one subject.)
5. **Shot 7 (StandsPoll) · anchors.no:** set to `word:no`. Also **SHOT: StandsPoll**: give the stands below the screen a visible crowd silhouette band (like FloodlitBowl's near stand), so the YES/NO half-wave reads as people, not stars. (T17 people; the CTA payoff is invisible today.)

Minor notes (not blocking):
- The FloodlitBowl URL strike-through isn't visible on the first appearance.
- The Vaishnaw photo has a second face (a Modi poster) at the left edge. Crop it to the right if assets allow.
