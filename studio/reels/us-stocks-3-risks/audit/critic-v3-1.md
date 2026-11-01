# critic v3 · loop 1/2 · us-stocks-3-risks (A-roll rebuild) · FIX · 2 blockers · 4 fixes

Read: audit/style.txt (PASS, A-roll spine 95 %, through-line 88 %, peak 19, 6 chips), the render scrubbed at 1.6 s and at full-res stills (4.0, 4.2, 5.4, 12, 26.5, 33.5, 36.4, 37.5, 38.6, 41 s), references/cards/ig-DfKFK7RJdjl/sheet.jpg, contrast-v1-vs-v3.jpg. Note: audit/style-sheet.jpg has no golden frames on the left (blank) and shows only 6 shots, so the render itself was the evidence.

## Step 18 (A-roll, T37-T39): does it now feel like ONE film?
Yes, mostly. This is the first version that reads as a continuous world instead of a chain of scenes.
- One stage (graphite grid, warm key light, gold spine rail) runs from 0 s to 48 s. The headline caption is fixed at the top with boxed key words and the chapter chip sits under it. The coin travels 01 → 05 → Back home. It changes state (₹ → $ → ₹ → hop onto SELL → rides the recap) and returns to station 01 on the same red Nifty line as frame 0, so the loop closes (V11).
- Structure matches the reference: pinned headline slot, chip beside the host, builds triggered by spoken words, and a closing list that folds the chapters (the 40.8 s recap with ticks and icons is the best frame in the reel). The inserts (US montage, NYSE, ₹ coin photo) return through the coin or the spine, not as separate scenes.
- Where it still differs from the reference: the reference clears the stage between chapters (the empty read) and keeps each object large and centred. Ours accumulates one diagram and shrinks it into the upper-left third of the frame, and it dims the earlier parts. By chapters 04–05 the frame has a small cluster and an empty bottom 45 %. That is the "legible muted" problem below.

## Step 13–17 quick pass
- Text budget (T23): max 5 words, pass. Frame 0 as a thumbnail is a red Nifty line with the coin and −11.8 %: arresting, not a labelled diagram. No scale/method notes. No on-screen glosses.
- Source never shown (T36): clean on screen; Mint is only in script.md metadata.
- Kinetic (T27–T29, T34): word-triggered builds all the way (tiles, scale swing, pouring coins, SELL, clock sweep). The type ladder is consistent (caption serif-italic for concept words and Inter for numbers).
- Netflix vs Discovery rows: ground noir ✓, light (one warm key) ✓, colour (gold / red / green only) ✓, subtitle as title design ✓, story ✓, people (none) ✓. The one white-ground shot is the US montage (see fix 4).
- Script: unchanged narration, read aloud: plain, one CTA. ✓ (no script blocker).
- Craft floor: entrances/exits ease; the only hard flip is the montage in at 1.7 s.

## Per-shot table (material / calm / subject)
| shot | span | material | calm | subject | note |
|---|---|---|---|---|---|
| RupeeSpine A | 0–1.7 | ✓ | ✓ | ✓ | frame 0 moving, stake readable muted |
| UsMontage | 1.7–4.2 | ~ | ✓ | ✓ | the only white-ground moment inside a noir film; the spine is a ghost on it; headline "But your" already shows at 4.0 s while the Nasdaq card is still up (caption leads the picture by ~0.3 s, minor) |
| RupeeSpine B 02 | 4.4–6.4 | ✓ | ✓ | ✗ | frame is empty (chip + coin + headline only) for ~2 s while the voice says "your gain is in dollars": nothing to look at muted |
| RupeeSpine B 02–03 | 6.4–28.9 | ✓ | ✓ | ✓ | tiles, ₹ stack, +16.7 %, balance, 90:95 stacks read well muted. Best section |
| NYSE insert | 28.9–30.4 | ✓ | ✓ | ✓ | short, hands back through the coin |
| RupeeSpine C 04–05 | 30.4–39.6 | ✗ | ✓ | ✗ | diagram occupies about x 70–440 of 540, y 390–740 of 960; bottom 45 % empty; labels (₹2,28,000, $ +16.7 %) go to tiny ghosts; the clock ring covers the ₹2,28,000 label; slab ladder is nameless grey bars |
| recap / ₹ photo / loop | 39.6–49 | ✓ | ✓ | ✓ | folds into the spine, lands on the Nifty line, share arrow |

## Blockers
1. Diagram legibility and scale in chapters 04–05 (T31 craft floor, "legible muted"): the diagram shrinks to about a third of the canvas and its earlier parts drop to illegible ghosts, so a muted viewer sees a grey cluster. SELL + empty buyer slots read; the tax step (clock + grey slab ladder) does not read as "taxed like salary".
2. Chapter 02 opening (4.4–6.4 s) is an empty stage: the muted viewer gets no object for "your gain is in dollars", and the spoken-word build is a coin alone. It is a ~2 s dead read right after the pattern interrupt.

## Fixes
- SHOT: RupeeSpine (seg C and the 04 hand-off in seg B) · at the 04 hand-off (anchors.h4) do an eased stepped zoom/re-centre of the diagram group to scale ≈ 1.35 so it fills y ≈ 520–1450 (centre-left, inside the safe zone, clear of the top headline); keep the ghost labels and ladder at alpha ≥ 0.6 (not 0.3–0.4) and lift label text to ≥ 24 px; no new text · because T31 / muted legibility, the reference keeps its objects large.
- SHOT: RupeeSpine seg C (chapter 05) · draw the clock rim around the gain stack offset to the right so it does not cover the ₹2,28,000 label; let the slab ladder rungs run at alpha ≥ 0.75 and make the salary slip land on one rung with a drawn drop shadow; finish the "24 MONTHS" count-up by word:two+0.5 s (at 36.4 s it reads "23") · because T31 / V10 (one hero readable).
- SHOT: RupeeSpine seg B (4.4–6.4 s, anchors.in … anchors.h2) · give the 'dollars' beat an object: at anchors.flip the coin flips ₹ → $ and grows to ≈ 220 px at canvas centre (ring pulse, eased), then travels to the diagram origin as the tiles slide in; start the Google tag at word:say rather than word:google so the canvas has content through the whole line · because T27 (a new asset at least every 5 s) / muted legibility. Nothing is added as text.
- SHOT: UsMontage · keep the gold spine hairline and the coin chip visible at alpha ≥ 0.8 for the whole 1.7–4.2 s over the white ground, and make the exit a coin drop (the Nasdaq mark shrinks into the coin) instead of the plain dissolve; also let the headline "But your" enter ≥ 0.3 s after the montage is gone · because T37 (one world, inserts hand back through the host).

## Minor (not blockers)
- Subtitle headline leads the montage exit by ~0.3 s (folded into fix 4).
- audit/style-sheet.jpg shows blank golden frames for RupeeSpine, so the sheet compares nothing; ENGINE request for the audit author: when a shot type has no golden counterpart, show the nearest reference card frame instead.

Verdict: FIX. After these four fixes the reel should PASS on the A-roll question; nothing here needs a script or idea change.
