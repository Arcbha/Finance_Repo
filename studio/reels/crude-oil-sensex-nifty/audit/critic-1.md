# critic 1/2 · crude-oil-sensex-nifty · FIX

Preview on estimated timing (stamp ignored, timing judged roughly). Machine audit: all ✓, no machine blockers.

## Verdict: FIX · 3 blockers · 4 fixes

Blockers:
1. **Caption looks copied from the previous reel (P13, T9b).** `captions.cues` brings back vodafone-idea-q2's three caption looks: cue 1 `serif` (big italic "pays", with "India" floating above it to the right), cue 5 `wipe` (black slanted plate "Dearer oil hits /"), cue 9 `karaoke` (blue block behind each word of "crude could cool."). Two of these are plate/chip looks, the v1 failure. The reel's own `ais` track is calm and premium and should carry every cue.
2. **No hero figure in the hook (v1 failure, OpeningFigure).** "$109 a barrel" renders at about subject-label size (around 90 px) because the figure's unit "a barrel" is joined onto the number and the line is fit-shrunk. "a barrel" also shows a second time as the tailWords line. Golden: the number alone, huge, in the first second. This is the moment I would swipe away (around 2 s).
3. **The signature does not read as a choke (T9).** In HormuzStrait/choke the convoy keeps sailing straight past the red barrier on both sides (frame at 8.4 s). The barrier is a thin red tick and the red heat is faint. The picture contradicts "choked", and Scissors is currently the more graphic idea. The return (open) works as a release only if the choke first reads as a real block.

## Per shot

| # | Shot | t | Same material? | Same calm? | One subject? |
|---|---|---|---|---|---|
| 0 | OpeningFigure | 0–3.6 | ✓ blue field, Inter | ✓ one push | ✗ no hero size: $109 is the same size as "Brent crude", and "a barrel" appears twice |
| b | B-roll pump | 3.6–6.0 | ✓ colour photo, dark and moody | ✓ | ✓ (serif cue "India / pays / for" reads scattered, see fix 1) |
| 1 | HormuzStrait choke | 5.9–8.7 | ✓ land fill and labels are clean now | ✓ | ✗ subject unclear: the barrier is a tick and ships pass through it |
| 2 | Scissors | 8.7–15.3 | ✓ white card, Inter, pos/neg tiers | ✓ but 6.2 s with no move after the whip | ✓ one slope chart |
| b | B-roll rupee → airline | 15.3–19.6 | ✓ | ✓ | ✓ (note: the rupee photo shows pre-2016 demonetised notes) |
| 3 | HeadlineProof | 19.5–24.0 | ✓ golden card | ✓ focusPull, punch at "trigger" | ✓ |
| 4 | HormuzStrait open | 24.0–27.8 | ✓ | ✓ pull at "reopens" | ✓ convoy streams out; karaoke chips on "crude could cool." break the calm (fix 1) |
| b | B-roll Dalal Street | 27.8–29.9 | ✓ name tag is clean | ✓ | ✓ |
| 5 | EndBrand | 29.9–31.6 | ✓ | ✓ | ✓ |

## Signature and mix (T9, T9b, T10)
- Signature: it returns (2 appearances, 8.8 s, not adjacent) ✓. It is not yet the most graphic idea ✗ (blocker 3).
- Mix: news (HeadlineProof), price and comparison (Scissors), signature (2×), B-roll (4 photos, 28%) ✓. This is not a slideshow. The rupee and airline photos run back to back for 4.3 s, which is acceptable.
- Subtitle: `ais` (dotted track, chevron marker, wake) reads as new and premium ✓. The override cues are the problem (blocker 1).

## Visuals talk (T8)
✓ The map labels (IRAN, OMAN · UAE, STRAIT OF HORMUZ) are plain geography, the B-roll is literal, and the script does not decode any metaphor.

## Stagnation and novelty
- Shot order is fresh (closest match 0.46), and 62% of the runtime is in shots written for this reel. This does not feel like vodafone-idea-q2 re-skinned, except for its caption overrides (blocker 1).
- New devices: hormuz-strait ✓ new on screen, caption-ais ✓ new, scissors-slope ✓ new, sea-chart: the background barely reads; on the grey canvas it looks like golden's + grid (minor note).

## As a viewer
- At 3 s the hook is weak: a small "$109" on blue → fix 2.
- At 10 s the map → slope chart is a good turn.
- From 12 to 15 s the reel sits on Scissors with no move → fix 4.
- At 20 s and after: headline, then the strait reopens, then Dalal Street. That holds.

## Fixes
- shot all · captions.cues → {} (delete the "1": "serif", "5": "wipe", "9": "karaoke" overrides so every cue is `ais`) · because P13 (caption look reused from vodafone-idea-q2) + T9b (plates/chips)
- shot 0 (OpeningFigure) · props.unit → "" (the number shows "$109" alone at hero size, and "a barrel" stays only as the tailWords line) · because v1 failure "no hero figure in the first second" / one hero size. If the render still joins "a barrel" to the number → ENGINE: OpeningFigure must let props.unit "" override the figure's unit
- SHOT: HormuzStrait · mode "choke": from anchors.act on, no convoy marker may pass the barrier: the downstream lane empties, and upstream markers bunch nose to tail against the barrier. Make the barrier a solid loss-red bar ≥ 8 px spanning coast to coast across the neck. Bring the red heat up so it clearly reads behind the queue. The signature must be the reel's most graphic frame · because T9 (DIRECTOR:)
- moves · add {"kind": "push", "at": "word:Nifty", "amt": 0.04, "dur": 1.0} · because pattern break every 3–5 s (Scissors runs 9.06 → 15.27 s with no move)

Minor notes (not blocking): photo-rupee.jpg shows demonetised pre-2016 notes; DIRECTOR: swap it for current notes when assets are next touched. The sea-chart isobaths barely read on screen.
