# critic 1/2 · bajaj-ireda-jfs-q2 · FIX · 3 blockers · 5 fixes

Preview on estimated timings: timing judged roughly. Frames checked: style-sheet.jpg, 2 fps contact sheets, single frames at 0.3, 9.5 and 15.2 s.

## Machine checks
All ✓ (gap 1.49 s at 29.6 s is borderline but passes). B-roll 31%, own shots 87%, Freshness 0.33 vs eternal-q2.

## Blockers
1. **Hook, no hero in the first second (v1 failure).** At 0.3 s the frame holds a title, a ground line and a 10 px sprout. From 0.5 to 2.2 s the Ambani cameo (a side story: "JFS was spun out of Reliance") covers the frame. +154% first appears at about 2.5 s. This is where a viewer swipes away.
2. **T6, empty caption plate and two cues at once.** At about 13.0 s the "Bajaj: roots 26%," wipe plate is still blurring out while the "fruit" sprout cue is already on. At about 15.0 s the "fruit 29%." sprout cue sits next to the "IREDA:" wipe plate, which is only an empty white block over the solar photo. The wipe bar paints before its first word.
3. **Stagnation vs spacex-earnings (two reels back).** Same `noir` theme (graphite #1b1c21, acid lime #c4f135) and the same lime EndBrand field. Same dark HeadlineProof with a cutout face under the card, and the same red-serif loss word. The soil-section strata are about 3% luminance waves, so on a phone they read as plain black. The plant shots and B-roll keep it from being a re-skin, but the canvas and palette look like spacex.

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
|---|------|---|---|---|
| 0 | Taproot (0–6 s) | ✓ thin lines, Inter, no plates | ✓ one drill and one count | ✗ first 2 s are an Ambani cameo, not the root. After that ✓ (+154% hero; "fell" serif in red works) |
| B | Banyan full (6.5–9 s) | ✓ | ✓ | ✓ the photo is the subject, but the "Roots / the part you don't see" tag is unreadable on the bright branches (minor) |
| 1 | Orchard (9–19.5 s) | ✓ | ✓ trees take turns, and the Jio plunge with +154% is the best moment | ✓. The "ROOT = loan book / FRUIT = profit" key chips make the metaphor readable with no sound. The fruit is only a dot, but the number beside it carries it |
| B | Sanjiv, solar, BKC full | ✓ | ✓ | ✓ |
| 2 | DoorFrame (21–24.5 s) | ✓ | ✓ the count settles before the pull at "lagged" (T7 ✓) | ✓ the hatched gap plus "lagged" is a little dense but reads |
| 3 | HeadlineProof (25–28 s) | ✓ | ✗ inset frame, tags, face and 6 floating word chips all arrive within 1 s | ✗ the headline, face, two tags and chips "Bajaj / and / IREDA / reported / Monday / night." compete. The tags duplicate "Monday night" |
| B | Dussehra full | ✓ | ✓ | ✓ |
| 4 | VerdictDay (30–32 s) | ✓ | ✓ | ✓ Wed 21 lime card is a clean payoff (a Dussehra tag ghosts over the planner for about 0.3 s, minor) |
| 5 | EndBrand | ✓ | ✓ | ✓ (identical to spacex lime, see blocker 3) |

## Extra checks
- **T7:** pass. No scrambles. Every counter (+154, −51, orchard figures, Nifty +1.2) settles away from the push at "loan", the whip at "Results", the pull at "lagged", the inset at "reported" and the punch at "votes".
- **Sprout captions:** legible on dark and over the solar photo (white Inter, lime hairline). The leaf unfurl is too small to notice at phone size, so the novelty reads as "an underlined caption". Minor.
- **Root/fruit metaphor:** reads without narration only while the key chips are on screen (about 9–10.5 s). The hook Taproot has no key, but "LENDING BOOK · YOY" and "PROFIT · YOY" labels carry it. Acceptable.
- **Novelty:** taproot, orchard, door-frame and verdict-day all read as new. soil-section is barely visible (blocker 3). caption-sprout is weak.
- **Viewer:** 3 s is at risk (blocker 1). 10 s holds (banyan photo, then the orchard). 20 s holds (Jio plunge, BKC whip). There is a pattern break every 3–5 s throughout. It is a fresh idea, not a re-skin, apart from the palette.

## Fixes
- broll[0] (cameo, Mukesh Ambani) · remove the entry → the Taproot owns 0–2.5 s (B-roll share stays about 26%) · because v1 failure: no hero figure in the first second
- shot 0 (Taproot) · anchors.root → `word:lending` · because the root drill and +154% count must start inside the first second (rootEnd stays `end:percent`)
- shot 3 (HeadlineProof) · captions.cues.11 → `karaoke` · because one subject: the floating chips plus the tags clutter the inset (the tags already say "Mon 19 Oct · After market")
- SHOT: soil-section · paint the strata as warm umber/ochre bands with a visible luminance step (≥8% between bands, specks visible at 1080 px). The canvas must read as earth, not spacex-earnings' graphite black · because stagnation/P13 (noir + lime + lime EndBrand = spacex)
- ENGINE: caption transitions. A wipe cue's plate must not render before its first word, and the outgoing cue must be gone before the next cue's plate appears (empty "IREDA:" plate next to "fruit 29%." at about 15.0 s; wipe plus sprout overlap at about 13.0 s) · because T6
