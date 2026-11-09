# ig-DfWHoQrDbSZ

Source: https://www.instagram.com/p/DfWHoQrDbSZ/?vrfl=MTZtM3UwZjRrZG0xOA==
carousel · 8 slides (2 image, 6 video) · 4:5
Files: `sheet.jpg` (every slide in swipe order; video slides as 3 frames) · `thumb.jpg` · `clip.mp4` (5 s from slide 01 at 0.5s) · `metrics.json` · slides in `references/inbox/ig-DfWHoQrDbSZ/`

## Slides (mechanical — ingest v1)
Light = mean luminance 0–100 · Busy = edge pixels (text/graphic density) · Empty = negative space around the dominant colour.

| # | Type | Size | Aspect | Palette (top 3) | Light | Busy | Empty | Video |
|---|---|---|---|---|---|---|---|---|
| 01 | video | 720×900 | 4:5 | — | — | — | — | 10.5s · motion 0.44 · pan 0.0% · cuts 1 · events 2.0/s |
| 02 | video | 720×900 | 4:5 | — | — | — | — | 8.0s · motion 0.53 · pan 0.0% · cuts 0 · events 1.62/s |
| 03 | video | 720×900 | 4:5 | — | — | — | — | 8.0s · motion 0.53 · pan 0.4% · cuts 0 · events 2.0/s |
| 04 | image | 1080×1350 | 4:5 | `#1e1e1f` 52% `#242326` 18% `#0d0e10` 16% | 14.7 | 5.6% | 74.6% | — |
| 05 | image | 1080×1350 | 4:5 | `#1f2323` 29% `#0f0f11` 28% `#18291e` 23% | 14.5 | 5.1% | 71.3% | — |
| 06 | video | 720×900 | 4:5 | — | — | — | — | 8.0s · motion 0.43 · pan 0.0% · cuts 0 · events 2.38/s |
| 07 | video | 720×900 | 4:5 | — | — | — | — | 7.0s · motion 0.09 · pan 0.0% · cuts 0 · events 2.0/s |
| 08 | video | 720×900 | 4:5 | — | — | — | — | 8.0s · motion 0.52 · pan 0.8% · cuts 0 · events 2.0/s |

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · slide n (and timestamp for a video slide) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. For still slides read: the slide-1 hook, layout grid, type scale and weight, colour, the one data form, how slide n hands off to n+1, the last slide. Then set "studied": true in references/index.json. -->
- **Per-property curves, not one preset** · slide 6 @ 2-6s · engine: REQUEST: per-prop ease (y / opacity / scale each its own E.bez) on shot entrances; today only transition inEase/outEase exist · new
- **Curve by role: land, heavy, whip** · slide 6 @ 2-6s · engine: map to E.bez: land = fast start/long soft settle (eOut), heavy = S-curve with long hold at start, whip = near-linear mid then snap; label each move with its role in the director's motion column · new
- **Duration from distance and weight** · slide 5 (rules 3-4) · engine: short travel 0.2-0.3 s, big/heavy 0.5-0.7 s; exits shorter than entrances = outDur ~0.6x inDur on transition inDur/outDur (0.1-0.45 s) · new
- **Lead plus uneven-offset reactions** · slide 3 @ 2-6s · engine: NumberStack/StatCard children enter on the lead (hero bar lights blue first), siblings follow at irregular 0.05-0.14 s offsets, not a fixed 0.08 stagger; holds keep a slow drift (breathe) · F2 supports
- **Anti-example beside the fix** · slide 1 @ 2.6-7.9s, slide 2 vs 3 · engine: SplitFigure-style two-up, same content both sides, left grey/flat labelled "claude", right "mine"; the right side fills in after the left (7.9 s) so the eye compares · V1 supports (cursor only where tapped: Render button)
- **Carousel format: 8-slide proof ladder** · slides 1-8 · engine: carousel.json 4:5 on near-black #1e1e1f; slide 1 hook headline 3 lines Inter-bold ~64 px white with ONE red word ("AI-ness"), same headline slot (top ~12%) on every slide, red word changes per slide (default / mine / in-built presets / replace / after effects / /motion-designer / "MOTION"); one proof panel per slide (side-by-side video, code diff, curve plot, terminal); slides 4-5 are stills with red/green diff rows, 6 an animated plot, 7 a terminal typing, 8 repeats slide 1 panel under CTA 'comment "MOTION"' + one grey subline; hand-off = same panel layout carried slide to slide · F3 supports

Fit: carousel/pacing/transition teaching card: easing-per-move and exit-faster rules for any beat's entrances, plus a default-vs-ours hook and CTA end for studio carousels.

