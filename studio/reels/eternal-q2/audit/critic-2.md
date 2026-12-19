# critic 2/2 · eternal-q2 · PASS · 0 blockers · 0 fixes (2 minor notes)

This is a preview on estimated timings, so word landings are judged only roughly. I checked frames from renders/eternal-q2.mp4 at 30 fps.

## Loop-1 blockers
| # | Blocker | Now | Result |
|---|---|---|---|
| 1 | 2.05 s gap from 14.24 s | Group 3 now has three photos: handover at "dark" (14.2), bag at "says" (~15.3), rider at "Securities" (~16.3). The longest gap is 1.44 s, from 11.21 s. B-roll is still 27%. | ✓ |
| 2 | 250 count ghosting in the photo dissolve (T7) | Frames 378–388: the Zomato photo dissolves out and the field shows a static value. The count runs only on the clean yellow field: 30 (13.0), 135 (13.2), 234 (13.6), 250 (14.2). No scrambled digits over the photo. | ✓ (see minor note 1) |
| 3 | kot ticket clipping | At 2.5 s and 3.0 s it reads "That's the jump in profit Kotak" in full. At 24.8 s and 25.3 s it reads "A stock that ran against the traffic." in full, with "against" highlighted. Nothing is clipped. | ✓ |
| 4 | Dhindsa cameo length | Enters on "engine". It is on screen from about 7.0 s to 8.6 s (≈1.5 s). The name and role can be read. | ✓ |
| 5 | Cameo tag over photos | The name is now white and the role is light. "Albinder Dhindsa / Group CEO, Eternal · built Blinkit" reads clearly over the dark Blinkit photo. | ✓ |

## Machine checks
Everything passes (style.txt). Pan 2.0%, reversals 0.41/s, motion 2.83, gap 1.44 s, B-roll 27%, figures match, length 29.51 s.

## Per shot
| Shot | Same material? | Same calm? | One subject? |
|---|---|---|---|
| OrderBill | ✓ | ✓ | ✓ +351% |
| HeadlineProof | ✓ | ✓ | ✓ |
| FieldFigure (pin-drop) | ✓ | ✓ the count settles on the clean field | ✓ one figure per step |
| B-roll + cameo | ✓ the tag is fixed | ✓ | ✓ the cameo is the subject for 1.5 s |
| B-roll group 3 (3 photos) | ✓ | ✓ one cut per word anchor | ✓ |
| WrongWayRider | ✓ | ✓ | ✓ |
| ArrivingCard | ✓ | ✓ | ✓ ETA |
| EndBrand | ✓ | ✓ | ✓ |
| kot captions | ✓ fit the cue | ✓ | ✓ |

## v1 failures
There are no caption plates (the kot ticket is a designed device and fits now), no clutter, no template labels, and there is a hero in the first second.

## Viewer (4)
- **0–3 s, stays.** The bill and the +351% count land at once.
- **3–10 s, stays.** HeadlineProof, then the cameo, then the pin field with 22.7%. There is a break every 2–3 s.
- **14–17.6 s, stays now.** Three photos change on the words. The attribution line no longer sits on one still.
- **17.7–25 s, stays.** WrongWayRider is the signature, and the cut to the rider crowd lands on "traffic".
- **25.7–29.5 s, pays off.** ArrivingCard closes the bill-to-delivery loop.
- **Swipe moment:** none clear. The weakest stretch is the 11.2–12.6 s Zomato-app still (1.44 s, within limits).

## Novelty (5)
route-map, pin-drop, caption-kot, order-bill, wrong-way-rider and arriving-card are all on screen. Caption-kot now reads as a finished device. Nothing carries over from spacex-earnings: texture, background and caption look all differ.

## Stagnation (6)
48% of the runtime is in shots written for this reel, with no stale cards, and the closest reel is spacex at 0.46. FieldFigure is the only stock layout, and the pin-drop texture sets it apart. This is not the same template with new numbers.

## Minor notes (not blockers)
1. **FieldFigure step swap, frames ~382–388 (12.75–12.95 s).** The new label "New Blinkit dark stores in Q2" appears while the old "22.7%" is still the value. The value then crossfades to "0 stores" with a brief double image. It lasts about 0.25 s, half-hidden by the red-to-yellow dissolve, and no digits scramble.
   ENGINE: FieldFigure should swap label and value in one move, holding the new step at 0 until `anchors.values[n]`.
2. **Assets.**
   - The Dhindsa source is still 1200×900, below P4. No larger original exists, and it is used only as a small cutout.
   - photo-blinkit-handover.jpg appears twice (≈6.9 s and 14.2 s) because no dark-store interior could be fetched. Replace it when a ≥1200 px Blinkit dark-store photo turns up.

## Fixes
None.
