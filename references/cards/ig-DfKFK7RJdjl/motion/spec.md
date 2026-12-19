# Motion spec · ig-DfKFK7RJdjl (540×960, 30 fps source, read at 15 fps)

Editor's note: change the visual style; our output is B-roll only, A-roll is missing; kinetic reference x-sol-launch-1m is still not matched; learn the *structuring*.
Motion-faithful, not pixel-faithful. Positions are fractions of frame height H / width W read off the 15 fps filmstrips (sheets/*), ±0.01 H (±1 frame = 0.067 s).
Curves fitted with `easing.ts`; where only 2–3 samples exist the curve is marked *assumed*.

## Structure (whole video, 83.6 s, 0 hard cuts) — the thing to borrow
| Layer | Behaviour |
|---|---|
| Canvas | white + light grid, never changes 0–75 s; 75–83.6 s soft blue gradient (CTA) |
| Spine | vertical rail at x≈0.04 W, grey, full height; blue progress fill above the host bead. Visible 6.5–72.5 s (79 % of runtime) |
| Host bead | illustrated head, ≈0.05 W, sits at y≈0.28 H beside a blue chip "NN Chapter" while a chapter plays |
| Headline caption | one line, centred, fixed y≈0.15 H for all 83.6 s (never moves, even while content scrolls under it), no plate; Inter ≈ 48 px @1080 w |
| Centre slot | y 0.30–0.85 H: ONE diagram per chapter, built up on spoken words, replaced only at a chapter hand-off |
| Chapters | 11 (+ start + "Finished reel" = 13 rows in the recap). Chips land at 6.5 · 11.0 · 18.5 · 24.5 · 37.0 · 40.5 · 47.0 · 51.5 · 54.5 · 60.0 · 64.5 s (gaps 4.5 · 7.5 · 6.0 · 12.5 · 3.5 · 6.5 · 4.5 · 3.0 · 5.5 · 4.5 s, mean 5.7 s, median 4.6 s; last 4.6 s to the recap at 69.1) |
| Shares | hook + checkout 0–6.5 s (7.8 %) · spine world 6.5–72.5 s (66 s, 79.0 %: chapters 62.6 s + recap 3.4 s) · outro 72.5–83.6 s (11.1 s, 13.3 %: tools/taste cards 2.5 s, CTA profile 8.6 s) |
| Inserts (picture B-roll in the centre slot) | checkout 2.4–6.0 · phone line-up 52.0–54.5 · webcam 54.8–57.0 · 3D layer stack 60.5–64.2 · hook phone + voice note 64.5–69.1 = ≈16.7 s ≈ 20 % of runtime; the other ≈ 59 % of the spine world is accumulating diagrams (folder tree, tool graph, checklist, moodboard, prompt file) |

## Beat (a) — avatar travels to the next chapter chip + scroll · 10.93–11.67 s (source 10.4+0.53 … +1.27)
Chapter "Desktop app" → "One folder". Trigger: the last word of the chapter's last clause ("browser.") lands at 10.93; bead leaves 0.07 s later (11.00). Caption stays at y 0.15 H and holds "not in the browser." through the whole move, then "Then," blurs in at 11.47.
| Element · property | Trigger | Start | Dur | From → To | Easing | Stagger / cadence | Still read |
|---|---|---|---|---|---|---|---|
| Bead · y | clause end +0.07 s | 11.00 | 0.27 s | 0.28 H → 0.88 H (drops down the rail, passes behind the content card) | `E.bez(.5,1,.89,1)` (ease-out quad, rmse 0.019) | bead leads everything | holds at 0.88 H until 11.27 |
| Trail · 3 dashed blue ticks above bead | with bead | 11.00 | ≈0.4 s | 0 → 0.07 H long, opacity 1 → 0 | linear fade (assumed) | ticks at 3 x-offsets ±0.01 W | gone by 11.4 |
| Old chapter node ring (blue ring) | bead leaves | 11.07 | ≈0.33 s | y 0.28 H → off top (−0.1 H) | follows old content curve | ring lifts as the content leaves | — |
| Old content (Claude card stack) | bead leaves | 11.07 | 0.33 s | y 0 → −0.9 H (leaves frame), no fade | `E.bez(.32,0,.67,0)` (ease-in cubic) | accelerating exit: −0.01, −0.03, −0.08, −0.15, −0.3 H per frame | frame is empty of old content by 11.40 |
| New node ring + new spine segment | bead arrives low | 11.27 grey ring at 0.99 H (bottom edge); blue 11.33 | 0.40 s | 0.99 H → 0.28 H (−0.70 H) | `E.bez(.25,.1,.25,1)` (CSS "ease", rmse 0.016; runner-up easeOutQuad over 0.40 s) | bead rides the ring up (bead 0.79 H when ring 0.84 H) | settles 11.67; last 0.1 s moves < 0.01 H |
| New chip "02 One folder" | ring turns blue | 11.33 | attached to bead | appears beside bead, no own tween (visible from 11.40) | — | — | — |
| Caption | — | holds 10.93 → 11.47 | — | line "not in the browser." (boxed serif-italic "browser.") then clears, "Then," blurs in | blur-in 0.13 s | — | — |
| Centre slot after hand-off | — | 11.67 → 12.33 | — | **empty grid, 0.66 s**; first object (folder icon) lands on the spoken word "folder" at 12.33 | — | — | breather where the caption carries the beat |
Whole hand-off = 0.67 s (11.00 → 11.67), 0 cuts. Camera-scroll per chapter = −0.70 H on the new node, old content gone by −0.9 H; the two layers use different curves (old exits ease-in, new enters ease-out) and overlap 0.13 s.

## Beat (b) — caption word build with a boxed keyword · 15.2–17.3 s (source 15.2+0 … +2.13)
Line "Inside it, add three subfolders," then clear, then "raw footage,". One word per spoken word.
| Word | Sharp at (s) | Entry | Box | Colour |
|---|---|---|---|---|
| Inside | < 15.2 | blur-in | none | near-black while newest |
| it, | 15.40 | blur 1 frame (0.07 s) → sharp | none | prev word turns grey the frame the next lands (≈ 0.07–0.13 s) |
| add | 15.60 | blur 1 frame | none | near-black → grey |
| three | 15.87 | blur at 15.80 (1 frame), box present from 15.87 | pale-blue fill + 1 px blue hairline + 4 corner handle dots, sans semibold | stays black (keywords never grey) |
| subfolders, | 16.20 | blur at 16.13 (1 frame), sharp 16.20 | none here; serif-italic (Instrument-Serif-like), black | stays black |
| line clear | 16.80 | whole line gone in 1 frame (blank 0.07 s) | — | — |
| raw | 16.87 | blur 1 frame, boxed serif-italic | box + italic together | black |
| footage, | 16.93–17.0 | box widens to include the word (box width grows with the text, no separate tween visible) | — | black |
Per row: trigger = the spoken word onset; word entry = opacity 0→1 + blur ≈ 6 px → 0 in 1–2 frames (0.07–0.13 s), no rise (translateY 0 at 15 fps); inter-word gap 0.20–0.35 s (≈ 3 words/s); line holds 0.6–0.9 s after its last word, then blanks for ≥ 0.07 s before the next line starts. Line length 1–5 words. Box = style only for emphasis words (≈ 55–60 per 84 s ≈ 1 per 1.4 s; a line carries 1–2, max 3 e.g. "Remotion and HyperFrames").
Cross-sync: "raw" (box appears 16.87) and the "Raw Footage" subfolder pop in the diagram land on the same frame; the 3-leaf bracket draws 15.2 → 15.4 (before the word "three" is spoken); all three leaves exist before the folders themselves, the folders then drop in on their names at 16.87 / 17.5 / 18.4.
Easing for the word blur is not resolvable at 15 fps: build it as `E.bez(.2,.8,.2,1)` 0.12 s (assumed). Still read: line holds 0.6–0.9 s; the rest of the frame is static except the diagram step.

## Beat (c) — one node added to the growing graph · 31.13–32.13 s (source 30.4+0.73 … +1.73)
Graph = hub (Claude asterisk, counter chip "n/5 tools") + dotted orbit ring r≈0.31 W; nodes at a pentagon, clockwise from 12 o'clock at 72° steps: Remotion 28.0 · HyperFrames 28.5 · FFmpeg 31.27 · Whisper ≈33.4 · yt-dlp ≈34.8 (gaps from hub appearance 25.0: 3.0 · 0.5 · 2.8 · 2.1 · 1.4 s). Each node arrives on the spoken tool name; nothing else in the graph moves.
| Element · property | Trigger | Start | Dur | From → To | Easing | Stagger / cadence | Still read |
|---|---|---|---|---|---|---|---|
| Edge hub → node | 0.14 s *before* the spoken name | 31.13 | 0.13 s (2 frames) | length 0 → 0.17 H (≈ 0.31 W diagonal), draws from the hub outwards | ease-out *assumed* (`E.bez(.5,1,.89,1)`) | edge leads the node by 1 frame | edge static 31.27 |
| Node tile (icon in white card + label) | spoken name | 31.27 | 0.07–0.13 s | scale 0.6 → 1.0, opacity/blur 0→1 (6→0 px); no overshoot ≥ 1.05 visible at 15 fps | ease-out *assumed* (`E.bez(.2,.8,.2,1)`) | — | frozen from 31.40 to the next node (≥ 0.8 s of pure caption change) |
| Hub counter "2/5 tools" → "3/5 tools" | same frame as node | 31.27 | hard swap (1 frame) | digit change, no scale | step | — | — |
| Caption word "FFmpeg" | spoken name | blur 31.27, sharp 31.33 | 0.07 s | boxed sans keyword (box fills in same frame) | blur-in | on the same frame as node | — |
| Node sub-label ("Cuts + exports") | the verb word "cutting" | 32.13 | 0.07 s | opacity 0→1, pale-blue chip under the name | blur-in | lands 0.80 s after the node, on its job-word | — |
| Orbit ring, other nodes, spine, bead | — | — | — | static (ambient only: grid; bead holds) | — | — | per-frame motion in this window comes only from the caption |
Cadence of node adds (whole beat family): 5 nodes in 6.8 s after the hub, mean spacing 1.7 s, min 0.5 s (two names back to back), max 2.8 s. Counter reaches "5/5 tools" at ≈36.9 s, turns green, then the whole graph exits via the chapter hand-off at 37.0.

## Beat (d) — end recap checklist · 69.13–72.50 s (source 68.2+0.93 … +4.33)
Trigger: the chapter "Feedback" ends on the word "fixes… it." (≈69.1); caption "That is the full workflow from an empty folder to a finished reel." sits above the list; the line is the answer to the promise title at 5.9–6.5 s ("Empty folder → finished reel") = loop closure.
| Element · property | Trigger | Start | Dur | From → To | Easing | Stagger / cadence | Still read |
|---|---|---|---|---|---|---|---|
| Insert (phone+voice note) + spine | chapter end | 69.13 | 0.27 s | opacity 1 → 0.3 → 0 with blur 0 → 8 px (cross-dissolve, no scale) | ease-in-out *assumed* | spine rail itself stays; node rings re-appear on the list | list readable (grey) by 69.40 |
| 13-row list (rows "Start · empty folder" … "Finished reel") | dissolve | 69.27 | all rows at once (not staggered) | opacity 0 → 1 with 8 px blur → 0 | cross-dissolve | rows at y = 0.262 H + 0.047 H × i (i = 0…12), pitch 0.047 H, rail at x 0.19 W, labels at x 0.24 W, Inter 9 px grey; reached rows bold black | stable layout; no zoom |
| Bead | list in place | 69.40 | holds on row 1 ≈ 0.5 s, reaches row 3 at 70.27, then runs | y row 1 (0.262 H) → row 13 (0.826 H) | rows 3→10 in 0.6 s ≈ 12 rows/s linear (70.27–70.87), then decelerates: rows 10→12 in 0.4 s, 12→13 in 0.7 s (lands 71.93); overall fits `E.bez(.25,1,.5,1)` over ≈ 2.1 s (ease-out quart, good fit) | bead leads the ticks by ≈ 3 rows ≈ 0.4 s | holds on "Finished reel" 71.93 → 72.5 |
| Tick (ring fills blue + white check + rail segment fills blue) | bead passes | Start 69.87 · Desktop 69.93 · One folder 70.13 · Local chat 70.30 · Five tools 70.53 · One prompt 70.70 · Your taste 70.93 · The key line 71.13 · Stand out 71.33 · Film & drop 71.53 · Claude edits 71.80 · Feedback 72.00 · Finished reel 72.07 | 0.07 s per tick (1–2 frames, no pop) | grey ring → blue disc | step with 1-frame fill | 12 ticks in 2.2 s: 0.12 s/row early, 0.2–0.27 s/row late (decelerating) | — |
| Row label | bead arrives | with tick | hard swap (1 frame) | grey regular → black semibold | step | — | — |
| Caption | spoken | "That" 69.2 · "is" 69.33 · "the" 69.53 · "full" 69.73 · "workflow" 70.0 (serif-italic boxed) · "from" 70.5 · "an" 70.8 · "empty" 70.8–70.9 (boxed) · "folder" 71.2 · "to" 71.6 · "a" 71.7 · "finished" 71.8 (boxed) · "reel." 72.1 | blur-in 0.07–0.13 s each | as beat (b); line is *not* cleared (one 13-word line, ≈ 3 s) | — | gaps 0.13–0.4 s | — |
| Phone mock (avatar card) | the word "reel." | 72.13 | pop ≈ 0.13 s + 0.4 s wobble | scale 0.55 → 1.0 from the right of the list bottom (x 0.8 W, y 0.64 H) with ±4° tilt, sparkle burst on top edge | ease-out *assumed* | — | holds to 72.5, then the whole frame cross-dissolves to the "tools do the cutting / taste does the rest" two-card at 72.5 |
Total recap ≈ 3.4 s (4.1 % of runtime), all of it in motion (bead, ticks, caption words) — no still > 0.27 s.

## What to carry into our reels (motion numbers to hold)
- Hand-off ≤ 0.67 s: bead drop `E.bez(.5,1,.89,1)` 0.27 s → scroll `E.bez(.25,.1,.25,1)` 0.40 s, old content exit `E.bez(.32,0,.67,0)` 0.33 s overlapped 0.13 s.
- Chapter length 3–7.5 s (one 12.5 s chapter only because it builds five nodes); node cadence ≤ 2.8 s, 0.5 s minimum.
- Caption: fixed y, one word per spoken word, 0.07–0.13 s blur-in, boxed keyword on the word's frame; diagram objects land on the same frame as their word's box.
- After each hand-off a ≈ 0.7 s empty-grid read before the first object (the caption carries it).
- Per-frame motion is low (mean 1.66, 38.5 % still frames) because the camera barely moves; the energy comes from 2.9 content events/s (word builds, node pops, ticks), never from pans — compare with F15's 2.0 floor.
