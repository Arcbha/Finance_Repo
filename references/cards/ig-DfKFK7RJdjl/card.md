# ig-DfKFK7RJdjl

Source: https://www.instagram.com/reel/DfKFK7RJdjl/?exln=N205NGFvenU0dXQz
83.6s · 540×960 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 64.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 5.5% | 11% | ≤ 25% |
| Direction reversals /s | 0.6 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 1.66 | 2.32 | 2.0–4.0 |
| Still frames | 38.5% | — | low |
| Hard cuts | 0 | 0 | 0 |
| Content events /s | 2.88 | — | ≥ 0.67 |
| Longest gap between events | 0.9s | — | ≤ 1.5s |
| Average shot length | 83.6s | — | — |
| Net push-in (whole video) | -0.37%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: none

## Techniques
- **Host bead rides chapter spine** · 11 chapters, chips at 6.5/11/18.5/24.5/37/40.5/47/51.5/54.5/60/64.5 s (gaps 3–12.5 s, mean 5.7 s, median 4.6 s); each hand-off 0.67 s: bead drops 0.27 s `E.bez(.5,1,.89,1)`, new node scrolls up −0.70 H in 0.40 s `E.bez(.25,.1,.25,1)`, old content leaves ease-in 0.33 s; 0 cuts · engine: REQUEST: RollWorld (persistent spine + bead + chip layer; existing shots render into its centre slot) · T34 supports
- **Fixed headline builds word by word** · 0–83.6 s at y≈0.15 H, ≈3 words/s (0.2–0.35 s per word), lines 1–5 words, each word blur-in 0.07–0.13 s, old plain word greys when the next lands, line blanks 0.07 s at clause end · engine: REQUEST: PhraseBuild variant = fixed top headline, one word per spoken word · T33 contradicts
- **Boxed sans or serif-italic keyword** · ≈55–60 emphases in 84 s (≈1 per 1.4 s, 1–2 per line); pale-blue fill + 1 px blue hairline + 4 corner handles, lands on its word's frame; sans for tool/number/brand words (three, FFmpeg), serif-italic for concept words (folder, taste, empty) · engine: REQUEST: KeywordBox caption style (`*w*` sans box, `*~w*` serif-italic box) · V9 supports
- **One diagram accumulates per chapter** · folder tree 12.5–18.5 s (3 subfolders on their names 16.9/17.5/18.4); tool graph 25.0–37.0 s: hub then nodes at 28.0/28.5/31.3/33.4/34.8 (mean 1.7 s, min 0.5, max 2.8); edge draws 0.13 s, node pops 0.6→1.0 in ≤0.13 s on the spoken name, counter 2/5→3/5 same frame, sub-label on its verb 0.8 s later · engine: REQUEST: GrowGraph (hub + N nodes on word times; Dock tiles as stand-in) · T35 supports
- **Inserts ride the spine, no takeover** · A-roll world (spine + bead + caption) 6.5–72.5 s = 66 s = 79 % of runtime; picture inserts (checkout 2.4–6.0, phone line-up 52–54.5, webcam 54.8–57, 3D stack 60.5–64.2, hook phone + voice note 64.5–69.1) ≈16.7 s ≈20 %; hook 7.8 %, outro 13.3 %; inserts blur-in in the centre slot (≈0.2 s) and leave on the chapter scroll or a 0.27 s blur-dissolve; 0 hard cuts · engine: RollWorld centre slot hosting EntityCard/HeroObject/InsideObject · T35 supports
- **Spine collapses to recap checklist** · 69.1–72.5 s (4 % of runtime): 0.27 s blur-dissolve to a 13-row list, bead runs rows 3→10 in 0.6 s (≈12 rows/s) and parks at "Finished reel" 71.9 s, ticks follow 0.12–0.27 s/row (12 ticks in 2.2 s), "reel." word triggers a phone-mock pop at 72.1 s; caption answers the 5.9 s promise "Empty folder → finished reel" · engine: REQUEST: RecapChecklist (spine → checklist, bead run, ticks) → EndBrand · V11 supports

Fit: restructure our reel as one A-roll world, a host bead on a chapter spine (one chapter per story beat: hook, two facts, product, proof, price, policy, end; 4.5–6 s each, ≈6–8 chapters in 40 s) under a fixed word-built headline, with our current B-roll shots demoted to the centre slot (≈20 % of runtime) and a recap checklist closing the loop on the hook.
Motion spec: `motion/spec.md` (beats: chapter hand-off 11.0–11.67 s, caption build 15.2–17.3 s, node add 31.1–32.1 s, recap 69.1–72.5 s).
