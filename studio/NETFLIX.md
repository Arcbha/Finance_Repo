# Netflix, not Discovery — how to tell them apart (and how the audit does)

Editor, 2026-10-23 (ai-credit-spreads): "the beige background is similar to last time, and the visual signature shot
and signature subtitle were not that enticing. It didn't look like Netflix vs Discovery. Make principles so the
auditor can bifurcate which is which and flag." Calibrated on every rendered reel — the editor's favourites (bajaj
noir 3.2, spacex 2.3, crude 2.3) against the ones that read as explainers (ai-credit-spreads 1.4, varmora 1.6,
jio-ipo "discovery mode" 1.1).

| | Discovery (flag it) | Netflix (aim here) |
|---|---|---|
| Ground | a flat paper / pastel canvas most of the time; cards float on it | a **world**: full-bleed environments with depth — foreground, subject, background; light falloff, vignette, grain, haze |
| Light | evenly lit, mid-grey tones | **one motivated light**: deep shadows + highlights (tonal depth ≥ 75) |
| Colour | beige, cream, default theme | a **graded palette chosen for this story** (sodium/teal, neon on black, ember in smoke) — never the last 3 reels' ground |
| Frame | a card centred in a frame; the same scale shot after shot | **scale contrast**: macro close-ups → wides; the subject fills or breaks the frame |
| Signature | a diagram drawn on paper (an instrument, a chart) | a **set piece**: a full-frame scene with drama — light, particles, depth, camera through space; you'd pause on it |
| Subtitle | a plain line with a small decoration | **title design**: big, lit, layered into the scene (behind/in front of the subject), with one cinematic move per phrase |
| Story | narrated facts, a tour guide | stakes, a twist, a showdown, a payoff (T15) |
| People | logos and labels | faces, hands, places — the human cost or win |

## Hard rules (owner-set, T17)
1. **Dark or deep by default.** At most ⅓ of a reel's seconds may be a flat light canvas. A light reel needs a reason
   (a paper/print story) and still needs depth (shadows, texture, layered planes).
2. **New ground every reel.** The mean frame colour must differ from each of the last 3 reels (Δ ≥ 25 RGB).
   Never two cream / beige / paper reels within three.
3. **The signature is a set piece, not a diagram.** Full-frame (no card), lit, with depth and a camera move through
   it; its frames must score cinema ≥ 2.2 (the reel's best-looking seconds).
4. **The signature subtitle is title design.** Large type that belongs to the scene (lit by it, occluded by it, or
   carved into it); one cinematic entrance per phrase; legible muted. A wavy underline or a dot is decoration, not a style.
5. **Cards are props, not the set.** A data card may appear, but inside the world (on a surface, in light, with
   shadow) — never as a white rectangle centred on an empty ground.

## What the audit measures (engine/style_audit.py, rendered frames at 1 fps)
- **Cinematic (Netflix, not Discovery):** cinema = depth/90 + saturation/0.45 + (1 − slide share) ≥ 1.75, and slide
  share ≤ 50 % (a "slide" second = > 55 % of the frame within ±14 of its median colour).
- **Look differs from the last 3 reels:** mean frame colour Δ ≥ 25 from each; when both reels are dark (mean luminance < 100), their hue mix must differ by ≥ 0.35 instead.
- **Signature is a set piece:** the signature shots' own frames score cinema ≥ 2.2.
The critic judges the rest of the table on the sheet (rubric item 11).
