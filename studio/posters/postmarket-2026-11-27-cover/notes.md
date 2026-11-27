# postmarket-2026-11-27-cover — notes

## Editor override (2026-11-27, fix job)
The cover is rebuilt from the bookmarked artwork `studio/editor-assets/postmarket-2026-11-27/cover-20261127-20261127-122411-shots.jpg`: a phone screenshot of an Instagram post, with a flat illustrated garage and two rivals facing off. It replaces the v1 nightfall-constellation cover, which is still in git history and its recipe is kept in `recipes/nightfall_constellation.py`.
- Only the artwork was used. The Instagram UI is cropped out in `assets/garage-ref.jpg`. The JMSTUDIO signature, the "1/8" pill and the mute icon are inpainted out of `assets/garage-ref-clean.png`, and the original is kept. The render draws everything in code, so none of the reference's pixels reach it. I checked the render: it has no signature, no logo and no copy.
- Nothing carried over: no drivers, cars or PETRONAS / Red Bull / Shell marks, and none of the reference's copy ("if you don't fail").

Brief: the cover for carousel postmarket-2026-11-27. News: the Sensex fell 989 points to 83,339.26 (Nifty -1% to 25,607) on a weak rupee (92.99), firm crude and fear of a Fed hike.
Title kept: "Sensex sheds 989 as rupee, oil and Fed bite" · date label "27 November · Close" · tension word: bite.

## Facts
| Figure | Source 1 | Source 2 |
|---|---|---|
| Sensex -989.33 to 83,339.26 | Yahoo ^BSESN | Mint 3 PM live ("down over 900") |
| Rupee 92.99/$ (shown as the cracked coin, not printed) | ET close 92.99 | Yahoo USDINR 92.98 |
| Causes: rupee, crude, Fed fear | Mint | ET |

## Route (COVER-PLAYBOOK §7d): mix
Heavy copy of the bookmark's composition: a one-point garage, a checker of ceiling light panels, two rivals leaning back on their props and facing off across the centre with the type above, flat storybook figures with stripe piping, and riso grain. All of it is redrawn in code and charged with the day:
- Bear (the winner): taller and smug, arms crossed, in an ember-striped race suit, sitting on crude barrels (firm oil).
- Bull: slumped and worried, leaning on a cracked, tilting rupee coin (the weak rupee).
- Cyan neon index line falling on the shutter between their faces (the Sensex).
- The shutter is half down with the evening ember and a skyline under it, and the ceiling lights have gone out toward the viewer (the close).
- The faces are drawn in code (bear, bull). Built with layer `garage-close` (room + grain, numpy) plus inline SVG figures.

## Concepts
A (built) Garage face-off at the close · B bull and bear on a starting grid (reads as the start of a race, not a day that closed) · C bear refuelling with crude next to a 92.99 pit board (two focal points, over the word budget).

## Loops
1. First render: all gates pass. The ember gap read as a flat orange plank, and the bull's tail read like a string across the coin.
2. Added a skyline silhouette in the gap (it now reads as outside), removed the tail and lifted the ceiling grid one tone. All gates pass.

## Colour
Only tokens from this folder's color.json (the colorist's): night navys, ember #E8845A/#F3B48E/#A8461F, cyan #5CE1FF/#B8F2FF, type #EEF1F8. Shading uses approved hexes at reduced opacity. The gain green was not in this poster's approved list, so the bull's piping is pale cyan #B8F2FF. No new colour.

## New move
shutter-half-down-close: the back wall's rolling shutter is caught half-way down, with the evening's ember under it. The session is closing.

## Open doubts
- The bull's legs are stiff tubes. Knees with a bend would make the slump read better.
- The near ceiling is almost black so the title reads. The reference's bright ceiling charm is traded for the "lights going out" story.

## Lessons
- An editor bookmark of two rivals maps cleanly onto bull vs bear. Let posture tell the result (tall and smug against slumped) so the result needs no number.
- Story props replace the reference's machines one for one (cars → barrels / rupee coin). The composition survives and the brand content is gone.
