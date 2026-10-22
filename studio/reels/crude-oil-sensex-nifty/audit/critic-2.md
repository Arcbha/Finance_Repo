# critic 2/2 · crude-oil-sensex-nifty · ESCALATE

This is a preview on estimated timing. I ignored the stamp and judged timing only roughly. The machine audit is all ✓. I checked the sheet and the rendered frames (build/frames) at 0.5–3.4 s, 6.3–8.9 s, 9.5–18.6 s and 24.2–27.0 s.

## Verdict: ESCALATE · 1 blocker · 1 fix (for the editor)

All three blockers from critic-1 are resolved:
- **Hero figure:** "$109" counts up to hero size (about 270 px) by about 1.1 s. "a barrel" shows once, small, below it. "Brent crude" sits clearly a size down. ✓
- **Choke:** by 8.3 s the barrier is a solid loss-red bar across the neck. The convoy queues nose to tail against it, the downstream lane is empty and the red heat is strong. It reads as "choked" and is now the reel's most graphic frame. ✓
- **Captions:** every cue is `ais`, with no serif, wipe or karaoke overrides. ✓

**Remaining blocker (material, not idea):**
1. **Third-party watermark on screen.** In B-roll 2, `assets/photo-rupee.jpg` carries the photographer's red script signature "JoeGoaUk" in its top-right corner. The crop leaves "Jo" visible at the top-right of the frame for the whole rupee cutaway (15.3–17.2 s). Another photographer's signature on the frame is foreign type on our material, and it would ship in the published reel. No builder field can crop an image, so this goes to the editor/director.

## Per shot

| # | Shot | t | Same material? | Same calm? | One subject? |
|---|---|---|---|---|---|
| 0 | OpeningFigure | 0–3.6 | ✓ blue field, Inter, white type | ✓ one push plus the count-up | ✓ "$109" alone at hero size, "a barrel" once below |
| b | B-roll pump | 3.6–6.0 | ✓ colour photo | ✓ | ✓ |
| 1 | HormuzStrait choke | 5.9–9.0 | ✓ drawn chart, plain labels | ✓ one act: the bar drops, the queue bunches, the heat rises | ✓ the queue at the bar |
| 2 | Scissors | 9.0–15.3 | ✓ white card, pos/neg tiers | ✓ whip in, then a push at "Nifty" breaks the hold | ✓ one slope chart |
| b | B-roll rupee → airline | 15.3–19.6 | ✗ the "Jo" watermark sits top right on the rupee photo (blocker 1). The notes are now current-series ₹500 ✓ | ✓ | ✓ |
| 3 | HeadlineProof | 19.5–24.0 | ✓ golden card | ✓ focusPull, punch at "trigger" | ✓ |
| 4 | HormuzStrait open | 24.0–27.8 | ✓ | ✓ pull at "reopens". The bar parts, the queue leaves front first and the heat cools to blue | ✓ |
| b | B-roll Dalal Street | 27.8–29.9 | ✓ clean name tag | ✓ | ✓ |
| 5 | EndBrand | 29.9–31.6 | ✓ | ✓ | ✓ |

## Signature and mix (T9, T9b, T10)
- **T9 ✓:** HormuzStrait is the most graphic idea in the reel: the red heat and the barrier against the blue sea. It returns as its own resolution (choke → release, 2 appearances, 8.8 s, not adjacent).
- **T9b ✓:** the `ais` subtitle carries 100% of cues. It is calm and premium: a dotted track, a chevron marker and a wake. It varies within itself (the centred, larger "crude could cool." over the map; red and green wakes under "down" and "up"). No chips, no plates.
- **T10 ✓:** news proof (HeadlineProof), price/comparison (Scissors), signature ×2 and B-roll (4 photos, 28%, never more than 2 in a row) all appear. It is a mix, not a slideshow.

## Visuals talk (T8)
✓ The labels are plain geography and plain data (IRAN, OMAN · UAE, STRAIT OF HORMUZ, REBASED TO 100). The B-roll is literal: pump, rupee, airliner, BSE. The script decodes no metaphor.

## Stagnation and novelty
- Against vodafone-idea-q2 (cream and orange, a dial), spacex-earnings (dark and lime, mission clock) and jio-ipo (blue launch, stock cards), this reel is not the same template with new numbers. 62% of the runtime is in shots written for this reel, there are no stale cards, and freshness is 0.46.
- New devices: hormuz-strait ✓ reads as new on screen, caption-ais ✓ new, scissors-slope ✓ new. sea-chart now reads faintly as isobaths behind Scissors, which is enough.

## As a viewer
- **3 s:** the big "$109" holds attention.
- **6–9 s:** the choke with its red heat is the strongest frame.
- **10 s:** the slope chart is a good turn.
- **13 s:** the push at "Nifty" keeps it moving.
- **15–20 s:** two cutaways.
- **20–24 s:** the headline card is the softest stretch. The punch at "trigger" carries it.
- **24–28 s:** the release, then Dalal Street, then the end card.
- There is a pattern break every 3–5 s. I would not swipe.

## Fixes
- DIRECTOR/ENGINE (editor): `assets/photo-rupee.jpg` · crop off the photographer's red "JoeGoaUk" signature in the top-right corner, or swap in an unwatermarked current-series ₹500 photo with the same framing. Then re-render that B-roll. · because material (foreign type, third-party mark on frame). The shotlist `broll` entry stays unchanged.

## Minor notes (not blocking)
- At 17.6–19.6 s the white `ais` words, and the pale-blue "margins.", sit over the airliner's white nose. They stay readable thanks to the shadow, but contrast is the weakest in the reel. Check after the voice. If needed, the director can shift the photo framing so the nose sits above the caption band.
- Longest idle gap is 1.49 s at 5.96 s, just under the 1.5 s limit. Re-check it on the real voice timings.
