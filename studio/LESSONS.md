# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Cover motion reviewed — failed in 3 of the last 10 posts
- **Needs:** the reviewer looked at loop-strip.jpg at phone size and wrote poster.json motion.review "pass: <what moves>" — the named action reads, no hole, no half-object left behind, no moving ground (E-090)
- **Last seen:** premarket-2026-12-24 — fail: the mitt's fingers fold over the ball and reopen as planned against a still backdrop, but the cover shows faint see-through copies of the fingers and glove edge beside the mitt, which read as half-objects left behind.
- **Cleared before** on premarket-2026-12-23 by changing: `slides[1].art` → A solitary oil pumpjack in silhouette against a hazy orange sunset, vast desert ; `slides[1].copy[0]` → Brent (the world oil price) rose for the fifth session on Middle East tensions.; `slides[1].copy[1]` → GIFT Nifty (overnight Nifty futures) was at 25,478.00, -0.04% vs previous close ; `slides[1].fact` → F12 | Brent crude climbed above $91 a barrel on Tue 22 Dec 2026, extending gains
- **Cleared before** on premarket-2026-12-24 by changing: `slides[2].art` → Close view of the tangerine baseball mitt: Turned palm-down and closed on a tabl; `slides[2].seedreamAssets[0]` → studio/carousels/premarket-2026-12-24/assets/seedream/premarket-2026-12-24-s3-4d; `slides[6].art` → Centered view of a marble federal bank building in Washington, steps and columns; `slides[6].chromeColors.swipe` → #54466E
