# Pacing S1-S3 review, loop 1 (visual preview, estimated timing: structure only, no word sync)
Verdict: FIX (gates: metronome 0.36 > 0.26, hook energy 1.4 vs aim >= 2x; rest pass)

| | S1 hook 0-4.48 | S2 4.48-13.06 | S3 13.06-23.43 | whole |
|---|---|---|---|---|
| hits/10 s | 22.3 | 23.3 | 24.1 | 23.5 |
| gaps | .33 .77 .53 .37 .50 .26 .27 .70 .67 | median .40, 13 of 19 inside .30-.50 | median .40, 12 of 24 inside .35-.45 | median .40, CV .31, longest .77 |
| metronome (own est.) | ~11 % | ~42 % | ~50 % | 36 % |
| energy/s | .75 .99 2.46 2.16 | .69 .66 1.26 .71 1.43 1.01 .77 .46 | 2.2 1.4 .85 .89 1.1 1.0 .8 1.1 .8 | spikes 9.1 @4 s, 14.9 @13 s, 7.9 @14 s are the shot cuts |

Arcs
- S1: the only section with varied gaps, but it is not the densest stretch: 22 hits/10 s is the same as S2/S3, hook energy 1.4 (A 2.0x, C 4.4x). Energy peaks at 2-4 s (figure build) and the opening 2 s sit at 0.75-0.99, below the body. Ends on two long gaps (.70, .67) before the cut: it releases before the switch instead of ramping into it.
- S2: after the turn the reel locks to a 0.3-0.5 s grid for 8.5 s with no build and no breather. Strip 5.5-8.5 s: the coin stays put for ~1.4 s ("face value," on screen, nothing but the caption changes) then a ledger sum appears; reads as steady, not dead.
- S3: 24 hits at 0.4/0.4/0.37/0.43 (13.4-15.0) and 0.4/0.4/0.37/0.4 (17.4-19.0), then a 0.27/0.27/0.26 triplet (21.4-22.2) on "and charges them every year". Strip 16.5-19.5 s: the vault is static, one rolling counter does the moving, then loan/office tiles drop in at an even rhythm. Energy is flat ~1.0 from 15 to 23 s: no build to the fee payoff, no release.
Where the metronome comes from: S2 (fixed ~0.4 s line-by-line ledger steps) and S3 (pour/deploy/fee steps on a ~0.4 s grid), not the hook. The 0.27 triplet is a flicker burst with equal spacing, so it counts as a run instead of an accent.

Fixes (most important first)
- shot 0 (ShadowShow) · anchors.declared 1.863 -> 1.863 plus a 0.15 s flicker pair on its entry (add at 1.863 and 2.013), the stake entry anchors.stake 3.808 -> 3.65 so gaps run 0.2 / 0.5 / 0.2 then a ~0.8 s settle; and drop the opening slack: first hit on anchors.name 0.35 -> 0.2 · because rule 11/23, hook must be the densest stretch (>= 2x) and a calm opening 2 s reads weak.
- shot 2 (FundVault) · steps after "puts" (hits at 17.8 / 18.2 / 18.57 / 18.97) -> 17.845 (puts), 18.10, 18.688 (loans), 19.2 (offices) = gaps .26/.59/.51; and fee-meter clicks at 21.329 (charges), 21.48, 21.98, 22.178 (every, hero), then one clean hold to 22.9 (gaps .15/.5/.2/.7) · because rule 3 and 2: break the 0.4 s runs and the 0.27 triplet, put the one hold after "every year" (rule 9, keep the meter ticking).
- shot 1 (LedgerPost) · entries between anchors.face 6.338 and anchors.so 7.425 and between anchors.the 9.748 and anchors.ipo 11.813 -> stagger 0.3 / 0.55 / 0.8 s (e.g. face 6.338, 6.64, 7.19; stock 10.007, pct 10.982 hold, ipo 11.813) and add a slow push (>= 0.7 %/s) on the coin under the 6.4-7.4 s "face value" hold · because rule 3 (metronome ~42 %) and rule 10 (hold stays alive).
