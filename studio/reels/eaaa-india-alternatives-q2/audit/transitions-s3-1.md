# Transitions S1-S3 · loop 1 · FIX

Gates: linear 22% (6 moves, mostly benign), cuts outside kinetic 2 (one real, one false), median 0.30 s, curve variety OK. Ledger PASS (0 repeats).

## Hand-offs (looked at 30 fps / 15 fps strips)
- S1->S2 at 4.48 REAL PROBLEM. Theatre holds, then 3 frames (~4.50-4.57) of bare sage paper with a ghost of "dividend" replace it in ONE frame, then the dark theatre reappears (4.60) and the coin rim closes over it. Reads as a white flash/flicker before the iris, a pop and a stop-start, not a hand-off. The rim itself (rings, then closing to a coin, ~0.25 s) is good.
- Page turn ~10.97 FALSE CUT. It is not a scene cut: the chart is already on screen; the check is reading the "+4.9%" hero appearing in one frame (the stamp at tPct) and the caption word swap. Hero stamp pop is deliberate, but 1 frame is the pop-in; give it 4 frames.
- S2->S3 at 13.06 GOOD. Zoom into the 7 coin eases in with blur, S3 pulls back out of the same coin and settles (ease-out), 0.1 s overlap plus match-cut on the coin. Keep.

## Linear moves
- 2.43, 8.6 (0.13 s): sub-4-frame micro moves in S1/S2, not visible as linear. Ignore.
- 15.07 (0.90 s), 16.13 (1.30 s), 16.63 (0.83 s), 18.97 (0.73 s): S3 flows/coin streams, constant flow is correct for pipes and falling coins. Only fix if one is an element ARRIVING (label, chip); I saw none in the strips. Not blockers.

## Fixes
- shot 1 (ShadowShow) · SHOT: ShadowShow · shots/ShadowShow.js:220 (lampK/exitK, T_EXIT1 = N + 0.02) plus the S2 paper window (LedgerPost, capModes [0, N+0.22]) · the sage paper must not show before the rim closes: start S2 paper at the rim-closed frame (~N + 0.10) and keep the theatre dark continuously underneath, remove the 3-frame paper flash; fade the paper in with E.bez(.4,0,.2,1) over 0.12 s (overlap 0.12 s) · because stop-start / 1-frame pop at a scene hand-off (T32).
- shot 2 (LedgerPost) · SHOT: LedgerPost · shots/LedgerPost.js:284 (kh = pop(E.P(t, tPct, tPct + 0.14))) · 0.14 s ~ 4 frames is already the intent but the stamp renders in 1 frame (+4.9% full size at once): drive scale/opacity with E.bez(.34,1.3,.64,1) over 0.20 s starting at tPct - 0.03 so it lands on the word · because pops only as deliberate cuts in kinetic beats; hero lands slower than a chip.
- shot 3 (S3, optional) · none required; no change.
