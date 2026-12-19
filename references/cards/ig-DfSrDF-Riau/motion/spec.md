# ig-DfSrDF-Riau motion spec (right panel, ≈266×440 px of the 720×1280 frame; W = panel width)
Frames read at 15 fps (67 ms per frame); sheets in `sheets/` (sheet-01..03 full filmstrip, flash-zoom, ribbon-zoom; label "25 fps" on the sheet is wrong, t = frame/15).

## Beat A · Matte flash cut (1.53–1.73s, repeats 2.93s and 3.67s)
Window 1.53–1.73s. Subject mask = alpha silhouette of the person, filled flat.
| element | trigger | start | dur | from → to | easing | stagger | cadence | still read |
|---|---|---|---|---|---|---|---|---|
| orbit scene (colour, words) | none | 0 | holds to 1.53s | live | – | – | words every ~0.10s | – |
| silhouette flash | hard cut at 1.60s | 1.60s | 1 frame (67 ms) | colour frame → white silhouette (#fff) on black (#000) | step (no ease) | – | 1 cut | – |
| ground swap | hard cut | 1.67s | 1 frame | white-on-black → black silhouette (#000) on cream (#f3f1ed) | step | – | 1 cut | none, "behind" word starts to blur-in at once |
| opening variant (0.07–0.20s) | video start | 0.07s | 0.13s | silhouette white over scene, luminance 250 → 178 → 51 (100% → 65% → 10%) | ≈ linear-then-fast `E.bez(.4,0,.2,1)` over 3 frames | – | decay | – |
| later flashes (2.93s, 3.67s) | beat cut | same | 1 frame | white silhouette on navy #0e1320 → next ground | step | – | – | – |
Rule: ground changes are never dissolves; a 1-frame mask flash sits between any two grounds. Flash colour is the inverse of the next ground (white-on-black before cream; white-on-navy before cream and before colour).

## Beat B · Ribbon wrap (1.80–2.33s, held to 2.93s)
Window 1.80–2.93s. Ribbon #926137 (copper highlight lighter at the bend), thickness ≈0.07 W, round cap, ground cream #f3f1ed, subject black. Progress read from ribbon pixel area (26–39 frames), normalised.
| element | trigger | start | dur | from → to | easing | stagger | cadence | still read |
|---|---|---|---|---|---|---|---|---|
| ribbon arc (top-left, down left side) | cut to cream +0.13s (frame 27) | 1.80s | 0.27s | draw 0 → 100% (area 2, 44, 79, 97, 100%) | `E.bez(.25,.1,.25,1)` (fit rmse 0.011, "ease") | – | 4 frames | ends 2.07s |
| ribbon band behind torso (right side) | after arc | 2.07s | continuous | passes BEHIND the subject mask (hidden where body covers it), re-emerges right of the body | same | none | – | – |
| ribbon band in front (lower, across arms) | end of arc | 2.07s | 0.27s | cap x ≈ 0.55 W → off left; area 0, 20, 79, 97, 99% | `E.bez(.4,0,.2,1)` (material standard) | 0 ms after arc | 4 frames | ends 2.33s |
| ribbon after landing | – | 2.33s | 0.6s | slow rotate ≈ 2–3° and drift ≈ 0.02 W (ambient) | linear | – | continuous | no static frame |
| "behind" (serif italic, ≈0.30 W) | cream frame | 1.73s | 0.13s | blur 12 px → 0, opacity 0 → 1 | `E.bez(.5,1,.89,1)` | – | – | – |
| "my" | word | 2.0s | ≈0.07s | pop beside "behind" | same | 0.2s after "behind" | – | – |
| "head?" (≈0.80 W, below subject layer) | word | 2.07s | 0.3s | blur → sharp, scale 0.9 → 1, cut by the head mask | `E.bez(.25,.1,.25,1)` | 0.07s after "my" | – | steady from 2.4s |
Layer order bottom → top: cream ground · "behind my head?" text · ribbon rear segment · subject black mask · ribbon front segment.
