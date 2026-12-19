# Pacing S1-S3 · loop 1 · FIX

Render: renders/balrampur-chini-pla-plant-0-24.96s.mp4 (visual preview, estimated timing: structure only, word sync not judged).
Ledger: PASS (rhythm 0 repeats). Whole-reel gates all pass: 20.8 hits/10 s, gap median 0.43, CV 0.46, metronome 0.19, longest gap 1.0 s (10.3 s), hook energy 1.8, still share 0.

## Per section (hits measured off the render, energy = motion per second / reel median)
| section | window | hits | hits/10 s | gap med | gap max | gap CV | energy per second |
|---|---|---|---|---|---|---|---|
| S1 hook | 0-4.16 | 9 | 21.6 | 0.39 | 0.90 | 0.49 | 1.1 2.8 1.5 1.5 (peak at 1 s, tails off to the turn) |
| S2 explainer | 4.16-11.17 | 14 | 20.0 | 0.47 | 0.86 | 0.33 | 5.2 (turn) 2.0 1.3 1.1 1.7 1.4 0.6 (decays to a hold) |
| S3 set piece | 11.17-24.96 | 29 | 21.0 | 0.45 | 1.00 | 0.40 | 5.3 (entry) 1.0 0.55 0.5 0.7 0.55 0.7 1.05 0.8 0.8 0.8 0.9 0.8 0.9 |

## Arcs
- S1: has its own arc. Densest stretch of the reel, hits every 0.3-0.5 s, hot peak at 1 s, resolves into the turn at 4.0/4.27. Good.
- S2: has an arc. The turn spike (5.2) hands over cleanly, then a steady decay into the "NOT RUNNING YET" read at ~9.9-10.3. Gap CV 0.33 is the lowest of the three (0.47 / 0.43 / 0.5 runs of near-equal gaps at 5.4-7.6 s); mild metronome, not a failure.
- S3: loses momentum. The entry hit is strong (5.3, the medium jump 10.9-11.2), then energy drops to 0.5-0.7 for 12-17 s and never climbs back: 18-24 s sit at 0.8-0.9. The hit COUNT is fine (21/10 s) but most hits are caption changes, not the machine. Strip at 17-21 s: the tank stands still and empty for ~1.3 s (caption "already makes. At full capacity," unchanged), the pink fill only starts at ~18.3 s, the "₹2,000 Cr" lands at ~20.6 s. So the set piece has no build toward its biggest figure and no clean read of it: it is flat, then ends. The 2,000 Cr is the payoff of S3, and the energy around it (0.8-0.9) is the same as everywhere else.
- S2 to S3 seam: the 10.3 hold then hard jump (0.6 to 5.3) is a deliberate interrupt and reads fine; not a gap problem.

## Fixes (most important first)
- shot 3 (PlantSection) · anchors / props timing of the tank fill (the fill and the pipe flow) → start the fill at `at.makes` (15.85) and run it as an accelerating ramp that peaks as `figEnd` (20.64) lands; keep the conveyor/stirrer moving through 14.5-18 s so the tank is never idle · because PACING: every frame in motion; build into the biggest number (S3 flat 0.5-0.9 energy for 13 s).
- shot 3 (PlantSection) · `at.figEnd` / `at.year` → make the ₹2,000 Cr count-up the loudest event of S3 (energy ≥ 2.0 around 19.5-20.6 s: fill surge, pipe pulse), then hold the figure as a clean ≤ 1.2 s read at 20.8-22.0 before the "a third more" ratio begins at 21.8; · because PACING: payoff gets one clean read, one energy peak per section.
- shot 3 (PlantSection) · hit spacing 12.1-14.5 s and 21.6-24.9 s → vary gaps: currently 0.5/0.5/0.5 then 1.0 (14.5); use 0.3-0.4 snaps on "plastic called PLA" (12.13/12.59/12.77) then a 0.9 s travel, and in the tail stagger the base-revenue comparison 0.35/0.6/0.9 instead of evenly 0.4 · because PACING: no run of equal gaps; builds and releases.

(S2 optional, not blocking: re-anchor the 5.4-7.6 s run so gaps are not near-equal.)

Verdict: FIX (3). Re-check after the setpiece-director applies the S3 energy ramp.
