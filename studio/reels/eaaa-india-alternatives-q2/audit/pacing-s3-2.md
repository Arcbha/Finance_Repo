# Pacing S1-S3 review, loop 2 (visual preview, estimated timing: structure only)
Verdict: ESCALATE (1 marginal gate left: energy contrast 6.24, want <= 6.01; every other gate passes)

| gate | loop 1 | loop 2 |
|---|---|---|
| hits/10 s | 23.5 | 21.8 |
| gap median / CV | .40 / .31 | .40 / .40 (pass) |
| metronome | 36 % | 17 % (pass) |
| longest gap | .77 | .87 at 21.37 (pass, <= 1.23) |
| hook energy | 1.4x | 2.6x of median (pass) |
| energy contrast p80/p20 | 3.62 (per caller) | 6.24 FAIL (> 6.01, stop-start side) |
| still share / run | 0 | 4 % / 1.0 s (pass) |
| beat CV | | .46 (pass) |
| word sync | | 27 % (estimate, judged after voice) |

Energy/s: .6 3.5 3.7 3.6 10.5 | .4 .4 1.3 .5 1.6 .8 .6 .1 | 22.9 6.0 1.0 1.1 .5 .8 1.1 1.0 .8 1.1 .7

Arcs
- S1: now the densest stretch (3.5 / 3.7 / 3.6 per s over 1-4 s, 2.6x), opening is no longer calm, hits ride 0.4 / 0.8 / 0.3 / 0.65, finishes into the cut at 4.33 with a 10.5 spike. Good.
- S2: grid broken (gaps .27 .57 .33 .30 .43 .47 .67 .50 .47 .37). Body energy 0.4-1.6 and one dip to 0.11 at 12 s (the calm read at 11.9, the single breather, ~1 s). Fine as a release before the S3 cut.
- S3 build into the fee payoff (strip 18-21 s, 20.5-23.5 s): a build is there. Deploy tiles drop at .6 / .5 / .3 gaps, the vault counter rolls 24,582 to 39,5xx then 40k-48k at an accelerating pace through "charges them", lands at 49,164 Cr with "every year" gold, then a single clean ~1.0 s read to the end. Gaps shorten 0.5 -> 0.27 then open to 0.87 at 21.37 (the one hold, right before the payoff word), exactly where the breather belongs. Motion never dies: counter and ticker keep going under the hold.
- Weak stretch: 16.5-18.5 s (energy .5-.8). Vault is static, only the counter creeps; tiles have not started. It is the flattest part of S3 and pulls p20 down.

Why contrast fails: the p80 is set by the two shot-cut spikes (10.5 at 4 s, 22.9 at 13 s) and p20 by the 0.1-0.6 troughs (12 s, 17-18 s). Raising the trough is the safe lever; do not soften the cuts (transitioner's curves).

Fixes (at most 3)
- shot 2 (FundVault) · counter/ambient move under 16.5-18.5 s ("raises ... puts it") -> add a slow push >= 0.7 %/s on the vault, or start the counter roll one beat earlier (~16.6) so energy there is >= 0.9 · because rule 10 (hold stays alive) and the contrast gate (p20 up lifts p80/p20 under 6.01).
- shot 1 (LedgerPost) · last 1 s before the calm read (11.0-12.0, energy 0.11 at 12 s) -> keep the read but add a 0.2 %/s ambient drift on the ledger so the breather is not a freeze · because stop-start (longest still 1.0 s) and p20.
- (optional, only if the two above do not clear 6.01) shot 1 -> shot 2 handoff · the 22.9 spike at 13 s -> transitioner to shorten the flash frame count by 1 · because contrast p80.

If the editor accepts 6.24 as a cut artefact, nothing blocks publish on pacing; word sync is for the voice pass.
