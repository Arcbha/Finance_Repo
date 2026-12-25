# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Picture resolution — failed in 3 of the last 10 posts
- **Last seen:** premarket-2026-12-17-v2 — cover-20261130-173110-shots-03-01-x2160.png 1520×840 shown 1080×1350 (×3.21)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COV
- **Cleared before** on premarket-2026-12-23-cover by changing: `facts[0].cite` → notes.md F14; `facts[0].text` → 0.38%; `facts[1].cite` → notes.md F14; `facts[1].text` → 97.35
- **Cleared before** on premarket-2026-12-17-v2-cover by changing: `(no spec change: assets, page or engine)`

## Spacing — failed in 3 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** premarket-2026-12-23-v9 — tag→body gaps differ across the split-horizontal slides (median 77 px; off by > 16: slide 3:56)
- **Cleared before** on premarket-2026-12-22-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-23-v9 by changing: `(no spec change: assets, page or engine)`

## Sameness review — failed in 3 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** premarket-2026-12-24 — measured close to midday-2026-12-11 (top-3 0.772) but the review names nothing they share — look again at slide 02 vs midday-2026-12-11 04; measured close to evening-2026-12-11 (top-3 0.744) but the review names nothing they share — look ag
- **Cleared before** on premarket-2026-12-22 by changing: `leaderFace.person` → Anil Agarwal; `leaderFace.photo` → assets/leader-anil-agarwal.org&utm_campaign=api&utm_content=original; `leaderFace.slide` → 4; `leaderFace.source` → https://en.wikipedia.org/wiki/Anil_Agarwal_(industrialist)
- **Cleared before** on premarket-2026-12-24 by changing: `(no spec change: assets, page or engine)`

## Cover motion reviewed — failed in 3 of the last 10 posts
- **Needs:** the reviewer looked at loop-strip.jpg at phone size and wrote poster.json motion.review "pass: <what moves>" — the named action reads, no hole, no half-object left behind, no moving ground (E-090)
- **Last seen:** premarket-2026-12-24 — fail: the mitt's fingers fold over the ball and reopen as planned against a still backdrop, but the cover shows faint see-through copies of the fingers and glove edge beside the mitt, which read as half-objects left behind.
- **Cleared before** on premarket-2026-12-23 by changing: `slides[1].art` → A solitary oil pumpjack in silhouette against a hazy orange sunset, vast desert ; `slides[1].copy[0]` → Brent (the world oil price) rose for the fifth session on Middle East tensions.; `slides[1].copy[1]` → GIFT Nifty (overnight Nifty futures) was at 25,478.00, -0.04% vs previous close ; `slides[1].fact` → F12 | Brent crude climbed above $91 a barrel on Tue 22 Dec 2026, extending gains
- **Cleared before** on premarket-2026-12-24 by changing: `slides[2].art` → Close view of the tangerine baseball mitt: Turned palm-down and closed on a tabl; `slides[2].seedreamAssets[0]` → studio/carousels/premarket-2026-12-24/assets/seedream/premarket-2026-12-24-s3-4d; `slides[6].art` → Centered view of a marble federal bank building in Washington, steps and columns; `slides[6].chromeColors.swipe` → #54466E
