# critic 2/2 · bajaj-ireda-jfs-q2 · ESCALATE · 1 blocker · 2 fixes

This is a preview on estimated timings, so timing is judged roughly. I checked style-sheet.jpg, a 2 fps contact sheet and single frames at 0.5, 0.9, 8.0, 8.6, 9.3, 10.3, 12.0, 13.0, 15.0, 16.3, 17.3, 18.0 and 18.3 s.

## Machine checks
All ✓. The longest gap is 1.49 s at 27.3 s, which is borderline and sits inside the Dussehra full-bleed photo. B-roll is 29%, own shots 86%, Freshness 0.33 against eternal-q2.

## Loop-1 blockers
1. **Hero in the first second: resolved.** The lime taproot starts drilling at 0.35 s under "Jio Financial · Q2 FY27" with the LENDING · YOY label. +154% starts counting at about 1.3 s and settles at about 3 s. The red "fell" and −51% follow at about 4 s. The Ambani cameo is gone.
2. **T6 caption plates: resolved.** At 13.0 s there is one cue ("IREDA: loans"). At 15.0 s there is one sprout cue ("Profit, just 1%"). There is no empty wipe plate and no two cues on screen at once.
3. **Soil vs spacex-earnings: resolved.** The strata are warm umber and ochre with visible band steps, so they read as earth on a phone and not as graphite. The lime EndBrand still matches spacex (minor, see notes).

## Blocker (new)
1. **Wrong-subject B-roll on the Jio line.** From 15.17 to 16.66 s the Muppandal wind-farm photo is on screen, labelled "Muppandal · wind power · Tamil Nadu". The second half of it plays under the caption "And Jio:". Jio Financial is not a renewables lender, so a viewer reads wind turbines as Jio. Wind also duplicates IREDA's solar cutaway at 10.9 s.

## T8 / Orchard
- **The "Loans" / "Profit" key pills never read.** keyRoot fades in at about 7.0 s, under the Sanjiv B-roll (6.78–7.84 s). keyFruit is anchored to "profit" (9.53 s). Both are forced out by `kOut = FO[0]+0.6..0.9`, which is about 7.7–8.0 s. Result: keyRoot is visible for about 0.15 s and keyFruit never appears. Frames at 8.0, 8.6, 9.3 and 10.3 s show no pill. The metaphor still carries without them: the hook's LENDING · YOY and PROFIT · YOY labels set the grammar, and in the Orchard each root count lands on "loans" and each fruit count lands on "profit". So this is not a blocker. The fix is optional (fix 2).
- **The Bajaj and IREDA figures land on their words.** Bajaj +26% counts on "loans" (8.0–8.6 s) and +29% counts on "profit" (about 10.3 s). IREDA +15% counts on "loans" (13.0 s) and +1% counts on "profit, just" (15.0 s).
- **No narration explains the metaphor.** The banyan B-roll has been removed. T8 ✓.

## Signature: Jio plunge
- **Pass.** At 16.3–17.3 s Jio becomes the active tree and the other two dim. On "halved" (about 18 s) the fruit turns red and shrinks, the root plunges past last year's depth and runs off the frame, and the camera pulls back. Then the reel whips to BKC. It is the best moment in the reel. There is no counter inside the motion, so T7 ✓.

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
|---|------|---|---|---|
| 0 | Taproot | ✓ thin lines, Inter, umber soil | ✓ one drill, one count | ✓ +154% hero by about 1.3 s |
| B | Sanjiv (WEF) | ✓ | ✓ | ✓ |
| 1 | Orchard | ✓ | ✓ trees take turns | ✓ (the key pills are dead, see above) |
| B | IREDA solar | ✓ | ✓ | ✓ the right subject |
| B | Muppandal wind | ✓ | ✓ | ✗ wrong subject under "And Jio:" |
| B | BKC night | ✓ | ✓ whip lands under the photo | ✓ (Jio's registered office is in BKC, and so is the NSE) |
| 2 | DoorFrame | ✓ | ✓ the count settles before the pull at "lagged" | ✓ |
| 3 | HeadlineProof | ✓ | ✓ karaoke now, no chip cluster | ✓ the headline, with the face secondary |
| B | Dussehra | ✓ | ✓ | ✓ |
| 4 | VerdictDay | ✓ | ✓ | ✓ the Wed 21 lime card |
| 5 | EndBrand | ✓ | ✓ | ✓ |

## Extra checks
- **T7:** pass. No scrambles. Each push, whip, pull and punch fires after its counter has settled.
- **Novelty:** pass. Soil-section now reads as earth. Taproot, Orchard, DoorFrame and VerdictDay are new. Caption-sprout is still subtle (the leaf is small) but legible.
- **Stagnation:** pass. 86% of the runtime is own shots and no stale cards. Only the noir lime EndBrand matches spacex-earnings (minor).
- **Viewer:** 3 s holds (+154% counts, then the red "fell"). 10 s holds (Sanjiv, then the Orchard counts). 20 s holds (the plunge, then the BKC whip). There is a pattern break every 2–3 s. The only place a viewer might drift is about 1.5 s of idle Dussehra photo around 27–28.8 s (minor).

## Fixes (for the editor; ESCALATE because this is loop 2)
- broll[2] (Muppandal wind) · images → `["assets/photo-ambani-davos.jpg"]`, name → `Mukesh Ambani`, role → `Reliance · spun off Jio Financial`, at → `word:Jio#2-0.3`, out → `word:up-0.1` · because the B-roll must show the real subject of the line (T8: B-roll shows the real world of *this* line). The wind farm reads as Jio. B-roll share stays at about 27%.
- SHOT: Orchard · the key pills: keyRoot in at `roots[0]-0.05` (after the Sanjiv B-roll), keyFruit at `fruits[0]-0.05`, kOut → `P(t, fruitsEnd[0]+0.2, fruitsEnd[0]+0.5)`, so both pills sit on screen together for about 1 s · because the pills are dead now (keyFruit is never visible). Optional: the metaphor already reads without them.
