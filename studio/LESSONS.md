# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Cover motion honest — failed in 3 of the last 10 posts
- **Needs:** `poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5)
- **Last seen:** midday-2026-12-09 — seedance · action: The kraft parcel box rocks side to side in the bottom of the glossy seat, swinging a clear few degrees toward the low rim of the seat and back to its exact starting pose, and its soft reflection in the plastic rocks with 
- **Cleared before** on midday-2026-12-09 by changing: `slides[0].clip.src`

## Picture resolution — failed in 3 of the last 10 posts
- **Last seen:** postmarket-2026-12-09 — option-a2.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-
- **Cleared before** on midday-2026-12-09-cover by changing: `coverTest.base` → studio/posters/midday-2026-12-09-cover/assets/seedream/option-a-v2-up.png; `notes` → Artwork reference: editor bookmark 20261128-191440-shots-46 (506×390 photo of a 
- **Cleared before** on postmarket-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`
