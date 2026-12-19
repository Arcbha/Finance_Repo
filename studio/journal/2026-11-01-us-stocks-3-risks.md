# us-stocks-3-risks · 2026-11-01 · published: no · rating: "Yes it's better, incorporate these rules so that mistake doesn't happen again."

v2 cut (visual preview, estimated timing) after the 2026-10-31 rejection. v1 is in `2026-10-31-us-stocks-3-risks.md`.

## Techniques chosen (and why)
- Lens: a listicle of 3 risks became one rupee round trip told step by step (T20); last line written first, loops to frame 0 (V11).
- Plain rewritten script (T31): slop lines cut ("a few taps away", "can eat your gain", "that's just the first"); jargon glossed ("slab rate" became "taxed like your salary"); CTA grown from the last line.
- Explain first (T35): `ExplainBuy` 6.5-18.8 s (white) + `ExplainFx` 18.8-30.0 s (black), `props.explain`, one visual change per spoken step (headline, Google, 10 tiles, price floor, rupee notes, YOU PAY, two zoom pushes, balance swing, 90:95 disc stack, shrinking gain bar). No B-roll before 30.0 s.
- Eased motion (T32): 6-frame montage shutters on `E.bez(.2,0,0,1)`, `K.snapIn` entrances (slide + scale + blur), exits ease-in-out, one deliberate single-frame hand-off cut at 4.0 s.
- Kinetic end-to-end (T34): every shot before `EndBrand` is `props.kinetic` (8 beats): pinned "US" over snapping marks, 10-tile stagger, repeatable `rupee-coin` returning in new states x6 (T28).
- Subtitle rhythm (T33): `captions.rhythm: "even"`; `slot` caption style restyled, 2-3 word groups dispensing on the settle curve.
- Reference motion (T30): `motionRef` montage (spec a), stepped zoom + still read (spec c), statement to subtitle hand-off (spec b).
- Assets (T27) and type ladder (T29): 40 distinct assets, four type sizes, headings hand off to the subtitle.
- B-roll only after the explainer (T35): NYSE 30.0-32.75 s and a currency-exchange counter 40.0-42.8 s; share 10 %, 2 photos. The critic removed the phone and coin-on-notes photos that covered the tax clock and the payoff.

## Audit
pan 3.0 % · reversals 0.44/s · mean motion 2.39 · longest gap 1.43 s · hard cuts 0 outside kinetic beats (1 inside, at 4.0 s) · figures ✓ (0 figures) · PASS
Also: length 50.49 s (voice end + 1.7 s) · B-roll 10 % (5.0 s, 2 photos) · assets 40 distinct, longest wait 4.4 s · kinetic coverage 100 % (45 snaps) · on-screen words max 5 · type ladder 4 steps [27, 44, 80, 168] px · subtitle rhythm lines 2-5 words, groups 2-3, 0 single-word reveals (0.88 reveals/s) · eased motion 1 pop, 0 linear lerps · motion vs reference ✓ (cadence 0.467 s vs 0.533 s) · cinema 2.50, signature 2.77 · render 328.7 s.

## Critic loops
n = 2.
- Loop 1 (FIX, 5 blockers): (1) B-roll covered TaxClock and the payoff line; (2) subtitle breaks ended on function words; (3) 3.8-4.1 s hand-off read as a dissolve; (4) ExplainBuy did not picture $ x 95 = ₹2,28,000; (5) ExplainFx "fewer rupees" disc gap not visible. Fixes applied (confirmed on frames in loop 2): phone and coin-on-notes photos removed; line splitter moved to sense groups; hand-off became a true one-frame cut; $ coin slides onto a ₹ note stack and flips; red dotted 19th disc added. The critic also lists "Sell within two years" in the voiced line, which `notes.md` does not record.
- Loop 2 (ESCALATE, 2 blockers + minors): (1) exchange-booth photo's big "BETTER RATE" / "EXCHA" lettering fights the subtitle and contradicts the line (fix: swap for a counter photo without legible lettering, mono, same timing); (2) ExplainBuy tiles touch the Google mark's "g" during the $ +16.7 % step-up (fix: lift tiles or move the mark up so a 24 px gap holds). Minor: -11.8 % baseline on the subtitle slab edge; transient reveal groups hanging ~0.4 s on "Send this to / can have / brings / comes". The files do not record whether the two loop-2 blockers were fixed before the editor saw the cut; the final audit passes and the critic called both small and mechanical.

## Editor's notes
Yes it's better, incorporate these rules so that mistake doesn't happen again.

## What made v2 work
- Rewritten plain script: short concrete sentences, one number per step, no listicle frames.
- Step-by-step explainer graphics (6.5-30.0 s) uncovered by B-roll; a muted viewer gets dollar gain 16.7 % to rupee gain 10.5 % because the rupee got stronger.
- Eased 6-frame card wipes instead of display swaps; only 1 pop reel-wide.
- 100 % kinetic coverage, the same coin changing state six times.
- Even 2-5 word subtitle lines revealed 2-3 words at a time, 0 single-word reveals.
- B-roll held to 10 %, placed after the explanation landed.

## Residual issues
- A subtitle line still splits on a verb / function word (critic: reveal groups hanging on "to / can have / brings / comes"; the editor-facing cause is the line splitter, an ENGINE request).
- Length 50 s, inside F26's 30-60 s but long for the idea.
- Loop-2 craft items (booth-photo lettering, tile/logo collision, -11.8 % baseline) not confirmed closed in the files.

## Evidence
- T31 +1: plain script accepted ("better"); critic loop 2: "plain, no listicle or journalese". Second confirmation, Firm.
- T32 +1: shutters and snaps eased, 1 pop (4.0 s hand-off), 0 linear lerps. Second confirmation, Firm.
- T33 +1: lines 2-5 words, groups 2-3, 0 single-word reveals. Second confirmation, Firm. Residual: reveal groups hanging on function words (clause added to the rule).
- T34 +1: 100 % kinetic coverage (8 beats). Second confirmation, Firm.
- T35 +1: 2 explainer beats uncovered, first B-roll at 30.0 s. Second confirmation, Firm.
- T30 +1: motion vs reference passes on all three motionRef beats (cadence within 0.08 s, still reads kept). Second confirmation, Firm.
- T27 +1: 40 distinct assets, longest wait 4.4 s. Second confirmation, Firm.
- T28 +1: 8 kinetic beats, 45 snaps, `rupee-coin` x6 with eased snaps; the earlier -1 (pop snaps) is resolved by T32. Now +2 -1, stays in the taste list.
- T29 +1: 4 type sizes, no heading/subtitle echo. Second confirmation, Firm.
- F17 +1: no hard cuts outside the deliberate one, edit no longer read as "childish"; the v1 contradiction is answered. Now +4 -1.
- T2 -1: B-roll 10 % (below the 20-28 % band) and the editor said "better"; the audit floor is 8 % when graphics explain (T35). Policy P10 (>= 25 %) is untouched and conflicts; the editor should decide.
