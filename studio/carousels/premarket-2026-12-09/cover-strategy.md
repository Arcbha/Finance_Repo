# Cover + visual strategy · premarket-2026-12-09

**News in one line:** domestic institutions bought ₹14,879 crore net on 8 December while foreign institutions sold ₹10,230 crore net. The Nifty 50 closed flat (+0.05%) ahead of the Federal Reserve decision (12:30 a.m. IST, 10 December).
**Locked claim:** Indian funds absorbed the sell-off · **date label:** 9 December · Open · **sub:** ₹14,879 crore in net buying as foreign funds sold.
**Palette:** `color.json` (akhada-teal-sun-marigold, chosen as colorist, seeds p0011 · p0525 · p0001). Use token names only. **Role thread across the whole post:** **sun red D9473A = foreign selling**, **marigold ECA93B = domestic buying / the hold**, a flat level line = the flat close. Keep this mapping identical on every slide of both options.
**Studio pick:** `a` (editor art base; the last 10 cover picks are 8 a and 2 c). Both options are built to the same floor.

## Artwork decision (coverTest.artwork)
- offered: 106 unused bookmarks (art-offer.json). I looked at all three contact sheets.
- looked: `20261128-191440-shots-50` (two fighters clinched mid-strike, red sun, marigold petals, Indo-arch frame) · `20261128-191440-shots-21` (comic brawl, BOOM) · `20261207-172447-shots-28` (1-bit dither statue, freshness idea for springs).
- chose: **`20261128-191440-shots-50`**, reserved as `bm-20261128-191440-shots-50-premarket-2026-12-09`.
  - source: `bookmarks/20261128-191440-shots-50/01.jpg` (506×396, small)
  - shelf copy: `studio/artwork/bm-20261128-191440-shots-50-premarket-2026-12-09/art.jpg`
  - editor-assets copy: `studio/editor-assets/premarket-2026-12-09/cover-bm-20261128-191440-shots-50-premarket-2026-12-09.jpg`
- why: the story is a bout. One side charged and the other absorbed it without giving ground. The picture already has the Indian arch, the red disc and marigold petals, so it becomes a kushti akhada with little change.
- editor note ("Who hit your portfolio so bad / too many punches; KO"): **bent**. We keep the blow, but this time the defender absorbs it. Nobody is knocked out.
- taste: from [`20261128-191440-shots-50`, `20261207-172447-shots-28`]. took: the ink-comic cel shading, the arch frame and the petal confetti for a. For c, took the hard-edged industrial monochrome steel, here as a real photograph.
- 60/40: option a takes a picture as its base. Option c is our own, with its taste named above.

### Pre-step for Sol (no generation needed)
`python3 engine/upscale.py studio/editor-assets/premarket-2026-12-09/cover-bm-…jpg --scale 4` → `-x4.png`. Remove the UFC shorts logos, the glove brand marks and any signature in a `-clean` copy. That copy is the **style/composition reference** for every option-a Seedream call. The two fighters in it look like real athletes. **Do not carry their faces.** The reimagine recasts both men as new, generic pehlwans.

---

## Option a · same-art · "Holding the charge" (reimagine)
**Route:** reimagine, `coverTest.mode: "reimagine"`, `artMedium: "hand-inked comic poster illustration"`, `base`: the cleaned ×4 bookmark.
`language`: kept = ink line weight, two-tone cel shading, arch frame with leaf ornaments, red disc behind the bodies, scattered marigold petals, paper grain. fresh = a kushti bout in a mud akhada instead of an MMA cage strike. One wrestler drives a full shoulder-charge, and the other has absorbed it with his heels dug into the mud. Different men, plus a crowd-less pit and turned-up earth. The UFC world is gone.
**Ceiling, named:** a sharper acting of the number. The reference is two men trading blows (a fight). Ours shows one man taking the whole force and not moving (an absorb). The data is in the pose.

**Picture (1080×1350):**
- Arch frame (teal 2F6B63 with ink leaf ornaments) runs down both edges to y 1350.
- Inside the arch, the sky is flat **deep teal 173F3A** from y 0 to about y 700, softening to teal 2F6B63 near the bodies. No gradient glow.
- Red disc (sun red D9473A), Ø 380, centre x 790 · y 520. It sits behind the heads, right of the claim, and never behind type.
- The two wrestlers fill y 640–1258, x 90–1000. The **charger** comes from the right in a sun-red langot, shoulder buried in the defender's chest, back leg extended. The **defender** is on the left in a marigold langot, square-on, knees bent, both heels sunk in mud ochre earth with a little ridge of pushed-up mud behind them. His arms wrap the charger's back, face set and calm. Mud-ochre akhada floor from y 1150 down.
- Marigold petals sit **only around the legs and the floor (y 980–1258)**. None go in the upper half.
- Negative space for copy: the whole upper-left quadrant (x 54–640, y 110–640) is plain deep-teal sky.

**Type (Tanker display, Inter body):**
- Top 110 px empty (wordmark). Bottom 92 px empty (Swipe →).
- Date label `9 December · Open`: Inter 600 30 px, mist CFE3DA, x 72, cap top y 140.
- Claim (data-hero): `Indian funds / absorbed / the sell-off.` in Tanker 132 px, cream F3E7C9, leading 0.92. Three lines, x 72, cap top y 196, last baseline ≤ y 590, max width 600 (`PK.fitWidth` on the longest line). Contrast 9.45:1.
- Sub: `₹14,879 crore in net buying as foreign funds sold.` in Inter 500 34 px, mist CFE3DA, two lines, x 72, top y 622, width ≤ 560. It must end above the charger's head line (≈ y 690). Pass `data-cite` F1.
- 12 words in 3 groups.

**Seedream 5.5 prompt (a, image-to-image on the cleaned ×4 bookmark, 1080×1350, no text):**
> Hand-inked comic poster illustration in exactly the style of the reference: bold uneven black-teal ink lines, flat two-tone cel shading, fine paper grain, ornamental arch frame with leaf ornaments down both edges, a large flat red disc behind the figures. New scene: two Indian kushti wrestlers in a mud akhada, low camera, full figures in the lower half of the frame. The wrestler on the right charges in from the right in a sun-red langot, his shoulder buried in the other man's chest, his back leg stretched long. The wrestler on the left wears a marigold langot, stands square, knees bent, both heels dug into the mud with a ridge of earth pushed up behind them, arms wrapped around the charger's back, face calm and set. He has absorbed the hit and has not moved. Marigold petals lie scattered on the mud and float low around their legs only. The upper half is plain flat deep teal sky inside the arch, completely empty. The red disc sits upper right, behind their heads. Palette: deep teal 173F3A sky, teal 2F6B63 arch, mud ochre B8875A earth, sun red D9473A only on the charger's langot and the disc, marigold ECA93B only on the defender's langot and the petals, natural brown skin, cream F3E7C9 highlights. New faces, not the reference's people. No gloves, no logos, no lettering, no signature, no watermark, no crowd, no sunrise glow, no purple.

**Motion (poster.json `motion`):**
- action: "The charger drives his shoulder in and the defender's bent legs flex and slide back a hand's width in the mud, pushing a small ridge of earth, then both men press back to the exact starting pose. The marigold petals around their legs flutter in place."
- still: "The deep teal sky, the red disc, the arch frame and the akhada floor beyond their feet."
- loop: `pingpong`. Period about 2.6 s. Motion covers the whole pair of bodies (y 640–1258), all of it below and right of the type.

**coverTest (a):** claim as locked · tension "absorbed" · focal: the defender's dug-in heels and locked arms · oneThing: one man takes the whole charge and does not move · gap: can he hold when the Federal Reserve speaks at 12:30 a.m.? · typePx 132 · contrast 9.45 · style "ink-comic kushti poster" · story {news: domestic institutions bought more than foreign institutions sold on a flat Nifty, shows: a kushti defender absorbing a charge without giving ground, mode: metaphor, why: the flows were a push and a hold; the flat close is the man not moving} · world {place: a mud akhada inside an Indian arch, number: ₹14,879 cr hold against ₹10,230 cr push (marigold vs sun red), props: the red disc as the pressure, pushed-up mud as the strain, headline: Indian funds absorbed the sell-off} · lineage: bookmark | cover side by side → `studio/posters/premarket-2026-12-09-cover/lineage.jpg` (Sol saves after render) · inspiration [{ref: 20261128-191440-shots-50, took: ink line, arch, red disc, petals, ours: kushti absorb, new men, the pose carries the data}].

### Option a · slides 2–8 (one artist: every art is new by the same ink-comic hand, same paper grain, same line weight; the defender and the charger are the recurring cast)
| Slide | Layout | Ground | Medium + art brief (Seedream 5.0 Flash, no text) | Placement | Thread / artFact |
|---|---|---|---|---|---|
| 2 Lock-in · Tuesday's flows | split-left-art | cream F3E7C9 | **Data art:** two akhada clay pillars drawn in the same ink. The left is wrapped in marigold cloth, the right in sun red, with heights to scale (14,879 : 10,230, left 1.45× right). The defender leans on the marigold pillar. | art x 0–520, y 150–1180 (≥ half). Rows right x 560–1008: labels Inter 28 px teal, figures **Inter 600 44 px ink, equal size**. Rows: Indian institutions / Foreign institutions (labels in marigold-on-ink chip / red_text), then GIFT Nifty, Nifty 50 close, Dow, Nasdaq, Brent, Rupee at a 24 px rhythm. No giant numeral (E030 resting). | pillar heights = F1, both figures labelled the same size |
| 3 Fed · signature-follow | full-bleed art, copy top | deep teal 173F3A | **Cover echo, new pose:** the defender sits on the akhada's low edge wall in a flat deep-teal interior with no sky glow. He is towelling his shoulders and looking up at a big round wall clock over the arch, hands at 12:30. The charger's sun-red langot hangs on a peg (he is off stage). | heading + body cream x 72–700, y 150–620; clock upper right. Follow footer (the post's own line, not "Follow XX for…") marigold 30 px semibold, y ≤ 1180, over still wall. | clock at 12:30 = F7; marigold/red cast continues |
| 4 Veritas IPO | document split | mist CFE3DA | Ink still life: a wooden bench with a ledger opened flat, split by a twisted wrestling rope across the spread. Left page: a neat stack of coins sliding into a small tin cash box marked with a shop-awning doodle (small-business lending). Right page: share certificates handed out of frame. | art fills y 520–1180 full width. Heading y 150, price band ₹333–351 Inter 600 44 px ink, ₹900 crore label gain. | split = F11 (fresh money vs sale); rope = cover's akhada |
| 5 Canada · wild | full-bleed | ink 10201E | **Wild, the only near-black slide.** Overhead ink map-painting: a single long road made of poured red lentils and yellow peas (marigold) runs from a snowy field top-left down to an Indian port bottom-right. At the port, bolts of cloth and a pair of leather sandals sit on the dock in sun-red ink. | copy cream x 72–620, y 150–520 on the empty dark corner; road crosses the lower two-thirds. | pulses route = F13; marigold carries over as the "domestic" colour |
| 6 Four stocks | 2×2 comic grid | cream | Four ink panels by the same hand: a transmission tower crossarm with a new ground wire being strung (Power Grid). Dense Dharavi tin rooftops under a new frame of steel (HUDCO). A Telangana site with one crane and a cleared plot (Godrej Properties). A motor-oil can on a scale with a small coin taken off one pan (Castrol dividend deduction). | panels 2×2, x 72–1008, y 300–1060, captions Inter 32 px ink under each, 24 px rhythm; Castrol line red_text. | each panel carries its own figure |
| 7 Timeline | horizontal rope | mud ochre B8875A | The akhada boundary rope runs across the slide in ink, with three cloth tags knotted onto it at intervals (marigold, teal, sun red). The defender's hand grips the rope at the right end. | times typeset by Sol on cream plates over the tags: 10:00 a.m. · 8:15 p.m. · 12:30 a.m.; closing line ink on a cream plate y 980–1120. | sun-red tag = the Fed, the push still to come |
| 8 Follow | textured field | deep teal | A close crop of the painted arch wall: lime-wash flaking over teal, a few marigold petals stuck in the mortar, ink leaf ornament along one edge. No figures. | brand line cream Tanker 96 px centred y 520–760, follow call marigold Inter 600 40 px below. | the wall as the brand sign |

---

## Option c · wild · "The springs took the load" (new, own)
**Route:** new (our own picture, documentary photograph). `coverTest.mode` not applicable. `coverTest.route: "own"` + taste named above. `from: "story"`.
**Idea:** an Indian goods truck stacked high with sun-red crates (the ₹10,230 crore of selling). The weight goes into the rear leaf-spring pack, whose curved steel leaves are pressed almost flat. The bed above stays dead level: that is the Nifty's flat close. The springs are domestic money, absorbing the shock.
**Beats the references by:** making the number physical with zero metaphor gymnastics. Load, spring, level bed. It is a real photograph of an object every Indian reader has seen, not an illustration.

**Picture (1080×1350), photograph, 35 mm, camera at axle height, rear three-quarter:**
- The left two-thirds is the truck's **side panel, painted flat deep teal 173F3A** with a marigold scalloped border along the top rail (no lettering). It spans x 0–720, y 110–720 and is still.
- Top right (x 640–1080, y 60–640): sun-red wooden crates stacked high above the side rail, roped down, against a cream lime-wash wall.
- Lower band (y 760–1258): the chassis underside. The rear wheel (worn tyre, mud) sits at x 560–1000. The **leaf-spring pack** is in sharp focus (x 300–900, y 820–1000): 8–10 steel leaves, painted marigold years ago and worn to bare steel at the edges, pressed nearly flat, with U-bolts and shackles. A thin wisp of exhaust under the chassis at left.
- Mud-ochre dirt road below (y 1180–1350).
- Negative space for copy: the teal panel.

**Type (League Gothic display, Inter body):**
- Date label: Inter 600 30 px mist, x 72, cap top y 140.
- Claim (data-hero): League Gothic 150 px, cream, leading 0.9. `Indian funds / absorbed / the sell-off.`, x 72, cap top y 190, width ≤ 560, last baseline ≤ y 600. Contrast 9.45:1 on the 173F3A panel.
- Sub: Inter 500 34 px mist, two lines, x 72, top y 630, ending ≤ y 720, still on the panel.

**Seedream 5.5 prompt (c, text-to-image, 1080×1350, no text):**
> Documentary photograph, 35 mm lens, camera at axle height, rear three-quarter view of an old Indian goods truck parked on a dirt road in flat overcast daylight. The left two-thirds of the frame is the truck's flat side panel, painted smooth deep teal 173F3A, with a hand-painted marigold ECA93B scalloped border along the top rail. The panel is plain and empty, without lettering. In the top right, wooden crates painted sun red D9473A are stacked high above the side rail and tied down with rope, against a cream F3E7C9 lime-washed wall. In the lower third, in sharp focus, the rear leaf-spring suspension: a pack of curved steel leaves, old marigold paint worn to bare steel at the edges, pressed almost flat under the weight, with U-bolts and shackles, grease and road dust, next to a worn muddy tyre. A thin wisp of exhaust smoke under the chassis. The truck bed is perfectly level. Mud ochre B8875A road. Real paint chips, rust, texture. No lettering, no number plate, no brand names, no people, no sunrise glow, no purple, no blue cast.

**Motion (poster.json `motion`):**
- action: "The engine idles: the leaf-spring pack and axle shiver and flex a few millimetres in a steady rhythm, the shackles rock, and a thin wisp of exhaust curls and thins under the chassis."
- still: "The level truck bed, the teal side panel, the red crates, the wall and the road."
- loop: `cycle`, period about 1.6 s. The motion covers the whole chassis band (y 760–1200), with no type in it.

**coverTest (c):** claim as locked · tension "absorbed" · focal: the flattened spring pack under the level bed · oneThing: the weight went into the springs, the bed stayed level · gap: how much more load arrives after the Fed decision? · typePx 150 · contrast 9.45 · style "documentary truck photograph" · story {news: as above, shows: a loaded truck whose springs take the weight while the bed stays level, mode: metaphor, why: selling = load, domestic buying = springs, flat Nifty = level bed} · world {place: an Indian dirt road beside a lime-washed wall, number: the red load (foreign selling) vs the springs (domestic buying) holding a level bed (Nifty +0.05%), props: red crates, flattened leaves, exhaust, headline: Indian funds absorbed the sell-off}.

### Option c · slides 2–8 (one photographic series: same 35 mm lens, same overcast light, same truck and its paint; no illustration)
| Slide | Layout | Ground | Medium + art brief (Seedream 5.0 Flash, photo, no text) | Placement | Thread / artFact |
|---|---|---|---|---|---|
| 2 Lock-in | split-left-art | cream | **Data art photo:** two stacks of wooden crates side by side on the dirt road against the lime-wash wall, heights to scale (marigold crates 1.45× the sun-red crates). | art x 0–520, y 150–1180. Rows right as in a, equal 44 px figures. | stack heights = F1 |
| 3 Fed · signature-follow | full-bleed, copy top | deep teal | **Cover echo, new pose:** the same truck from the cab. In flat daylight through the windscreen, a round analogue dashboard clock in sharp focus reads 12:30, with a marigold-painted dashboard. | copy cream x 72–640, y 150–600 over the dark cab roof lining; follow footer marigold ≤ y 1180. | clock 12:30 = F7 |
| 4 Veritas IPO | document split | mist | Overhead photo of a steel truck-bed floor with an offer booklet lying open. One side: neat coin rolls going into a small tin cash box. The other side: loose share slips held down by a spanner. | art y 520–1180, figures as in a. | split = F11 |
| 5 Canada · wild | full-bleed | ink | **Wild:** macro photo, overhead, on black steel. A stream of red lentils and a stream of yellow peas pour from two torn sacks and run together into one road-like trail toward a folded bolt of cloth and a leather sandal. | copy cream top-left on empty steel. | pulses = F13 |
| 6 Four stocks | 2×2 photo grid | cream | Four same-lens photos: a transmission-tower crossarm with a fresh ground wire. Dharavi tin rooftops with new steel. A Telangana site with a crane. A motor-oil drum with a coin on its lid. | as in a | each panel its figure |
| 7 Timeline | road receding | mud ochre | Three Indian roadside milestones (white, marigold-painted tops) receding along the dirt road, with the truck's tailboard edge in the foreground. Stones blank. | Sol typesets 10:00 a.m. / 8:15 p.m. / 12:30 a.m. on cream plates over the blank stone faces; closing line on a cream plate. | road = the day ahead |
| 8 Follow | textured field | deep teal | Close photo of the truck's painted tailboard: deep teal with marigold border flourishes, chipped paint, a hanging black tassel. The centre panel is blank where "Horn OK Please" would go. | brand line typeset in that centre panel, cream League Gothic 110 px; follow call marigold below. | the tailboard as the sign |

---

## Rules for Sol in both options
- Every new raster: Seedream 5.5 for the cover and slide 2, Seedream 5.0 Flash from slide 3 (engine/prompts/seedream-art.md). Prompts above carry no text. All words are typeset.
- Type boxes sit on still ground only (the sky/panel, never the bodies or springs).
- Inspect every generated image for signatures or watermarks and clean them (E-056). Check option a faces are new, not the bookmark's athletes.
- Freshness: no giant numeral beside the slide-2 headline (E030), no dark/light alternation into a flat follow card (E218). Slide 8 is a textured image field, not a flat card. No fuel station, no coupé (yesterday).
- Slide 5's Canada story is the desk-reviewed copy. Keep it as written; sector benefits stay conditional.
