# critic 1/2 · jio-ipo-camera · FIX

Brief judged: camera-led variant (theme noir, captions play, 6 moves). Preview, estimated timing, so timing is judged roughly.

## Machine checks
All ✓ (pan 10.4%, reversals 0.75/s, gap 1.50s, 6/6 figures match). Nothing from style.txt blocks.

## Visual blockers (3)
1. **The figure is clipped as it lands (13.2–13.6s).** The punch on `13,428` (amt 0.12) scales a full-width hero figure past the left edge, so "₹11,836 → ₹13,428" is cut at the ₹ while it counts and settles.
2. **The EVER ghost band adds clutter and works as a caption plate (5.4–6.4s).** It stacks three layers of one word: the giant ghost "EVER", the caption "EVER." in italic on top of it, and a full-width lime band under the caption. The band outshines the Jio chip, which is the real subject of the pull-out. This is v1 "caption plate + stacked clutter".
3. **Caption and card collide (19.3–20.0s).** The 3-line play cue "Since the price band, RIL is / *up* / 2.3%." rises to about 1270px and crosses the SearchToChart card's bottom edge. The push on `Since` enlarges the card into the band. With no push, the card bottom (about 1300px) still touches the caption.

## Camera moves: motivated?
| # | move | word | verdict |
|---|------|------|---------|
| 0 | punch 0.14 | rupees (1.13s) | ✓ lands with the count, figure fits |
| 1 | pull 0.22 | EVER (5.35s) | ✓ reveals the whole dock for the newcomer. Spoiled by the ghost band (blocker 2) |
| 2 | whip 0.9 | Yet (8.75s) | ✓ the turn in the story, a strong motive |
| 3 | punch 0.12 | 13,428 (12.77s) | ✗ motive is right, but it clips the full-width figure (blocker 1) |
| 4 | push 0.1 | Since (17.39s) | ✗ lands on a function word. It also causes the card to pump in size (19.5–21.5s) and the caption collision |
| 5 | whip 0.6 | Anchors (21.68s) | ✓ new topic, a clean handoff |

## Per shot
| # | shot | same material | same calm | one subject | note |
|---|------|---------------|-----------|-------------|------|
| 0 | OpeningFigure | ✓ lime field, ink type, no plates | ✓ one count + punch | ✓ ₹30,213 Cr is hero by 1.0s | |
| 1 | Dock | ✗ lime ghost band = caption plate | ✗ pull + ghost + newcomer all on EVER | ✗ band vs Jio chip | blocker 2 |
| 2 | FieldFigure | ✓ cells field = golden G5 | ✗ punch on a full-width figure | ✓ one figure per step | blocker 1. Minor: sub "12 × ₹1,119" is low contrast on the grid |
| 3 | EntityCard | ✓ | ✓ | ✓ RIL | |
| 4 | SearchToChart | ✓ | ✗ push + card pumping 19.5–21.5s | ✗ caption crosses the card | blocker 3 |
| 5 | PhotoHero | ✓ | ✓ | ✓ Jio mark | label "Anchor book opens" finishes writing only as the shot exits (about 23.2s) |
| 6 | HeadlineProof | ✓ | ✓ | ✓ headline + tags | minor: the "Retail" accent caption outweighs the date tags |
| 7 | EndBrand | ✓ | ✓ | ✓ | |

v1 check: caption plate ✗ (EVER band), stacked clutter ✗ (EVER), template labels ✓, hero figure in the first second ✓.

## Fixes
- shot 2 (FieldFigure) · moves[3].at → "word:12" (keep kind punch, amt 0.12, dur 0.8) · because a figure must read when it lands: at 0.12 the full-width ₹13,428 is cut at the frame edge, while "12 shares" is about 68% of the width and stays inside after the punch
- shot 1 (Dock) · captions.ghosts → [] (remove the EVER ghost and its band) · because of the v1 caption plate and stacked clutter: ghost + caption + band on one word, and the band outshines the Jio chip the pull is revealing
- shot 4 (SearchToChart) · moves[4] (push @ word:Since) → remove · because the push grows the card into the play-caption band (collision 19.3–20.0s), "Since" is not a motivated beat, and the morph already moves this shot. The reel keeps 5 moves
- shot 5 (PhotoHero) · anchors.label → "word:bid" · because the label currently finishes writing during the exit into HeadlineProof (in at 23.055s); one subject per frame at the handoff
- ENGINE: SearchToChart under captions.style "play" must keep the card bottom above the play-cue top (a 3-line cue with an accent line rises to about 1270px). The card at rest ends near 1300px, so the collision remains after the push is removed. Lift or shorten the card when the cue has an accent line, or reserve the band.
