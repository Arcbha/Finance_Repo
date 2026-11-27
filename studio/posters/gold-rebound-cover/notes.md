# gold-rebound-cover · learn · carousel-cover (gold-rebound slide 1)

## Brief
Cover for the gold-rebound carousel. News: on Fri 27 Nov 2026 gold bounced 1.6% to $3,622.91/oz after its lowest level in over a year (Wed 25 Nov); silver +4.6%; the lift came in the US Thanksgiving lull while bets on another Fed hike next month still weigh. Claim = the storyteller's hook (coordinator update): **"Gold's holiday bounce comes with a Fed bill."** (8 words, tension "bill"). Kicker "27 November · Gold". Head font: Big Shoulders Display 800 (editor 2026-11-27: Boska rejected, "the heading font style is bad"). Editor treatment: classical marble statue on black, gold chains, grit; built in code.

## Facts (no figure on the cover; the story behind it)
| fact | source 1 | source 2 |
|---|---|---|
| G1 spot gold +1.6% to $3,622.91, Fri 27 Nov | news/inbox/gold-rebound/article.md para 1 | article-et.md 09:01:51 IST |
| G2 lowest in over a year on Wed 25 Nov | article.md para 1 ("15-month low two days ago") | article-et.md ("lowest level since September 2025 on Wednesday") |
| holiday lull eased selling | article.md para 3 | article-et.md "Thanksgiving holiday lull eases selling pressure" |
| F3 Fed expected to hike next month + early 2027 | article.md para 4 | article-et.md synopsis / 10:03:00 IST |
Full table: studio/carousels/gold-rebound/notes.md (G1–G3, F1–F4).

## Photo
None. The statue (head, face, curls, neck, torso, broken arm) is a signed-distance sculpture ray-marched in numpy (recipes/marble_idol.py); a generic classical figure, no likeness. Chains, medallion, cracks, grit, hatching, dust: recipes/gilded_idol.py.

## References
- studio/editor-assets/gold-rebound/cover-inspiration.webp (editor): took the treatment (statue on black, light on stone, gold chains on the chest, grit). Ours: own bust, pose (head thrown back to the upper left toward the claim), crop at the chest, broken right arm, three chains + sun medallion, engraved hatching, cool Fed rim light, split claim.
- No poster-tagged reference cards exist in references/index.json.

## Concepts
A · gilded idol (chosen) — metaphor: the bounce dresses the old idol in gold again; a cold rim from the right is the Fed's bill. B · paper bill as a chain clasp (too jokey, drops the idol). C · statue's shadow as a rate step chart (two focal points).

## Loops
1. First render: head looked down (pitch sign), armlet a flat bar, stone read as terrazzo (black alpha holes from the dust erosion), chains thin cable links → fixed pitch, dropped armlet, edge-only erosion, bigger Cuban links.
2. Type switched to Big Shoulders Display 800 (editor); kit capTop fails on canvas font shorthand with font-stretch "100%" → own canvas cap metrics; claim box hugs the lines (grid crop gate).
3. Gold given a real environment (softbox + hot spot + black floor + horizon line); median pass removes march pits; engraved hatching in stone shadows; alpha softened (jaggies); scrim moved under the gold so the medallion stays bright and the bottom lines sit on near-black.
4. Warmer stone mid-tones, denser dust off the lit shoulder; compare.jpg vs the editor's image.

## Colour
All from color.json. Tension word "bill." uses #8FA8FF (rim_cool token) instead of the tension_word token #7C8CFF: #7C8CFF measures 6.6:1 on the ground, #8FA8FF 8.0:1 (COVER-PLAYBOOK contrast ≥ 7). **Colorist: please confirm or approve a different tension-word colour.**
Measured contrast (text pixels vs the art within 6 px): gilded top 11.3–11.6 · cream 14.4–15.1 · "bill." 8.0.

## New move
raymarched-sdf-marble-bust: a full figure (face included) sculpted as signed-distance primitives and ray-marched in numpy with soft shadows + occlusion, then printed with engraved hatching — no photo at all.

## Open doubts
- The face is stylised (blank eye, smooth planes); it reads as a statue at phone size but is softer than the reference's carved detail; curls read as beads up close.
- Curb links read as heavy oval links rather than a true diamond-cut Cuban.
- Hero share counted as the statue (48 %); the chains themselves are ~9 % of the frame but are the only saturated, brightest element.

## Lessons (proposals for POSTERS.md)
- A code-raymarched SDF figure (numpy, ortho, ~2 min at 1.25×) is a viable route for any statue/figure cover; profile and three-quarter-up views hide SDF faces' weakness, frontal faces expose it.
- Gold only reads as metal with an environment: a softbox + hot spot + black floor + a dark horizon line in the reflection; flat Lambert gold reads as mustard.
- PK.capTop/capHeight break when computed font-stretch is "100%" (canvas rejects the shorthand): measure caps on a canvas with an explicit `800 <px>px 'Family'`.
