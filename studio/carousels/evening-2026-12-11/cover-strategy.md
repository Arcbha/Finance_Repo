# Cover strategy — evening-2026-12-11 (poster-artist + colorist, Opus)

**News in one line:** India sold a new 10-year government bond on Fri 11 Dec 2026 at a 7.21% cut-off (₹34,000 crore), just under
the ~7.22% the market demanded, with repo just hiked to 6.00%, CPI at 6.09% and polled near 6.30%, and the Fed at 4.00–4.25%.
The bond cleared, and the story is the squeeze around it: the rate the state pays to borrow is the floor under every loan.

**Business face (§7h):** not applicable. A sovereign auction has no listed company or public-facing founder in `studio/leaders.json`. No RBI
official's face is used, and the RBI is named in words only.
**Freshness:** resting E030 (giant numeral in a side column beside the headline). Don't use it on slide 2 or anywhere else. The last 5 posts were on
pale blue, sage, teal and navy grounds, with gouache/engraving people and red sports cars. This post is butter paper with a cel-shaded manga duel (a) or a photographic
glass floor (c). No dusk or clock world.
**Artwork 60/40:** 98 offered. Looked at shots-28 (sword duel, manga), shots-34 (red gouache face, "CEO caricature" note) and
shots-31 (silhouette). Chose **bm-20261128-191440-shots-28**, now reserved (`art use`) as
`studio/editor-assets/evening-2026-12-11/cover-bm-20261128-191440-shots-28-evening-2026-12-11.jpg`. Why: a stare over a blade
held at eye level is "who blinks first", and the auction was a standoff between lenders and the state at 7.22%. Taste taken
for c: the clean 3D/photographic still lifes in the shelf (shots-24 capitol dome, shots-25 pink 3D form): one object, hard light,
a big quiet ground.

## Palette (colorist, `color.json` in both folders, gate ✓)
Butter page `#FBF0CF` · step `#F3E1AC` · paper `#FFFAEA` · ink `#1F1A1C` · soft `#5A4F4C` · **oxblood `#8B1A1E`** (tension:
the squeeze, "blinks", repo/CPI) · **steel `#3F6283`** (the state's bond, what cleared: 7.21%, ₹34,000 crore) · blade `#A9B8C6`
(metal and glass in the picture only). Seeds p0038 · p0037 · p0462 reshaped. The dark oxblood void lives **inside the picture only**.
Page grounds stay butter (gate "No earth / noir"). Chrome sits on butter, never on the art's dark void (LESSONS: header contrast).

---

## a · same-art: "The stare" (reimagine shots-28)
- **Route / mode:** reimagine, Seedream 5.5 image-to-image on the bookmark (upscaled ×4 first, `engine/upscale.py`).
- **Anchored:** a cel-shaded painted manga face, a tight crop from brow to chin, a straight-to-lens glare, a blade held horizontal across the
  lower face with the guard at frame left, hard warm key light from upper left, sharp cel shadow planes on the cheeks, a dark void behind,
  and one white glint on the steel.
- **Changed:** the duelist is recast as an anonymous Indian bond dealer (30s, short black hair, loosened dark tie, white shirt
  collar visible) with no real person's likeness. The sword guard is a round brass disc stamped with a ₹ symbol. In the polished blade, a thin
  reflection shows a second pair of eyes (the other side of the auction, the state). The void behind is deep oxblood with a faint
  scatter of out-of-focus amber screen digits (unreadable, no text).
- **Framing (4:5, 1080×1350):** the art fills the top ~64% (y 110→ ~860), and the face runs edge to edge. The blade crosses at y≈640–720,
  so its tip bleeds off the right edge. The bottom ~36% is a butter band (still ground) for the copy.
- **Light/texture:** cel shading with two to three tone planes, ink line work and a fine paper grain. No photoreal skin.
- **Claim (headline, ink + oxblood):** "India paid 7.21% for ten years. Who **blinks** next?" (9 words, tension "blinks"). Kicker
  "11 December · Evening", soft. Set it in a sharp condensed display with manga-title energy (not Fraunces, not Oswald/Bebas), ≥ 120 px.
- **Focal:** the eyes. **Gap to slide 2:** who blinked, the lenders or the state?
- **Motion (`motion`):** `action`: "the glint slides along the blade from guard to tip and back, the blade tilts a few degrees as
  his grip tightens, and his eyes narrow and widen slightly"; `still`: "the void, the hair outline, the butter band and all type";
  `loop`: `pingpong`. The type sits on the butter band, off the blade.
- **Negative:** no real person's face, no RBI seal or logo, no readable text in the art, no signature (clean any from the bookmark).
- **Better in one named way:** the stare gets an opponent. The second pair of eyes in the blade makes it a duel, not just a glare.

## c · wild: "The glass floor" (from the story, Data becomes a world)
- **Route:** new, Seedream 5.5 text-to-image. The medium is a photographic architectural cutaway with a tilt-shift feel.
- **World:** `place` an Indian middle-class living room (sofa, a tiffin on a low table, a scooter key on a hook) whose floor is one thick
  slab of clear glass · `number` the slab's edge is the 10-year rate, a thin etched steel band where Sol typesets "7.21%" in the
  renderer, not in the art · `props` below the glass, seen through it, a busy bond dealing floor (screens glowing, paper slips)
  standing for the state's borrowing (₹15.99 lakh crore this year) · `headline` below.
- **Framing:** a straight-on cross-section with the glass slab at y≈620. The room is warm butter light above, and the dealing floor is cool steel-blue light
  below, with the oxblood confined to one hot screen glow. The room occupies y 110→620, and the floor below runs to ~900. The butter band from ~900
  carries the copy.
- **Claim:** "7.21%: the **floor** under every loan" (7 words, tension "floor"). This is framing only, with no pass-through number claimed.
- **Motion:** `action`: "below the glass, screen light flickers and paper slips flutter on the dealing desks; above, the ceiling
  fan turns"; `still`: "the glass slab, the room's walls and furniture, the butter band and all type"; `loop`: `cycle`.
- **Negative:** no people's faces (small backs and hands only), no logos, no readable screen text, no clock or window light as the idea.
- **Why wild:** the abstract rate becomes a physical floor you can stand on. It is a photographic, non-drawn world unlike the last five posts.

**Studio's pick (`chosen`): a.** It is on the editor's art, and the last 10 picks were all a.

## coverTest draft (Sol copies into poster.json)
```json
{"claim": "India paid 7.21% for ten years. Who blinks next?", "tension": "blinks", "focal": "the dealer's eyes over the blade",
 "oneThing": "a standoff at the rate", "gap": "who blinked: lenders or the state?", "typePx": 128, "contrast": 15.1,
 "mode": "reimagine", "artMedium": "cel-shaded painted manga illustration", "route": "reimagine — editor art as Seedream i2i base",
 "base": "studio/editor-assets/evening-2026-12-11/cover-bm-20261128-191440-shots-28-evening-2026-12-11.jpg",
 "language": {"medium": "cel-shaded manga painting", "kept": "crop, glare to lens, horizontal blade, hard key, cel planes, dark void",
              "fresh": "bond dealer recast, ₹ guard, the state's eyes reflected in the blade"},
 "story": {"news": "new 10-year cleared at 7.21% vs ~7.22% demanded, amid a repo hike and sticky inflation",
           "shows": "a dealer and the state staring each other down over a blade", "mode": "metaphor",
           "why": "the auction was a standoff over one hundredth of a point"},
 "world": {"place": "a duel at eye level", "number": "7.21%", "props": "₹ guard, reflected eyes, auction digits in the void", "headline": "who blinks next"},
 "artwork": {"offered": 98, "looked": "20261128-191440-shots-28, 20261128-191440-shots-34, 20261128-191440-shots-31",
             "chose": "bm-20261128-191440-shots-28-evening-2026-12-11", "why": "a stare over a blade = who blinks first at 7.22%",
             "taste": {"from": ["20261128-191440-shots-24", "20261128-191440-shots-25"], "took": "for c: one object, hard light, big quiet ground"}},
 "lineage": "shots-28 reimagined: same hand, same crop, the duel given an opponent"}
```

---

## Downstream slides (Sol builds, one artist one series: if a is picked every art is the same cel-shaded manga hand; if c, the same photographic cutaway world)
Every art carries its slide's fact (`artFact`), and data art fills ≥ half the slide. No E030. Layouts rotate. No numbers inside the generated art (Sol typesets them).
1. **Cover**, as above.
2. **What happened** (layout `split-horizontal`, paper): art in the top half: (a) a close-up of the dealer's hand placing a bid slip on the blade's flat;
   (c) one auction screen through the glass. Steel "7.21% cut-off" vs ink "about 7.22% expected" set as two short rows, not a side-column numeral.
   ₹34,000 crore sold.
3. **Signature + follow** (step): the cover's dealer back in a new pose. He sheathes the blade halfway while still watching (a); or the
   room's owner kneels and taps the glass floor (c). Story line plus a subtle oxblood "Follow The Rupee Magazine" footer, no arrow.
4. **Explainer: coupon vs yield** (`annotated-object`, butter): (a) a scroll-like bond certificate in manga paint, hung from the
   guard; (c) the bond paper on the glass. Plain words: "the interest it promises" vs "the price the market made it pay";
   price down → yield up.
5. **The squeeze** (WILD slot, paper): three pressures as three weights pressing on the blade (a) / on the glass (c), labelled by Sol:
   repo 6.00% (after a 50 bp hike), CPI 6.09% with 6.30% polled, Fed 4.00–4.25%. Oxblood type.
6. **Why it reaches you** (`diagonal`, step, steel accent): the same pool of lenders feeds the state's ₹15.99 lakh crore this year and
   your long loans. (a) a line of rival dealers queued behind the duelist; (c) the floor extended under a row of homes. No bps pass-through claim.
7. **Closing statement** (`statement`, butter): the bond cleared, the squeeze stays; November CPI arrives 14 Dec. No CTA line.
8. **Solo follow** on butter paper. The follow line is written from this story (`engine/follow.py check`).
