# x-2112030785037594624

Source: https://x.com/Ankush_Visuals/status/2112031272038183277 · note: “Subtitle play: spoken words as creative typography; camera zoom in/out” · tags: Subtitle play 1
8.63s · 1920×1080 (16:9) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 3.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.8% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 3.86 | 2.32 | 2.0–4.0 |
| Still frames | 1.2% | — | low |
| Hard cuts | 8 | 0 | 0 |
| Content events /s | 2.55 | — | ≥ 0.67 |
| Longest gap between events | 1.53s | — | ≤ 1.5s |
| Average shot length | 0.96s | — | — |
| Net push-in (whole video) | -0.15%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 1.43s, 1.5s, 1.6s, 1.67s, 1.73s, 4.47s, 5.63s, 8.47s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Small lead-in, big italic serif word** · 3.0–3.3s "but / follower", 4.2s "to share / information", 6.8s "Before I even / gained" · engine: REQUEST: two-tier caption object (lead words ~24px sans, one emphasised word ~3x in italic serif), each word blur-in ~0.2s on its spoken time, lower-left of the subject · F7 contradicts
- **Ghost word on colour band** · 4.2–5.5s bottom-left quadrant: "followers" huge, translucent, on a burnt-orange band behind the subject, lead-in and next words stacked over it ("to get you / opportunit…") · engine: REQUEST: ghost-word layer (band + oversize translucent word) behind a cutout PhotoHero subject · F3 contradicts
- **Words on chips around framed inset** · 6.75s "Stay true to what your" one chip per word around a framed inset, orange swoosh line threading them; "people to trust" chips on the right quadrant · engine: chip object + PhotoHero inset, one chip per spoken word (~0.15s each), swoosh via LinkLine · F16 supports
- **Counter pill between moving thumbnail rows** · 4.2–5.5s pill "VIEWS 5,674,128+" counting up while thumbnail rows above and below slide in opposite directions · engine: REQUEST: counter pill (NumberStack/StatCard count) between two opposing-direction thumbnail rows (Dock tiles) · F19 new
- **Line chart behind subject** · 3.0s orange line with "745K" end label drawn behind the speaker as "follower" lands · engine: REQUEST: chart drawn behind a cutout PhotoHero (SearchToChart chart card without the card), line draws ~0.8s on the word · V5 new
- **Camera punch-in and pull-out with blur** · hard cuts at 4.47s, 5.63s, 8.47s plus a 5-cut flurry at 1.43–1.73s; sampled frames show subject scale stepping between word groups (3.0s tight, 6.75s wider) · engine: REQUEST: per-shot `zoom` from/to (punch-in and pull-out) with sub-frame blur on the jump; today only push-in (F13) and focus pull exist · F17 contradicts

Fit: hook or two-facts beats where the voice is a person on camera or a quote, and "results"/"proof" beats where one figure counts up; the cream / espresso / burnt-orange palette is the non-blue option for a warm-canvas reel (F4 contradicts).
