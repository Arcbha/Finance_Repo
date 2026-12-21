# Cover strategy · premarket-2026-12-21 (poster-artist / colorist → Sol)

**Literal event (SLIDE-REVIEW § Market desk):** On Friday 18 Dec US shares rose for a third straight session, led by technology:
Nasdaq Composite +1.92% to 24,888.18 (Yahoo; wire +1.93% to 24,892.04, F07), S&P 500 +1.48%, Dow +1.24%. India's Friday was
quiet: Nifty 50 +0.27% to 25,728.55 (NSE-A + YAHOO). Brent settled $90.01 (+0.4%, F10); US PCE inflation is due Wed 23 Dec (F05, F10).
Date label (first line of the text column, 136 px block): **21 December · Open**. Brand: The Rupee Magazine.
Claim (fixed, both options): **The Nasdaq rose 1.92% for a third straight day.** (9 words; tension = **rose / third straight day**).
Dek (both, `data-sub`, body size): **"US shares extended their rally on Friday."** (carousel.json `dek`, unchanged).
Figures: 1.92% lives on the cover only; slide 3 rows carry S&P 500 and Dow, never Nasdaq again (one home per figure).
Palette: `color.json` (theme funrun-sky-ridge-lime, chosen_by colorist, seeds p0008 · p0015 · p0012; color_gate ✓ both folders;
palette_seeds check ✓). Shared by cover and every slide; no other colour anywhere.
**No leader face:** a market-wide pre-market roundup; Micron and Nike are US-listed and secondary; `leaders.py need` → "no listed
business in the story". carousel.json `leaderFace` stays empty.
Pop culture: none. Freshness: nothing resting (sameness brief). Avoided anyway: lava lamp + cobalt on grey (12-18), sea-blue signal
lamps and chip lens (12-17), crimson (12-16), cream paper (12-11), deep-teal printed wrestlers (12-09). No dawn, no sun disk, no clock.

## Artwork decision (coverTest.artwork)
- offered: 77 unused bookmark pictures (`schedule.py art auto 2026-12-21 --slot premarket`); taste sheet viewed (127 pictures).
- looked (closest 3): `20261207-172447-shots-12` (FunRun panel inside an "Imperfect Design Style" collage) · `20261130-173110-shots-06`
  (pixel "1UP") · `20261130-173110-shots-14` (retro cassette sleeves with stepped rainbow stripes).
- chose: **`20261207-172447-shots-12`** → art id `bm-20261207-172447-shots-12-premarket-2026-12-21` (`art choose` + `art use` done;
  file `studio/editor-assets/premarket-2026-12-21/cover-bm-20261207-172447-shots-12-premarket-2026-12-21.jpg`).
- why: a rally is literally a run; the panel's white imperfect doodle runner bounding up a real mountain photo along a neon marker
  trail turns "a third straight up day" into a runner cresting his third ridge — the number becomes a place. Mixed media (real photo +
  hand doodle + marker line) is fresh against the last five posts (printed illustration, lamp 3D, warm paper).
- taste: from [`20261207-172447-shots-12`, `20261130-173110-shots-14`]; took: the photo-plus-doodle mixed medium and the marker trail
  (a); the stepped stripe sleeve grammar for option c.
- 60/40: base picture taken (mode **reimagine**). Bookmark note: none.
- Reference crop for Sol: the FunRun panel only, at x 45–360, y 1268–1662 of the 1028×2000 screenshot (≈315×394). Crop, then
  `engine/upscale.py --scale 4` → `studio/posters/premarket-2026-12-21-cover/assets/funrun-ref-x4.png`. Its lettering ("FUNRUN with
  HOP", date, location, URL) is never carried over; Seedream letters nothing.
- lineage: Sol saves `studio/posters/premarket-2026-12-21-cover/lineage.jpg` (FunRun crop | finished cover).

## Option a · same-art (reimagine) — STUDIO PICK
`coverTest`: mode `reimagine`, artMedium `photo + hand doodle + marker line (mixed media)`, base = the Seedream plate built on the
upscaled crop, route "heavy copy improved and customised", `from: "story"`.
`language {medium: real landscape photograph with a flat chalk-white imperfect doodle figure and a flat neon marker stroke drawn
over it; kept: the doodle runner's wobbly hand line and big-footed leap, the marker trail zig-zagging up green slopes, clear sky;
fresh: three distinct ridges climbing left→right, the trail crossing all three with a small doodle tick on the crest of the first two,
the runner leaping off the third and highest crest}`.
`world {place: a real green mountain range under a clear midday sky; number: three up days = three ridges, each higher; props: the
marker trail, two doodle ticks on crests one and two; headline: in the sky}`.
`story {news: US shares rose a third straight day; shows: a runner leaping off the third rising ridge; mode: metaphor; why: a rally is
a run — anyone reads "third climb, still going" before the words}`.
Better-than-reference (named): the runner acts the number — mid-leap off the *third* crest with two ticked crests behind him; the
reference had one hill and no count.

**Seedream prompt (5.5, image-to-image on funrun-ref-x4.png, 1080×1350 / 4:5):** "Editorial poster plate. A real daylight
photograph of three green grassy mountain ridges rising left to right, each ridge higher than the last, the third and highest on the
right at about 60% of the frame height; clear pale sky above with two small soft clouds, no sun. Over the photo, a flat chalk-white
hand-drawn imperfect doodle figure with a wobbly outline, big rounded feet and loose arms, leaping off the crest of the third ridge
toward the upper right, mid-stride. A thick flat neon lime marker line drawn by hand zig-zags from a small hand-drawn star at the
bottom left up across the first ridge, the second ridge and to the runner's back foot; a small white doodle tick mark on the crests
of ridge one and ridge two. Same medium and hand as the reference: real photo, flat doodle, flat marker, slight film grain. No
text, no letters, no numbers, no logos, no signature."
Palette steer: sky #9CCBEA, ridges #3F6B3A / #23401F, doodle #FAFAF7, trail #D4F03C.
Placement (1080×1350): top 124 px empty sky. Text column left, x 72–700: date label y ≈150 (136 px block), claim y ≈290–640 at
≥ 120 px in ink, dek y ≈670–740. All text on still sky. Runner occupies x ≈620–1000, y ≈560–900 (right of and below the
claim, never under a word). Ridges y ≈780–1350; trail start star ≈ (140, 1180). Bottom 92 px: grass only, no text.
Crop: keep the whole runner incl. both feet and the trail's end; don't crop the third crest.
**Motion** (`poster.json motion`): `action` = "The white doodle runner cycles through his running stride in place on the crest — legs
and arms swing in a steady loop — while the hand-drawn outline and the neon trail line boil gently like a hand-redrawn animation, and
the grass on the slopes ripples in the wind." · `still` = "the sky, the clouds, the mountain shapes, the camera; the text zone" ·
`loop` = `cycle`. Not parallax: no layer drifts, no zoom, no sliding ground (V-07).

## Option c · wild — retro cassette sleeve, real photo
`beats`: the story as a physical object — a real studio photograph of an unbranded retro audio cassette, its sleeve printed with
three stepped stripes that rise left to right (third the highest), the tape visible through the window; the rally "on repeat for a
third play". Wild because it leaves the landscape for a photographed product with poster stripes, and the loop is the reels spinning.
Seedream prompt (5.5, text-to-image, taste from shots-14, no base): "Studio product photograph, straight-on, of one unbranded retro
audio cassette lying flat on a pale cloud-grey seamless, lower half of a 4:5 frame. Its label printed with three bold flat stripes
stepping upward left to right like stairs — mountain green, deep green, neon lime the tallest — on a chalk-white label. Clear window
showing both tape reels. Soft even daylight, one soft contact shadow, slight film grain. No text, no brand, no numbers, no logo."
Ground #EAF0F2, stripes #3F6B3A / #23401F / #D4F03C, label #FAFAF7. Placement: cassette y ≈760–1220, centred; text column top on the
flat ground. Motion: `action` = "both tape reels spin steadily inside the window and the tape between them runs" · `still` = "the
cassette shell, the label, the ground" · `loop` = `cycle`.

## Studio pick
**a** (on the editor's art; last 10 picks 10 a / 0 c). Unattended run: no options stop. Sol finishes a; c may be rendered to the
same floor as the alternate only if the pipeline asks for it.

## Slide 3 echo (coverEcho)
The runner returns in a fresh role: **he has crossed the ridges to the sea's edge and passes a white doodle baton across a narrow
strait to a smaller doodle figure waiting on the far shore** (Asia/India gets the backdrop next). Real photo: a green headland and
a calm strait under clear sky, the far shore lower and smaller. Lime marker trail ends at his feet. Ground for type: slide 3 is
`ridge_deep` #23401F as the text panel (split-vertical: art top ~58%, panel below); follow line in lime on that panel, on still ground.
`followCarrier`: the follow line hand-lettered style is NOT drawn — set in type on the panel; the far-shore figure looks toward it.

## Downstream slides — one artist, one series (real photo + chalk doodle + neon marker)
Every slide art: a real daylight landscape or object photograph, one flat chalk-white wobbly doodle, at most one neon lime marker
stroke; no text in the image; text zone is flat paper per color.json, never over the art.
- **2 · data (stack-top-left):** three real grassy hills of different heights photographed side by side, scaled to Nifty 50 / Nifty
  Bank / Nifty IT (+0.27 / +0.52 / +1.35, smallest left → tallest right); a lime marker line traces the tallest only; a white doodle
  flag on each top (Sol sets the labels in type). artFact: IT rose most. Art bottom 55%, rows top. Hill heights to scale of the %.
- **4 · rupee (stack-bottom):** a real ₹10 coin lying on a gravel mountain path, photographed close, one white doodle chalk line
  showing it rolled a short way downhill. artFact: one-week low. Art top 55%, text bottom on paper.
- **5 · wild oil (frame-in-frame, sky ground):** the doodle runner, smaller, carrying a real photographed amber jerrycan up a
  steep slope, the lime trail steeper here. artFact: Brent climbs, the cost carried by fuel buyers. Frame inset centre-top, text below.
- **6 · Micron and Nike (frame-in-frame):** a real memory stick and a real running shoe (unbranded) resting on a flat rock on the
  trail, a small white doodle droop line over each. artFact: both flagged China weakness. No logos.
- **7 · watch (corner-stack, paper2):** a real wooden trail signpost on a ridge under clear sky, blank boards (Sol types
  "Wednesday 23 Dec" on the board in house type), lime trail leading to it. Replaces the calendar.
- **8 · end (corner-stack):** the runner sitting on the third crest tying his shoelace, the next ridge rising behind him; editor's
  logo on the end card. Distinct from slide 3.
Crops: subjects never touch the 124 px header band; ≥ 72 px side margins for text; art and text in separate zones (SLIDE-GRAMMAR).

## Flags for the copy desk (no copy changed here)
- carousel.json `tensionWord` "UP" is not in the claim → set to "rose" (non-printed field; done).
- Cover `sub` "US technology shares led Friday's gains." paraphrases the dek → drop `sub` (SLIDE-REVIEW: delete a strapline that
  paraphrases the headline).
- Slide 2 dek "technology shares accounted for much of Friday's gains" is an attribution claim not in notes.md → desk to verify or soften.
- Slide 4 picture plan pointed at the liquidity squeeze, which is off screen → art now shows the rupee (above).
