# critic p2 1/2 · jio-ipo-netflix · FIX

1 blocker (machine) · 5 fixes. This is a preview on estimated timing, so word landings are judged only roughly.
The B-roll pass worked: 27% in cutaways, 4 cutaways, freshness 0.27, and every cutaway is on-topic. The reel now overshoots in the other direction. Mean motion is 5.41 against a ceiling of 4.0, with pattern breaks every 1–2.5 s where 3–5 s is wanted. The fixes keep every cutaway and every caption style. They remove stacked events (scale changes on top of photo entries, and image swaps inside a cutaway) and soften amplitudes.

## Viewer first ("Netflix, not Discovery")
- **3 s: stays.** ₹30,213 lands at 0.35 s on the ember tile field. At 1.64 s the burnt-orange Jio World Centre fountain comes in as an inset, and its colour matches the field. That's the best cut in the reel.
- **10 s: stays.** Headline proof, then the towers, then the 2.9% sliver. The sliver arrives through a whip at 8.75 plus a 0.18 pull at 9.20, which is the most violent second in the content.
- **20 s: stays.** Ambani at "R-I-L" (14.27) and Dalal Street at "Since" (17.39) are the right cutaways on the right words.
- **Pattern breaks:** 0 / 1.64 / 2.25 / 3.23 / 4.19 / 6.38 / 7.94 / 8.75 / 9.20 / 11.16 / 14.27 / 15.49 / 16.60 / 17.39 / 18.88 / 19.97 / 21.68 / 23.16 / 24.14 / 26.40. Breaks come every 1–2.5 s, so the reel feels like a slideshow rather than a series. The hook shows 3 photos in 2.5 s (fountain, then store, then BSE tower), and the BSE building appears again at 21.7.
- **Swipe moment:** about 21.6–24.4. In that stretch the bell photo crossfades in over MoveSplit, then the inset shrinks it, then it crossfades to the ticker screen, then everything crossfades out to BidWeek. That's four scale or image events in 2.8 s, and it is 17% of all motion in the reel. Fatigue sets in here, just before the payoff (the dates).
- **Feels like the reference?** Partly. All 5 cue styles read as distinct (wipe, karaoke chips, serif "biggest", run bar, chips), and the ghost words EVER, just and Retail land. The camera layer is what makes it louder than the reference. Phrase steps, whips, the pull and the insets all fire, often on the same word as a photo entry. For example, the 0.10 phrase step at 14.27 is on the same frame as the Ambani entry.
- **Freshness 0.27:** fresh.

## Machine checks
| ✗ check | shot-list cause |
| --- | --- |
| Mean motion 5.41 (2.0–4.0) | I measured the frames and attributed motion to segments (my scale: 4.26 mean; a ~26–30% cut is needed). The biggest shares: bell cutaway (entry + inset + image swap + exit) 21.6–24.6, **21.7%**. Hook cutaway (entry + inset + 2 swaps + return to full frame + focusPull) 1.5–4.6, **18.9%**. Whip + 0.18 pull 8.6–10.5, **9.7%**. Dalal Street (in-photo push, engine-side) 17.3–19.5, **13.6%**. Ambani in/out 8.6%. Calm stretches (LotTicket, MoveSplit, BidWeek) are about 1% each, which is fine. |

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
| --- | --- | --- | --- | --- |
| 0 | LotWall + hook B-roll | ✓ ember field, Inter; the photos are clean | ✗ 3 images in 2.5 s inside an inset that grows back to full frame at about 4.0, then the focusPull. Too many moves | ✓ per frame |
| 1 | HeadlineProof | ✓ golden's device | ✓ | ✓ "EVER" ghost band behind is fine |
| 2 | RecordTowers | ✓ | ✓ (the 0.10 phrase step at 6.38 is a visible jolt; softened by fix 5) | ✓ |
| 3 | Sliver | ✓ | ✗ whip 0.5 plus pull 0.18 in 0.45 s, so it enters through a blur storm | ✓ 2.9% |
| 4 | LotTicket + Ambani | ✓ | ✓ mostly. The crossfade in and out double-exposes ₹13,428 over Ambani's face for about 0.3 s | ✗ (soft) the caption "get a ₹2,500 Cr quota" in unread-grey over the white kurta is barely legible. The name lower-third sits flush on the left frame edge |
| 5 | MoveSplit + Dalal Street | ✓ | ✗ (soft) the in-photo push is strong (6% of the reel's motion on its own) | ✓. The run-style dark bar is pre-sized wider than its words, so a long empty plate shows at 17.45 |
| 6 | BidWeek + bell | ✓ | ✗ bell enters full frame, shrinks to an inset, swaps to the ticker screen, then exits | ✓ per frame |
| 7 | EndBrand | ✓ | ✓ sweep | ✓ |

v1 failures: no stacked clutter ✓ · no template labels ✓ · hero figure in the first second ✓ · caption plates. The run-style bar is a plate by design (editor-pinned). It is acceptable while it's sized to its words; see the ENGINE note.

## Fixes
- reel · moves → remove `{"kind":"inset","at":"word:Anchors","amt":0.22,"dur":1.4}` · because mean motion ✗ 5.41: the bell photo enters full frame and immediately shrinks to an inset. The cutaway is already the pattern break.
- reel · broll[3] → `"at": ["word:Anchors"]`, `"images": ["assets/photo-bse-bell.jpg"]` (drop photo-bse-screen.jpg; `out` unchanged, so B-roll share is unchanged) · because mean motion ✗: the swap at "Retail" plus the exit 1 s later add 2 events in 1 s. The "Retail" ghost word carries the beat.
- reel · broll[0] → `"at": ["end:rupees+0.1","word:Platforms"]`, `"images": ["assets/photo-jwc-fountain.jpg","assets/photo-jio-store.jpg"]` (drop photo-bse-tower.jpg; `out` unchanged) · because mean motion ✗ and one subject: 3 photos in 2.5 s reads as a slideshow, and the BSE building already appears in the bell cutaway.
- reel · moves amplitudes → hook `inset` amt 0.26 → 0.14 · `pull` at word:sells amt 0.18 → 0.06 · `whip` at word:Yet amt 0.5 → 0.35 · `whip` at word:One amt 0.6 → 0.4 (keep every `at`/`dur`) · because mean motion ✗: whip + pull at 8.75–10.4 is 9.7% of the reel's motion, and the inset's return to full frame at about 4.0 is the single biggest spike in the hook.
- reel · captions.levels → `[0, 0.04, 0.02, 0.05]` · because mean motion ✗: the 0.10 phrase steps land on the same frames as the RecordTowers entry (6.38) and the Ambani cutaway (14.27). Phrase re-frames should be felt, not seen as a jump.

Expected effect, by my frame measurement: about 30% less motion, so roughly 3.7–3.9 on the audit scale. If it is still above 4.0, the remaining lever is engine-side (below).

## For the editor (not builder)
- ENGINE: B-roll `full` in-photo push. Halve the push amplitude and ease it over the whole hold. Dalal Street alone is 6% of the reel's motion during its 1.5 s hold.
- ENGINE: B-roll `name`/`role` lower-third. Inset it to the safe-zone left (70 px). It currently sits flush on the frame edge (Ambani, 14.9 s).
- ENGINE: captions over a `full` B-roll photo. Unread karaoke words need the field caption treatment (white + scrim). The grey "get a ₹2,500 Cr quota" is unreadable over the white kurta.
- ENGINE: `run` caption bar. Grow the bar with the typed words rather than pre-sizing it to the full phrase (an empty dark plate shows at 17.45).
