# critic 1/2 · eternal-q2 · FIX · 5 blockers · 5 fixes

Preview on estimated timings; word landings are judged only roughly.

## Viewer pass
- **0–3 s, stays.** The bill prints and +351% counts up inside the first second. The marker loop lands on "That's". It is a strong, specific hook.
- **3–10 s, stays.** HeadlineProof, then a Blinkit rider photo with the Dhindsa cameo, then the yellow pin field with 22.7%. There is a pattern break about every 2–3 s.
- **14.2–17.6 s, where I would swipe.** Two still photos (bag, then rider) play under "250 new dark stores, says H-D-F-C Securities". The words are an attribution aside and nothing new happens on screen for 2 s. This is the ✗ gap.
- **17.7–24 s, stays.** WrongWayRider is the signature and it reads: the cars stream down, the rider climbs, and the lane arrows go green on "against". The punch and the cut to the rider crowd on "traffic" give the next break.
- **25.7–28 s, pays off.** ArrivingCard closes the open loop: ETA on Wednesday, the bill rides along as a stub, and the last step pulses on "deliver". The bill-to-delivery idea runs through the whole reel.
- **Fresh?** Yes. Nothing reads as an earlier reel with a new skin.

## Machine checks
- ✗ **Longest gap 2.05 s from 14.24 s.** B-roll group 3 has only two entry points: the bag at "dark" (14.24 s) and the rider at "Securities" (16.29 s). Nothing new happens between them, and the closing caption words do not count. The fix needs an entry on "says#2" (15.24 s) without cutting B-roll time: B-roll is 27%, so moving the start later would drop it under 25%.
- All other checks pass.

## Figures (prices.json)
- Nifty: 22888.95 / 26129.6 = −12.40% ✓
- Eternal: 320.20 / 278.05 = +15.16% ✓
- +351% / ₹293 Cr matches 351.1 / 293.2, rounded to the spoken "351" ✓
- 22.7% ✓ · 250 ✓
- ArrivingCard stub +351% ✓

## T7, frame by frame
| Count | Frames | Result |
|---|---|---|
| +351% (0.4–1.4 s) | 6–42 | ✓ clean count. "+0%" shows inside the blurIn (minor; digits not scrambled) |
| 22.7% (9.3–9.9 s) | 278–310 | ✓ clean count, settles before the rings |
| **250 stores (12.65–13.9 s)** | 378–420 | **✗ the count starts inside the Zomato-photo dissolve. Frames 381–384 show a ghosted "25 / 23 stores" over the photo** |
| −12.4% (19.4–19.8 s) | 580–600 | ✓ |
| +15.2% (21.3–21.9 s) | 638–660 | ✓ |
| Whip at "This" 17.66 s | – | ✓ no counter on screen |
| Punch at "against" 23.98 s | 716–740 | ✓ counts settled 2 s earlier, no doubled digits. The dissolve to the fleet photo at 24.5 s only ghosts static figures (normal transition) |

## Per shot
| Shot | Same material? | Same calm? | One subject? |
|---|---|---|---|
| OrderBill | ✓ thermal bill, Inter ≤650 | ✓ one count + one marker loop | ✓ +351% is the hero; the overflow is deliberate |
| HeadlineProof | ✓ | ✓ | ✓ (2.1 s, then B-roll) |
| FieldFigure (pin-drop) | ✓ yellow field, light numerals | ✗ the count runs through the photo dissolve (T7) | ✓ the pins keep clear of the figure band |
| B-roll + cameo | ✗ the cameo name tag is dark grey on a dark photo and the role line is unreadable. The Dhindsa source is 1200×900 (P4 needs ≥1200 short side) | ✓ | ✗ the cameo is on screen only 0.77 s (7.53–8.30), too short to read |
| WrongWayRider | ✓ | ✓ one loop + one climb | ✓ the road is the subject and both cards are one size |
| ArrivingCard | ✓ | ✓ | ✓ the ETA is the hero |
| EndBrand | ✓ yellow field for the paper theme | ✓ | ✓ |
| kot captions (all shots) | ✗ **the ticket has a fixed width and clips the cue**: "That's the jump in profit Kota[k]" (2–3.4 s), "A stock that ran against the t[raffic.]" (24.3–25.6 s). "traffic." never prints | ✓ | ✓ |

## v1 failures
- **Caption plates:** the kot ticket is a plate, but it is a designed device and it never shows empty. Acceptable once it stops clipping.
- **Stacked clutter:** none.
- **Template labels:** none. The ORDER NOTE · nn label is small and in-world.
- **Hero in the first second:** yes.

## Stagnation (vs spacex-earnings, jio-ipo-netflix, cxmt-broll)
- Not a template with new numbers: 48% of the runtime is in shots written for this reel, with no stale cards.
- The only stock layout is FieldFigure (label + big figure on a colour field), which spacex also used. The pin-drop texture makes it read as different.
- The paper theme is shared with jio-ipo-netflix two reels back (allowed), but the map and yellow make the look clearly different.

## Novelty (P13)
- route-map: subtle (faint streets plus the dotted route and rider dot on the left), but new.
- pin-drop: reads new and strong.
- caption-kot: reads new, but is broken by the clipping.
- OrderBill, WrongWayRider, ArrivingCard: all genuinely new.
- Nothing carries over from spacex (texture, background or caption look).

## Fixes
1. shot broll[2] (full) · `at` → `["word:dark-0.1","word:says#2","word:Securities"]`, `images` → `["assets/photo-blinkit-darkstore.jpg","assets/photo-blinkit-bag.jpg","assets/photo-zomato-rider.jpg"]` · because the longest gap is 2.05 s (F16), and the word "dark stores" deserves a dark-store picture. The new photo comes first: director runs `python3 engine/assets.py eternal-q2 --photo "Blinkit dark store interior"` (≥1200 px short side). If that fetch fails, use `assets/photo-blinkit-handover.jpg` as the first image instead. Gaps become 1.0 / 1.05 / 1.27 s, and B-roll stays at 8.0 s.
2. shot 2 (FieldFigure) · `anchors.values[1]` → `"word:hundred"` (keep `valuesEnd[1]` `end:fifty`) · because of T7: the 250 count starts inside the Zomato-photo dissolve (frames 381–384 show "25/23 stores" ghosted). Starting on "hundred" (12.9 s) begins it after the dissolve clears (~12.8 s).
3. SHOT: kot · the ticket must fit its cue: grow the paper width to the full cue (max content column 70–887), or wrap to a second printed line, never clip · because "Kotak" and "traffic." are cut off on screen (T7, text never glitches).
4. broll[4] (cameo) · `at` → `"word:engine"` · because the cameo is on screen only 0.77 s. "engine" (6.88 s) gives 1.4 s, enough to read the name.
   Also, director: replace `photo-dhindsa-cutout.png` with a source ≥1200 px on the short side (the current one is 1200×900) · because of P4.
5. ENGINE: cameo name tag over photos → white name + 80%-white role with the same soft text shadow the photo captions use (T6). Right now it is dark grey on a dark photo, and "Group CEO, Eternal · built Blinkit" cannot be read.
