# critic 2/2 · ai-credit-spreads · PASS

This is a preview on estimated timing. I ignored the stamp and judged timing only roughly. I read style.txt (all ✓), the style sheet, critic-1 and the timeline, and scrubbed the rendered frames at 0–3.5, 4.3–6.3, 9.9–15.9, 17.3–21.5 (every 0.1 s across the board's regroup), 22.0–25.5 (captions over the photos), 26.0–32.3 and 31.3–32.1 (the last caption change).

## Verdict: PASS · 0 blockers · 0 fixes · 2 minor notes

**Critic-1 blockers, both resolved**
1. The gap is gone. The longest gap is now 1.40 s (machine ✓), and the marigold rule drops at 28.46 on "picked", landing by 28.6.
2. The stake reads muted. +15.8% is final by 1.5 s (count t:0 → "fifteen" at 1.64). At 0.5 s the screen shows "Your IT stocks" plus a green count that is already climbing. The Nifty 50 +0.3% bench shows on "eight" (2.55).

**Critic-1 fixes, all applied**
- PlayersBoard: the TCS bar now ends about 40 px before "+22.3%" in a fixed value column. The tall empty card is gone. The reading card regroups upward cleanly between 17.4 and 17.6, with a 0.1 s overlap mid-morph that is acceptable.
- Stacked clutter: when Fairwater exits at 13.3–13.6, only paper and the incoming board show. HeadlineProof no longer sits underneath. ✓

## Per shot

| # | Shot | t (est.) | Same material? | Same calm? | One subject? |
|---|---|---|---|---|---|
| 0 | RallyTape | 0–4.46 | ✓ paper card, Inter, gain tier, a quiet dashed bench | ✓ one count, one pen draw | ✓ +15.8% is the hero by 1.5 s |
| 1 | Seismograph (quake) | 4.46–7.20 | ✓ chart paper, brass roller, plain label | ✓ one whip, one tremor on "ran" | ✓ the trace |
| 2 | HeadlineProof | 7.20–10.93 | ✓ highlight on "risk-off", tags inside the frame | ✓ focusPull, then the highlight | ✓ |
| b | B-roll Fairwater | 10.93–13.31 | ✓ colour, upright, clean name tag. It exits onto bare paper | ✓ | ✓ literal (AI spending) |
| 3 | PlayersBoard | 13.31–21.86 | ✓ station-log card, loss/gain tiers, values clear of the bars | ✓ the count, then one regroup, then rows on their names. ~ The compact card is label + flat trace only from 13.31 to 15.83 (note 1) | ✓ −2.6% leads, the three players follow, Nifty 50 is faint |
| b | B-roll Griffin → Gray | 21.86–26.30 | ✓ upright, per-image name tags. ~ Cue 8 (wipe) puts a dark band under "Ken Griffin warns of a bubble" (note 2) | ✓ | ✓ one face at a time |
| 4 | Seismograph (duel) | 26.30–32.11 | ✓ same instrument, two pens, marigold rule | ✓ pull out once, the rule drops on "picked", the Nifty IT label marks on "haven't" | ✓ the calm pen against the shaking pen |
| 5 | EndBrand | 32.11–33.81 | ✓ golden end card in marigold | ✓ sweep | ✓ |

## v1 failures
There are no template labels and no chips. A hero figure is up in the first second. There is no stacked clutter. On caption plates, see note 2: one cue is plated, and only over a photo.

## Signature and mix (T9, T9b, T10) ✓
- **T9:** Seismograph is the most graphic idea. It appears twice for 8.6 s, not adjacent, and the duel answers the quake.
- **T9b:** 85% of the cues are in the reel's own seismo subtitle. It is calm and premium, with 0 chips.
- **T10:** the reel mixes news proof, price/graph, comparison, the signature twice and B-roll at 20% (3 photos). It is not a slideshow.

## Camera, cadence, photos, players (T11–T14) ✓
- **T11:** each move goes one direction: whip 4.46, punch on "gains", pull 26.6. No shot zooms in and back out. The board's upward regroup is a layout change, not a camera pulse.
- **T12:** 0.93 reveals/s in sense groups. No word pops on its own except the deliberate "Have" → "you?".
- **T13:** TCS, Infosys and HCLTech appear, with the Nifty 50 bench.
- **T14:** all three photos are upright.

## Stakes and hook (T15, T16) ✓
- **Frame 0:** paper with the guilloche turning. The card is in by 0.1 s and the count is running.
- **The stake by 0.5 s:** "Your IT stocks" and a rising green figure. Final +15.8% by 1.5 s.
- **Re-hook at 4.46:** a whip into the seismograph, then a tremor on "ran".
- **Payoff:** "The bond market has picked a side. Your IT stocks haven't. Have you?" closes the opening stake over the duel.
- **SEBI:** no buy or sell call, on screen or in the voice.

## Visuals talk (T8) ✓
The labels are plain facts. Nothing decodes the seismograph. The B-roll is literal.

## Stagnation and novelty ✓
- 77% of the runtime is in this reel's own shots, with no stale cards. The closest freshness score is 0.33 (vodafone-idea-q2).
- seismograph-drum, caption-seismo, rally-tape and players-board all read as new. guilloche-certificate is faint but present.
- Nothing is carried over from crude-oil-sensex-nifty.

## As a viewer
I'd stay past 3 s: the stake is up at once. I'd stay past 10 s: the whip and quake, then the Bloomberg proof. I'd stay past 20 s: the players count on their names. The duel at 26–32 is the best frame. The only soft stretch is 13.3–15.8 (note 1), and the B-roll exit just before it covers it. There is a pattern break every 3–5 s.

## Fixes
None.

## Minor notes (not blocking)
1. PlayersBoard 13.31–15.83: the compact card shows only "NASDAQ · THU 22 OCT" and a flat red trace for about 2.5 s before the count. On the real voice, if this stretch is longer than 2 s, set `shot 3 (PlayersBoard) · anchors.shock → "word:Nasdaq"`.
2. Cue 8 ("Ken Griffin warns of a bubble") uses the house `wipe`: a dark band with a white slash. It is the reel's only plated caption, it doesn't match Gray's plain cue in the same cutaway, and it repeats the "Ken Griffin" name tag. Optional, for the director: drop the cue-8 override so it rides seismo.
