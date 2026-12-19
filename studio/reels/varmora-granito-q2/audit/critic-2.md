# critic 2/2 · varmora-granito-q2 · ESCALATE

Preview on estimated timings. I ignored the stamp and judged timing only roughly.
2 blockers · 4 fixes. Loop 2 is the last loop, so the blockers below go to the editor.

## Machine checks
- Every check passes. The longest gap is 1.35 s (from 6.17 s). Camera v2 has 3 accents. Cadence is 0.87 reveals/s. The signature shows twice for 5.6 s. 85% of cues use the kiln subtitle, with no chips. B-roll is 20%, from 4 upright photos. Own shots fill 87% of the runtime. Freshness is 0.31.
- The machine does not measure the safe zone under camera scale. Both blockers below are safe-zone problems.

## Loop-1 fixes, checked on the frames
- ✓ Kajaria: spoken "2.6%", card −2.6%, landing at 26.53. The 25.51 to 27.11 idle is gone.
- ✓ ₹148 IPO level: comes in whole with a focus-in at 30.4. No ₹0 or partial values.
- ✓ Gas main and dial in the cold kiln sit at x ≈ 820. The relit kiln draws none.
- ✓ PalletStack: "Q2 PROFIT" and ₹44 Cr start at x ≈ 140.
- ✓ Cold kiln: the burners are out and "GAS CUT" shows from about 9.1 s. The gas photo starts dissolving in at 9.85, so the kiln holds about 0.8 s after "shut". The shut state now reads.
- ✓ Cue 12 serif is gone. "clear:" uses the kiln style.

## Per shot
| # | Shot | Same material? | Same calm? | One subject? | Notes |
|---|---|---|---|---|---|
| 0 | TileHook 0–3.5 | ✓ glazed tile card, Inter | ✓ roll-in, one climb | ✓ +206% | The hero is on screen by 0.4 s and lands on "206". Pass. |
| b | B-roll 1 3.5–7.5 | ✓ colour photos, name lower-third, small scrim | ✓ | ✓ | "below its IPO price" plays over a bathroom photo. That is fine for company context, but see note 2. |
| 1 | RollerKiln cold 7.5–9.9 | ✓ | ✓ the gutter-out is the one move | ✓ | Pass. |
| b | B-roll 2 9.9–12.7 | ✓ | ✓ | ✓ | Gas cylinders, then a dispatch bay. Literal, not metaphor. Pass. |
| 2 | PalletStack 12.7–16.7 | ✓ | ✓ stack plus count | ✓ ₹44 Cr | Pass. |
| 3 | HeadlineProof 16.7–19.1 | ✓ | ✓ focus pull, highlight | ✓ | Pass. See note 1. |
| 4 | SampleBoard 19.1–29.1 | ✓ | ✗ the board sits about 1.2× too large for 10 s | ✓ | **Blocker.** The pull's pre-zoom (moves[2], amt 0.14, held from 19.122) plus the phrase steps (lvl 0.045 by 25.5) scale the 90–887 board to x ≈ 0–985 on screen. "SINCE LISTING · 29 SEP" and the Varmora/Kajaria cards are cut at the left edge (x = 0). The Nifty/Somany cards reach x ≈ 985, past the 887 margin, under the platform buttons. The second row's bottom (y ≈ 1350) runs into the caption band (1320–1450): the "Kajaria down 2.6%, Somany 10%." captions touch the card bottoms from 25.5 to 29.1. |
| 5 | RollerKiln relit 29.1–31.1 | ✓ | ✓ fire sweeps, laser draws | ✓ ₹148 (₹135.12 is secondary) | **Blocker (safe zone).** At rest, the right edges of "IPO PRICE", ₹148 and the laser line sit at x ≈ 903 (past 887). The left edge of the laser body sits at x ≈ 54 (inside the 70 px margin). Also, ₹148 is fully settled at about 30.8 and the EndBrand sweep starts at 31.12, so the payoff gets about 0.3 s of settled read. |
| 6 | EndBrand 31.1– | ✓ | ✓ | ✓ | Pass. |

## Rules
- v1 contrast: no caption plates (only small scrims over photos), no stacked clutter, no template labels, and a hero in the first second. Pass.
- T9 signature: RollerKiln is the most graphic idea and returns at the payoff, not adjacent, for 5.6 s. The cold state now reads as "shut". Pass.
- T9b mix: hook figure, two B-roll pairs, news proof, comparison board, pallet figure, signature, end. A mix, not a slideshow. Pass.
- T10 subtitle: the kiln conveyor style is calm and has no chips. The two wipe cues on photos are acceptable. Pass.
- T11 camera: inside each shot the camera only steps inward, and the pull-out lands on the RollerKiln entry. That pull's pre-zoom is what over-scales SampleBoard (blocker above). No zoom goes in then out within one shot. Pass on grammar, fail on its effect.
- T12 cadence: sense groups, 0.87/s, no word-by-word pops. Pass.
- T13: "Tile makers" is followed by Kajaria and Somany. Pass.
- T14: 4 photos, all upright. Pass.
- T8: no line or label decodes a metaphor. The kiln is literal Morbi hardware. Pass.
- Novelty: roller-kiln, caption-kiln, tile-hook, sample-board and pallet-stack read as new. Glaze-floor still looks like a plain cream grid (minor, carried over from loop 1).
- Stagnation: 87% own shots and no stale cards. Removing the serif fixed the main echo of vodafone-idea-q2. The cream ground and orange end card remain a family resemblance (minor).
- Viewer: I would stay past 3 s (climbing +206%) and past 10 s (kiln goes dark, then photos). The swipe risk is 23–25 s: SampleBoard has held since 19.1 with empty dashed slots, and it is zoomed so tight that it feels cramped. A pattern break comes about every 2.5–4 s everywhere except that 10 s board, where the flip at 21.7 and the peer drops at 25.5/27.2 carry it. The idea is fresh (0.31), not a reskin.

## Fixes
- moves[2] (kind "pull", at "word:line-0.26", amt 0.14) → remove · because SampleBoard over-scale: its held pre-zoom puts the board at x 0–985 and y up to 1350 (safe zone left 70 / right 887; caption band 1320–1450). Camera accents go 3 → 2, still within v2.
- SHOT: SampleBoard · in shots/SampleBoard.js change `SZ = 375, XS = [90, 512]` to `SZ = 360, XS = [100, 500]` (YS unchanged). The board then spans x 100–860 and y 400–1182, so with the 1.045 phrase-step zoom it stays inside x 70–887 and above y 1300 · because safe zone and caption-band collision.
- SHOT: RollerKiln · relit state: shift the level group (the "IPO PRICE" label, the ₹148 value, the laser line's right end and the FIRING chip) so every right edge sits at x ≤ 870. Move the laser body so its left edge is at x ≥ 80. No other change · because safe zone (right 887, left 70).
- shot 6 (EndBrand) · anchors.in → "end:rupees+0.45" · because the payoff ₹148 level settles at about 30.8 and is swept away at 31.12. 0.45 s gives it about 0.75 s of read. Length stays at voice end + 1.75 s.

## Notes (minor)
1. HeadlineProof: the Mint subhead in the screenshot says "1.60% higher at ₹135" while the card and the voice say 1.7% (computed from prices.json). It can't be read at phone size, but the editor should know the two disagree.
2. DIRECTOR (next reel, not this one): the hook's twist line ("below its IPO price") plays over product photos. The ₹148-vs-₹135 tension first appears at 30 s. An earlier glimpse of the level would set up the payoff.

## Left for the editor (ESCALATE)
1. The SampleBoard safe-zone and caption-band collision (fixes 1 and 2).
2. The RollerKiln relit level group sitting in the left and right margins (fix 3; the director's shot).
The machine audit can't catch either one. Both come from camera scale or layout at x/y, so a future style-audit check could catch them: content bbox outside x 70–887, or crossing y 1320, at the camera's actual scale.
