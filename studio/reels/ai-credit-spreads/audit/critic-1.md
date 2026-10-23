# critic 1/2 · ai-credit-spreads · FIX

This is a preview on estimated timing. I ignored the stamp and judged timing only roughly. I checked style.txt, the style sheet, golden v3, the v1 contrast sheet, the last three reels' sheets (varmora-granito-q2, crude-oil-sensex-nifty, vodafone-idea-q2) and the rendered frames (build/frames) at 0–2.4, 3.6–6.5, 7.4–14.1, 15–22.5 and 24.4–33.6 s.

## Verdict: FIX · 2 blockers · 4 fixes

**Blockers**
1. **Gap 1.94 s from 27.16 s (machine ✗).** The duel opens at 26.30 and is already shaking. Then nothing new happens until the marigold rule drops on "side" (29.10). The caption cue "The bond market has picked a side." comes in at 27.16, so for 1.9 s the only change is the pen scribbling. The cause is that `side` sits on the last word of the clause. Anchoring it on "picked" (est. 28.46) splits the stretch into 27.16 → 28.46 (1.30 s) and 28.46 → 29.73 (1.27 s). The rule takes 0.45 s to drop, so it lands as the voice says "picked a side". You lose nothing in meaning.
2. **The stake isn't readable muted in the first 2 s (T15/T16).** From frame 0.25 s the screen says "Your IT stocks" with a green count, but the count crawls: +0.1% at 0.5 s, +1.3% at 1.0 s, +7.2% at 1.7 s, +14.0% at 2.4 s. It doesn't reach +15.8% until about 3.4 s (`valueEnd` = end of "percent"). A muted viewer at 0.5–2 s reads the wrong number, so the stake (how much your IT stocks are up) arrives after the 2 s window. The figure should finish counting by the time the voice starts saying it.

## Per shot

| # | Shot | t (est.) | Same material? | Same calm? | One subject? |
|---|---|---|---|---|---|
| 0 | RallyTape | 0–4.46 | ✓ paper card, Inter, gain tier, a quiet dashed Nifty 50 bench | ✓ one creep-in, the pen draws once | ✓ the % is the hero. ✗ (blocker 2) it is the wrong number until 3.4 s |
| 1 | Seismograph (quake) | 4.46–7.20 | ✓ chart paper, brass roller, ink stylus. Plain label "Global credit spreads" | ✓ whip in, one tremor on "ran" | ✓ the trace |
| 2 | HeadlineProof | 7.20–11.34 | ✓ dark crop is cleanly highlighted on "risk-off" and the tags sit inside the frame. Minor: "Bloomberg" shows 3× (tag, byline in the crop, source line) | ✓ focusPull, then the highlight | ✓ |
| b | B-roll Fairwater | 11.34–13.71 | ✓ colour photo, upright, clean name tag | ✓ | ✓ literal (AI spending), not a metaphor image |
| 3 | PlayersBoard | 13.71–21.86 | ✓ station-log card, loss/gain tiers. ✗ minor: the TCS bar runs into "+22.3%" | ~ the card stands as a tall empty white body under "−0.0%" for about 3.8 s (13.7–17.5) before the rows arrive | ✓ −2.6% leads, then the three players. Nifty 50 +0.3% is faint, as it should be |
| b | B-roll Griffin → Gray | 21.86–26.30 | ✓ colour, upright, per-image name tags | ✓ | ✓ one face at a time |
| 4 | Seismograph (duel) | 26.30–32.11 | ✓ same instrument, two pens, marigold rule | ✓ pull out once. ✗ (blocker 1) idle 27.16–29.10 | ✓ calm green pen against the shaking credit pen. It reads at a glance |
| 5 | EndBrand | 32.11–33.81 | ✓ golden end card in the reel's marigold | ✓ sweep | ✓ |

## v1 failures (contrast sheet)
- No caption plates, no template labels, no chips. ✓
- Hero figure in the first second: present (+x% at hero size from 0.25 s), but it is a mid-count number (blocker 2).
- Stacked clutter: at 13.8–14.1 s, as the Fairwater cutaway dissolves out, the HeadlineProof dark card is still fading behind the incoming PlayersBoard card, so two cards show at once for about 0.3 s. It's brief and only mid-dissolve, so it's a minor note (engine).

## Signature and mix (T9, T9b, T10)
- **T9 ✓:** Seismograph is the reel's most graphic idea. It returns as the duel (2 appearances, 8.6 s, not adjacent), and the return answers the first one: the bonds still shake while IT stays calm.
- **T9b ✓:** the `seismo` subtitle carries 85% of the cues. It is calm and premium: a hairline trace, a stylus dot, one damped tremor under the accent word. No chips. The serif "parabolic." (cue 9) is one deliberate exception and it works.
- **T10 ✓:** news proof (HeadlineProof), price/graph (RallyTape), comparison (PlayersBoard), signature ×2 and B-roll (3 photos, 20%). It is a mix, not a slideshow.

## Camera, cadence, photos, players (T11–T14)
- **T11 ✓:** one direction per shot. The whip (4.46), punch (21.05) and pull (26.60) are each a single move. Nothing zooms in and back out within a shot.
- **T12 ✓:** 0.87 reveals/s in sense groups, never word by word.
- **T13 ✓:** "Indian IT" gets its players: TCS, Infosys, HCLTech, with Nifty 50 as the bench.
- **T14 ✓:** all three photos are upright.

## Stakes and hook (T15, T16)
- **Frame 0:** blank paper with the guilloche turning. The card ghosts in by 0.1 s and is readable at 0.25 s. Acceptable.
- **Stake at 0.5 s:** "Your IT stocks" is readable, which is good: it is second person and about your money. The number isn't readable yet (blocker 2).
- **Re-hook at 4.46 s:** the whip into a new instrument is a real pattern break. It's soft because it lands on the same cream paper with a card in the same spot, and the needle stays a straight hairline until "ran" (6.16). The tremor then does the work. It passes, but only because of the quake.
- **Payoff:** "The bond market has picked a side. Your IT stocks haven't. Have you?" plays over the duel, with the calm pen marked on "haven't". The opening question is closed visually: the two pens are the answer. ✓
- **SEBI:** no buy or sell call. "Have you?" is rhetorical, with no "sell", "exit" or "book profits" on screen or in the voice. ✓ Keep it that way.

## Visuals talk (T8)
✓ The labels are plain facts: "Global credit spreads", "Nifty IT", "Nasdaq · Thu 22 Oct", "Indian IT · October so far". No line decodes the seismograph ("ran for cover" is the voice's idiom, and the screen never says "quake"). The B-roll is literal (a datacentre, the two people quoted).

## Stagnation and novelty
- Against varmora-granito-q2 (ember, kiln), crude-oil-sensex-nifty (blue, Hormuz) and vodafone-idea-q2 (ember, dial), this isn't the same template with new numbers. 76% of the runtime is in shots written for this reel, there are no stale cards, and the closest freshness score is 0.33.
- New devices: seismograph-drum ✓ (reads as new and is the strongest frame), caption-seismo ✓ (clearly not varmora's dotted underline or crude-oil's chevron), rally-tape ✓, players-board ✓, guilloche-certificate ~ (faint behind the cards, visible mostly on the empty paper at 0 s and 32 s; that's enough).
- Note for the director (not blocking): three of the last four reels sit on a warm cream ground (ember, ember, paper). The next reel should leave cream.

## As a viewer
- **0–3 s:** "Your IT stocks" plus a rising green line holds attention, but the number is still counting. With fix 2 it lands at about 1.6 s.
- **4.5–7 s:** the whip and the tremor on "ran" are the hook that keeps you watching.
- **7–14 s:** the headline, then the datacentre cutaway, keep the rhythm.
- **14–17.5 s:** the softest stretch: a big empty card with one red number. This is where I'd be tempted to swipe.
- **17.5–21 s:** the players counting on their names pick it back up.
- **22–26 s:** the two faces.
- **26–32 s:** the duel is the payoff, and the reel's best frame. With fix 1 it stops idling at 27–29 s.
- There is a pattern break every 3–5 s apart from 14–17.5. It's a fresh idea, not a re-skin.

## Fixes
- shot 4 (Seismograph, duel) · anchors.side → "word:picked" · because gap 1.94 s from 27.16 s (target ≤ 1.5 s); this gives 27.16 → 28.46 → 29.73, both under 1.3 s
- shot 0 (RallyTape) · anchors.value → "t:0" and anchors.valueEnd → "word:fifteen" · because T15/T16: the stake must read muted in the first 2 s; the count currently ends at 3.4 s (verify: still at 1.7 s reads +15.8%)
- SHOT: PlayersBoard · (a) reserve a fixed value column so the longest bar ends ≥ 16 px before its % (TCS bar currently touches "+22.3%"); (b) don't show the full-height empty card before the rows: size the card to the shock reading on entry and grow it as rows land, or set the −2.6% reading larger and centred until "T C S" · because same material (collision) / same calm (3.8 s of empty white card, 13.7–17.5 s)
- ENGINE: when a full-frame B-roll exits, the outgoing shot underneath (here HeadlineProof's dark card) must already be gone; at 13.8–14.1 s it fades behind the incoming PlayersBoard card · because v1 stacked clutter (minor, 0.3 s)

## Minor notes (not blocking)
- HeadlineProof: "Bloomberg" appears three times (tag, byline in the crop, source line) while the voice says it too. Changing the tag to "Bond markets" would add information. Optional.
- On the real voice, re-check the stretch from the PlayersBoard entry (13.71) to the shock count ("two"). It passes the audit today, but on estimated times it rests on the caption cue at 14.08.
