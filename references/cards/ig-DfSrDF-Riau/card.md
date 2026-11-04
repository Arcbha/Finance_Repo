# ig-DfSrDF-Riau

Source: https://www.instagram.com/reel/DfSrDF-Riau/?cplk=MnBhYXF6MXNrbHpk
9.27s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 2.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.49 | 2.32 | 2.0–4.0 |
| Still frames | 0.7% | — | low |
| Hard cuts | 7 | 0 | 0 |
| Content events /s | 2.81 | — | ≥ 0.67 |
| Longest gap between events | 0.6s | — | ≤ 1.5s |
| Average shot length | 1.16s | — | — |
| Net push-in (whole video) | 0.14%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 1.57s, 1.63s, 2.73s, 2.93s, 3.0s, 3.67s, 3.73s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Matte flash cut between grounds** · 0.07–0.20s opening; hard cuts at 1.60s (orbit scene → black ground), 1.67s (→ cream), 2.93s, 3.67s · engine: REQUEST: SubjectMatte layer (alpha cut-out of the subject, filled solid) on PhotoHero · new
  Each ground change is a 1-frame (67 ms) solid-white subject silhouette (#fff on #0e1320 / #000 / navy) that hard-cuts to the next ground; the opening flash fades 100%→65%→10% over 3 frames (0.07/0.13/0.20s). Colour full → silhouette → colour is always 3 frames or less; no dissolve between grounds.
- **Orbit words pass behind subject** · 0.33–1.57s ("Wait," → "how are these words going") · engine: REQUEST: orbit text path (ellipse around the head, z-order flips behind the mask on the far half) · new
  Serif/sans words (white, ~0.07–0.10 W cap height, soft shadow) arc round the head: each word enters small and blurred on the far side, grows toward the front, exits behind the head. One new word every ≈0.10s (frames 9–21 = 0.6–1.4s), 3–4 words alive at once. Occluded half hidden by the subject mask (words BEHIND subject).
- **Focus-pull serif words** · "Wait." 0.00–0.20s; "behind" 1.67–1.80s; "head?" 2.07–2.40s; "tracking" 3.0–3.2s, "my" 3.27s · engine: HeroObject text with blur-to-sharp (≈3 frames) · supports P9
  Serif italic (Instrument-Serif-like), colour cream #f6efea on dark / black on cream; "Wait." ≈0.28 W wide, "behind my" ≈0.48 W, "head?" ≈0.80 W (huge, second line). Each word lands blurred (~12 px) and sharpens in ≈0.2s; "head?" sits BELOW the subject layer, its letters cut by the head.
- **Ribbon wraps through the mask** · 1.80–2.33s, holds to 2.93s · engine: REQUEST: ribbon path with per-segment z (front/behind mask) · new
  One brown ribbon (#926137, ≈0.07 W thick, copper gradient, round cap) enters top-left, draws an arc down the left side (1.80–2.07s, ease), loops behind the torso (right side hidden by mask) and re-emerges in front across the arms (2.07–2.33s). Drifts slowly after landing, held 0.6s to the cut. See motion/spec.md.
- **Face-tracking HUD + typed headline** · 2.93–3.67s (cream silhouette ground), 3.73–4.8s (colour) · engine: REQUEST: TrackBox overlay (corner brackets follow a point) + mono readout · new
  Cream ground (#ebeaed), black silhouette (#000), yellow corner brackets (#efc74e), crosshair, tiny mono readout "FACE 0.925 X 0716 Y 0571" (≈0.03 W, 3 lines). Headline types "tracking my" in serif italic (≈0.55 W) then "FACE" (3.33–3.53s) in heavy grotesque caps (≈0.34 W); a yellow block cursor (#efc74e) types behind each word (3.0, 3.27, 3.33s) and is gone by 3.5s. Flash to navy silhouette at 3.67s, then full colour with tracking box on the face.
- **Yellow mono numeral over live video** · "10x" 3.73–4.9s · engine: NumberStack count/land, mono, anchored beside face box · new
  Big mono "10x" (#efc74e, ≈0.43 W wide, ≈0.09 H tall) lands at the top (y ≈ 0.12 H), blurs out by 4.87s; small white sans lines ("a second" from 4.13s, then "It knows where all of Instagram's…" 4.87–6.3s, ≈0.03–0.05 W cap height) build word by word, ≈0.07s per word. Mask use: text is above subject in colour mode.

Fit: hook / structure — a 3-flash cinematic cold open for the poster-frames hook (subject cut-out, text behind it), then a tracked-number payoff beat.

