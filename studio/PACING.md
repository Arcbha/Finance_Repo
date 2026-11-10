# PACING — house rules learned from references (updated 2026-11-10, 12 references)

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.
Measured by `engine/pacing_check.py`; gates in `studio/pacing-profile.json`. Evidence ids: E=ig-DfEBI1SFOQS (75 s talking head + black 'HOLY' typographic cut-in), F=ig-DdwCXaQIHNU (15 s kinetic-type titles), G=ig-DZCwPojB6lI (11 s fast type+photo), H=ig-DUkha9OjG4K, I=ig-Dcs-MiOpO2V, J=ig-Cygo_jHLKMa, K=ig-DdEjvN9OvjX (motion pieces 7-13 s; 17.9-25.2 hits/10 s, gap CV 0.35-0.41, still 0-13 %). A=ig-DfSrDF-Riau (9 s), B=ig-DfbUZW6Cw1U (70 s), C=x-sol-launch-1m (104 s), D=ig-DfWHoQrDbSZ slides 03+08 (8 s UI demos, creator's good version; 13.8 hits/10 s, gap CV 0.73, 25 % still = end hold, contrast 3.9-4.0; their longest gap 1.9 s and still share are NOT adopted into the gates).

## The numbers to sit inside
| | A | B | C | us-stocks-3-risks (first measure) |
|---|---|---|---|---|
| hits / 10 s | 24.8 | 22.6 | 17.5 | — |
| median gap | 0.38 s | 0.40 s | 0.40 s | — |
| gap CV (variation) | 0.39 | 0.37 | 0.78 | — |
| metronome share (runs of equal gaps) | 12 % | 23 % | 18 % | — |
| hook energy vs rest | 2.0x | 0.6x | 4.4x | — |
| energy contrast | 2.1 | 3.1 | 8.8 | 28 |
| still seconds | 0 % | 3 % | 17 % | 32 % |

## Rhythm vocabulary
1. Hits land every 0.3-0.5 s (median 0.4 s); 17-25 hits per 10 s. Under 17 reads slow, over 25 is a pile-up. [A B C]
2. Gaps are never one value. Mix 0.1-0.2 s flicker bursts, 0.4 s snaps and the odd 0.8-1.1 s hold; CV 0.4 minimum, 0.8 in the best-paced reel. Example: 0.3 / 0.3 / 0.5 / 0.2 / 0.9 / 0.4. [A B C D]
3. No run of 3+ equal gaps (within 0.05 s): metronome share <= 26 %. Stagger entries 0.35 / 0.5 / 0.8 s, not 0.5 x3. A LEAD AND ITS REACTIONS: one element leads (the chart bar / the button press); the others react after it at unequal delays, never a fixed 0.08 s stagger. Read off D-03 (+-0.2 s, 5 fps): lead -> first reaction 0.2-0.4 s, then the next reactions 0.2 / 0.4 / 0.8 s after that (spread 0.2-0.8 s, ratio >= 3x); card rows drop in at ~0.6, 1.2, 2.0, 2.4 s while the chart bars settle 0.4-1.2 s. Rule: reaction offsets from the lead must not repeat within 0.05 s. [A B C D]
4. Longest gap between hits: 1.1 s in A and B. C reaches 3.5 s only on its closing end-card hold. House gate stays 1.5 s; an end card may hold up to 2.5 s once, as the final shot only. [A B C]
5. Flicker bursts: C cuts 10-15 frames at 1/15 s (0.27-0.87 s, 11.2-12.5 s, 18.5-19.3 s) as a "word-flash" run, then drops to 0.45 s snaps. One burst per ~10 s is the accent; it is only readable because calm sits either side. [C]

## Energy: contrast, not stop-start
6. Energy contrast (peak window / median window) of 2-3 is the norm for talk-led, always-moving reels; 8-9 is the ceiling in a designed reel with real read-pauses. Anything above ~13 is stop-start bursts. Ours is 28: that is the editor's "robotic". [A B C]
7. Build and release, not on/off: ramp hit density over 3-4 s (0.5 s gaps down to 0.2 s), release with one 0.8-1.1 s gap, never to a frozen frame. D-03/08 do it in a 7-8 s arc: busy build 0-3 s, one result held ~1.8 s (5.0-6.8 s), quick reset 6.8-7.4 s. [A C D]
8. Still seconds <= 17 %, target <= 5 %. A is 0 %, B 3 %. C's 17 % is almost all deliberate read holds on a full-screen line or logo while the voice continues. [A B C]
9. A read-breather is <= 1.5 s, once per beat at most, and AFTER the biggest number or line, never before it. During it ambient motion (slow push 0.7-0.9 %/s, grain, ticker, drifting plate) keeps going. [B C]
10. What keeps moving under a still read: B keeps a continuous head/hand movement plus a caption pop every ~0.4 s; C keeps a 0.7 %/s push-in and a subtitle that changes word by word. Our still seconds (32 %) are static layouts with nothing underneath: add push, drift or word-by-word caption to every shot. HOLDS STAY ALIVE: in D-03 the final hold on the green 'Rendered' result (~1.8 s) is never a frozen frame: a blue orb drifts/pulses across the top-right the whole time (~0.3-0.5 s per visible step), the cursor stays on screen, and the status chip changes (spinner -> tick). Rule: every hold carries one small live element (spinner, pulse, counting number, cursor, drifting orb) that moves each 0.2-0.5 s. [B C D]

## The hook (first 3 s)
11. Densest stretch of the reel: 2-4x the median energy (A 2.0x, C 4.4x). A opens with 7 cuts in 4 s and a word every 0.4 s ("Wait," / "how are these words..."); C opens with 10 frame-flashes in the first 0.9 s on black. [A C]
12. (contested: B) B's hook is only 0.6x because a person is speaking on camera; a talking head can carry a quiet hook, but a graphic-led reel like ours cannot. Gate floor is 0.51x; aim for >= 2x. [B vs A C]
13. Hook shot length 0.3-0.7 s; no shot over 1.2 s before 3 s. [A C]

## Beat lengths
14. Beats vary. B averages 2.7 s a shot with 25 cuts in 70 s (range 1 s to 9.5 s: a long 9.5 s run at 46-55 s earns it with a changing card stack on top); A 1.16 s; C 0.63 s but with 4-8 s scenes for demos. Never two adjacent beats within 10 % of each other. beat CV >= 0.3. [A B C]
15. One idea per beat; > 5 s with one idea needs a second move (a card swap, a number tick, a caption restyle). [B C]
16. Payoff gets one clean read: C drops to 0.5-1.5 s holds on the product name and logo after its busiest run. [C]

## New things keep arriving
17. A new element enters roughly every 1-1.5 s: B swaps a poster card word by word every 0.26-0.53 s; C introduces a new scene or asset each 2-3 s. This is the "kinetic" feeling: what changes is content, not just position. [B C]
18. Entries land on stressed words: captions in B pop on each spoken word; pop-in at word onset +0 to -0.05 s. Word sync >= 60 % and emphasised words carry a hit >= 60 % (checked after the voice). [B C]

## 2026-11-10 additions (6 new references; hook focus)
19. Hook shape is a SWITCH, not just speed: E opens on a calm voiced face (~1.5 s, a caption change every ~0.5 s), hard-cuts at ~2.4 s to a dark card where one big word builds in 4-5 steps at 0.25 s ("HOLY" -> accent-colour second line) then a glitch-wipe out: hook energy 6.1x. The densest stretch is the build-then-wipe, not the first frame. [E]
20. Kinetic-type pieces (F G) change the whole frame colour/layout every 0.5-1.0 s (orange / white / lime / pink / cyan) with the word itself sliding, rotating or scaling in 3-4 frames; a 0.8-1.5 s settle after the last word. A palette flip is a hit. Hits 18-26 per 10 s, gap CV ~0.4. [F G]
21. Every one of these runs 0-13 % still seconds; the 13 % (F) is a deliberate 1 s opening dark build with a tiny moving element (ring, bar fill) - still never means frozen. Stop-start target stays <= 5 %, hard gate 30 %. [E F G H I J K]
22. Metronome risk is highest in pure-type pieces (J 28 %, K 39 %): equal 0.36 s word flashes. Break with one 0.15 s flicker pair and one 0.8 s settle per ~4 s. [J K]
23. Hook recipe for us (a start, not a fence): 0-1.2 s one short claim, caption word change every 0.4-0.5 s; ~1.5-2.5 s the number or word builds in 4-5 steps of 0.2-0.3 s; then one wipe/flip as the release into context. Never hold one frame > 1.2 s before 3 s. [E F G A C]

## Checklist for the director/builder (first-pass fixes for the still-stop-start problem)
- Replace each static hold with a push or drift (>= 0.7 %/s); every shot has an ambient layer.
- Give every beat two to four hits, gaps varied per rule 2; the hook gets a 0.3 s snap run.
- Cut at most one breather (<= 1.5 s) per beat, placed after the key number.
- Do not alternate "burst then freeze"; descend density over 3 s instead (rule 7).
