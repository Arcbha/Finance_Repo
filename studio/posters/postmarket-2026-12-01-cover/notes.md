# postmarket-2026-12-01-cover — notes

Brief: slide 1 of postmarket-2026-12-01. Nifty −0.98% to 25,893 after November's best month since 2020; RBI on 4 Dec. Unattended run.

## Facts (two sources; closes for 1 Dec are Yahoo-only under the editor's override in the carousel notes)
| figure | source 1 | source 2 |
|---|---|---|
| 26,150 (30 Nov close 26,150.55) | Yahoo ^NSEI | Mint previous close |
| 25,893 / −0.98% (1 Dec) | Yahoo ^NSEI | editor override |
| best month since 2020 (Nov +13.43%) | Mint | Yahoo closes (23,053.10 → 26,150.55) |
| bar heights 30 Oct 23,053.10 · 6 Nov 25,030.35 · 13 Nov 25,144.30 · 20 Nov 25,800.60 · 27 Nov 25,607.20 (unlabelled) | Yahoo ^NSEI daily | Mint's +3,097.45 pts month agrees |

## Artwork
Offered 88 bookmark pictures; chose `20261130-173110-shots-23` (falling hatched bar chart with motocross riders; no note). Mode reimagine,
illustration redrawn in code (source is 246 px). Lineage: `lineage.jpg`. No photos used.

## Concepts
a faithful (riders down falling steps) · **b push, chosen** (real weekly closes as the terrain, one rider in a stoppie at the peak) ·
c wild (a booked ledger page). Why b: same hatched-infographic language, beats the art by making the bars real data and the single
rider act the claim.

## Loops
1. Claim crashed into the date label (capTop with line-height .93), rider read as disjoint shards on the dark ground: ink outlines invisible → lilac outlines, torso polygon, lilac pants, grey tyres.
2. Claim to 160 px at cap 188, tail moved up; front tyre lowered onto the lip; plate number rotation.

New move: `stoppie-at-the-peak-bar`.

## Open doubts
- The dust is round puffs; the reference's long smoke plume would read more like motion (canvas, so not counted as round shapes).
- The plate "50" on the bike is partly clipped by the plate edge; the back number on the jersey carries it.
- Slide 3 echo: coverTest.character.for_s3 (rider stopped, boot down, reading the dashed RBI bar).

## Lessons
- On a dark ground, outlined line-art characters need light outlines (the reference's black outlines vanish on indigo).
- capTop assumes line-height 1; for a multi-line claim with tight leading, offset by ~0.37 × font size or split the lines.

## Redo 2026-12-01 (editor rated v1 "wrong": the same 2D flat art) — keep mode, E-086
- Base: bookmark 20261130-173110-shots-23 (246×199, no high-res original found on the web) → Real-ESRGAN ×4 → old % and quarter labels removed (patched from the neighbouring stripe texture; quarter labels and the black "3.8%" on white filled with the paper's own #FFFFFF; the cut-off dust band at the top feathered into the paper) → ×2 more → assets/art-x8-clean.png (1968×1592). Original kept as assets/art-original.jpg.
- No drawing code: 0 SVG shapes, 0 canvas calls. Loop = the camera leans into the crash (scale 1 → 1.085 and back) on the picture's own pixels.
- Taste calls: "Cover budget" 14 words — the figure −0.98% stays in the tail so the cover states the size of the fall in words rather than on the bars (the print's bars are not to our scale). "Data becomes a world" — keep mode: the editor's picture is the world; no number is drawn onto its bars because its shape is not the Nifty's.
- Colours: the colorist measured them from the art (seeds.from editor-art): red #D4121D, cobalt #0A4A8C on the paper white.
