# Cover + visual strategy · premarket-2026-12-10

**News in one line:** the Fed raised 25 bps to 4.00–4.25%, unanimously and fully priced in. Asia rallied on the softer tone (Kospi +3.5%) while Wall Street closed flat. The Nifty 50 closed at 25,963.35, 36.65 points under 26,000, and US November inflation lands at 7 pm IST.
**Claim (both options):** `The Fed hiked. Asia bought anyway.` (7 words, tension word "anyway", no short forms) · **date label:** `10 December · Open` · **sub:** `Nifty 50 closed 36.65 points under 26,000.` (facts F5/F6, `data-cite`).
**Palette:** `color.json` (porcelain-oxblood-jade, chosen by colorist, seeds p0458 · p0019 · p0025). Use token names only. **One ground for all 8 slides: porcelain F3E3E0.** No dark/light alternation (E218 rests), and the follow slide stays quiet.
**Role thread on every slide of both options:** **oxblood 8E1537 = the Fed / the hike / the next bill (2027, 7 pm)**. It lies level and still. **jade 1F6F55 (deep jade 17463B in small type) = Asia's buying and rises.** It climbs. **apricot F2A65A = crude only** (art spot, never type on porcelain).
**Studio pick:** `a`. It sits on the editor's art, and the last 10 picks were all `a` except one editor re-pick of `c`. Both options are built to the same floor.
**Resting / barred:** dawn, dusk, sun disc, clock or dial faces (E003/E007), headline top-left over art at the foot (E122), giant numeral in a side column (E030), dark/light alternation (E218), one staged prop repeated on every slide, a styled follow slide, red-white-blue, navy wash (V-04), SVG figures (V-06), parallax (V-07).

## Artwork decision (coverTest.artwork)
- offered: 103 unused bookmarks (`art-offer.json`). I looked at the taste sheet and the notes on all of them.
- looked: `20261128-191440-shots-24` (3D white Capitol dome in front of extruded red-white-blue bevelled ribbons; editor note: "Something related to US news item like Fed or something or Congress hearing") · `20261130-173110-shots-19` ("Things not making sense to you") · `20261207-172447-shots-28` (1-bit statue).
- chose: **`20261128-191440-shots-24`**, reserved as `bm-20261128-191440-shots-24-premarket-2026-12-10`.
  - source: `bookmarks/20261128-191440-shots-24/01.jpg` (508×388, small)
  - editor-assets copy: `studio/editor-assets/premarket-2026-12-10/cover-bm-20261128-191440-shots-24-premarket-2026-12-10.jpg`
- why: today is a US central-bank story, and the editor saved this picture for exactly that. The motionless marble dome against moving ribbons already sets up the contrast in the story: Washington moved as planned and the money moved somewhere else.
- editor note: **taken.** It goes on the Fed story. Bent in one way: the Capitol (Congress) becomes a generic white marble rotunda, so we never label Congress as the Fed.
- taste: from [`20261128-191440-shots-24`, `20261207-172447-shots-28`]. took: for a, the glossy 3D marble and extruded bevelled ribbons. For c, the monochrome hard-edged object treatment, here as a real photograph of painted steel.
- 60/40: option a takes the picture as its base. Option c is our own, with its taste named above.

### Pre-step for Sol (no generation)
`python3 engine/upscale.py studio/editor-assets/premarket-2026-12-10/cover-bm-…jpg --scale 4` → `-x4.png`. Make a `-clean` copy with these removed: the "NAVDESENSITY" logo, the "US MIDTERM ELECTION 2026" line and the flag. Use that copy as the **composition/style reference** for every option-a Seedream call (`artworkReference`).

---

## Option a · same-art · "Level dome, climbing ribbons" (reimagine)
**Route:** reimagine. `coverTest.mode: "reimagine"`, `artMedium: "glossy 3D CG render"`, `base`: the cleaned ×4 bookmark.
`language`:
- kept: the 3D render finish, white marble with soft veining, a low camera looking up at a dome placed low in the centre, extruded bevelled ribbon bands fanning out behind it, crisp ambient occlusion and deep gaps between the bands.
- fresh: a generic neoclassical rotunda (no Capitol details, no flag). The ribbons are recoloured and now **tell the data**. **One oxblood ribbon runs dead level** behind the dome at its drum, the hike, flat because it was priced in. **Four jade ribbons sweep up and to the right past it**, Asia's buying, the steepest one the Kospi. Apricot appears only as edge highlights.

**Ceiling, named:** the reference's ribbons are decoration. Ours act the number: one band stays level while the others climb.

**Picture (1080×1350, no text):**
- Calm porcelain F3E3E0 backdrop from y 0 to about y 600 across the left two-thirds (x 0–700). No ribbons there. This is the type field.
- Dome: x 250–890, y 640–1258, low camera, lantern top at about y 640. Its drum sits on a marble base that runs off the bottom edge.
- Level oxblood ribbon: horizontal, y 760–830, x 0–1080, passing behind the dome's drum. It is still.
- Jade ribbons (deep jade 17463B to jade 1F6F55, bevel highlights in apricot): they come out from behind the dome at y 700–1000 and sweep up to the top-right corner (x 700–1080, y 60–700). The steepest one reaches y 80. Gaps between ribbons are oxblood-ink 3A0B1C shadows, never black.
- Bottom-right (x 860–1080, y 1240–1350) is calm marble base, no ribbon edge, so "Swipe →" sits straight on it.

**Type (display: a wide grotesk, e.g. Archivo Expanded or Unbounded 700. Check the registry and rotate away from Tanker and League Gothic. Body Inter):**
- Top 110 px empty, bottom 92 px empty.
- Date `10 December · Open`: Inter 600 30 px, rose_taupe, x 72, cap top y 140.
- Claim (data-hero): `The Fed hiked. / Asia bought / anyway.` ink 3A0B1C, ≥ 124 px, three lines, x 72, cap top y 196, last baseline ≤ y 560, width ≤ 620. "anyway." is set in oxblood 8E1537 (one word, 7.3:1). Contrast is 13.6 on porcelain.
- Sub: Inter 500 34 px, ink, x 72, top y 590, width ≤ 560, ending above the oxblood ribbon (y 740).
- Every word sits over still porcelain, away from the jade ribbons.

**Seedream 5.5 prompt (a, image-to-image on the cleaned ×4 bookmark, 1080×1350, no text):**
> Glossy 3D CG render in exactly the style of the reference: white marble rotunda dome with soft grey veining, low camera looking up, dome placed low in the centre of the frame, crisp ambient occlusion. Behind it, extruded bevelled lacquer ribbons like the reference, recoloured. One oxblood 8E1537 ribbon runs perfectly level and horizontal behind the dome's drum, from edge to edge. Four jade ribbons, deep jade 17463B shading to jade 1F6F55 with thin apricot F2A65A highlights on their bevels, emerge from behind the dome and sweep steeply up to the top-right corner, the highest almost touching the top edge. The shadow gaps between the ribbons are dark oxblood 3A0B1C, never black. The whole upper-left two-thirds is an empty seamless porcelain-rose F3E3E0 backdrop with no ribbons. A generic neoclassical dome with a columned drum and a small lantern, not the US Capitol. No flag, no statue. Soft even studio daylight, faint grain. No red-white-blue, no navy, no purple, no sunrise glow, no lettering, no logos, no watermark.

**Motion (poster.json `motion`):**
- action: "The four jade ribbons ripple slowly along their length like lacquered banners in a steady wind, each wave travelling up toward the top-right corner, and return to the exact starting shape."
- still: "The marble dome, the level oxblood ribbon, the porcelain backdrop and the marble base."
- loop: `cycle`. Period about 3 s. The motion covers the whole jade ribbon mass, about 30% of the frame, all of it right of and below the type.

**coverTest (a):** claim as locked · tension "anyway" · focal: the level oxblood ribbon against the climbing jade · oneThing: the hike stayed level while Asia's money climbed · gap: so why is India still 36.65 points short of 26,000? · typePx ≥ 124 · contrast 13.6 · style "3D marble + ribbon render" · story {news: a priced-in Fed hike, Asia rallied, India short of 26,000, shows: a still marble dome with one level band while the jade bands climb, mode: metaphor, why: the hike moved nothing (level), the tone moved Asia (climb)} · world {place: a marble rotunda on a porcelain stage, number: 25 bps as the level band, Asia's gains as the climbing bands, props: dome = Washington, headline: claim} · lineage: `studio/posters/premarket-2026-12-10-cover/lineage.jpg` (Sol, after render) · inspiration [{ref: 20261128-191440-shots-24, took: marble dome, low camera, extruded ribbons, 3D finish, ours: data-carrying ribbons, generic rotunda, porcelain stage, new palette}].

### Option a · slides 2–8 (one artist: every art is a new glossy 3D render on the same porcelain stage, with the same marble, lacquer and light)
| Slide | Layout | Art brief (Seedream: slide 2 at 5.5, slides 3–8 at 5.0 Flash, no text) | Placement / negative space | artFact |
|---|---|---|---|---|
| 2 The set-up | art-bottom data band | Four jade lacquer columns on a marble plinth, extruded to scale (Kospi 3.5 : Taiwan 2.4 : Nikkei 1.8 : Asia-Pacific 1.0), beside one flat oxblood marble slab lying at zero height (Wall Street flat). Three-quarter view on porcelain. | Art fills x 0–1080, y 600–1258 (≥ half). Rows above (y 150–560): Nifty 25,963.35 · 36.65 under 26,000 (oxblood) · Sensex 84,512.45 · S&P 7,258.07 · Nasdaq 24,063.38 · Dow 50,735.17 · rupee 92.54 · Brent about $90 · US 10-year 4.92%. Figures Inter 600, all the same size, no giant numeral. Sol labels the columns. | column heights = F3, the flat slab = F4 |
| 3 The 2027 bill · signature-follow | full-bleed art, copy top | **Cover echo, new pose:** the same marble dome seen from high above at three-quarter. Beside it, two new oxblood marble steps are being raised on a slim scaffold, each step one band higher than the level ribbon, unfinished and still in their crates. Jade ribbons quiet in the distance. | Copy x 72–720, y 150–600 over porcelain. Follow footer, the post's own line (`follow.py check`), oxblood 30 px semibold, y ≤ 1180, over still marble. | two steps = +50 bps pencilled in for 2027 (F2) |
| 4 Tata Sons and the RBI | split-left-art | A sealed oxblood lacquer envelope standing in the slot of a white marble letter box set into a marble wall. A small marble block beside it carries a blank face for the date. | Art x 0–560, y 300–1200. Copy right x 600–1008. Sol typesets `11 December` in oxblood on the block. | the deadline = F12; never "will list" |
| 5 Hormuz · wild | full-bleed, form change | Overhead 3D render: two tall marble cliffs leave a narrow channel. Through it flows one thick apricot lacquer ribbon (crude), pinched at the gap, with a small marble tanker in the narrows. Porcelain sea. | Copy x 72–600, y 150–480 on calm porcelain. The ribbon crosses the lower two-thirds. | the pinch = Hormuz keeps a floor under crude (F9, F16); "about $90" typeset |
| 6 Stocks in focus | 2×2 objects | Four marble plinths in one row of light. A stack of white share tiles with one slab sliced away (Mphasis block, 5.3% below close). A steel ingot with a 3% sliver lifted (SAIL offer for sale). A lump of coal on a letter tray (Coal India's letter of award). A glazed power-line insulator (Power Grid). | Panels x 72–1008, y 300–1080. Captions Inter 32 px ink under each, 24 px rhythm. | each object carries its own figure (F13–F15) |
| 7 What to watch | three steps | Three marble steps rise left to right on porcelain. The first two are white marble at equal height, and the third is taller and oxblood. | Times typeset on each riser: 7.30 am · 9:15 am · 7 pm. Closing line ink, y 980–1120, over plain porcelain. | the tallest step = 7 pm US inflation |
| 8 Follow | quiet | A close crop of veined white marble with one thin jade ribbon edge entering from the right. No dome, no figures. | Brand line ink centred y 520–760. Follow call oxblood Inter 600 40 px. | — |

---

## Option c · wild · "The waterline" (new, own, from the story)
**Route:** new, a documentary photograph. `coverTest.route: "own"` with the taste named above, `from: "story"`.
**Idea:** a ship's bow at sea level. Its painted draft marks become the index. Asia's buying is the tide that rose overnight. The Nifty's waterline laps one hand below the painted **26,000** mark: 36.65 points to go. The ship also carries the day's second story, Hormuz and crude near $90.
**Beats the references by:** making the number physical with no metaphor gymnastics. A ceiling turns into a mark painted on steel, with the water just under it.

**Picture (1080×1350, photograph, 50 mm, camera just above the water, bow in three-quarter view):**
- Hull: the bow fills x 120–1080, y 110–1258. Above the waterline it is painted **deep jade 17463B** with rust streaks, rivets and salt. Below the waterline is the **oxblood 8E1537 antifouling band**, visible through the water.
- Draft marks: a column of white painted bars climbs the bow at x 640–760. **Sol typesets the numerals in white stencil**. Only `26,000` is set large, at about y 800–870, just above the water.
- Water: real grey-green sea with lace foam, its line at about y 920, filling y 900–1350.
- Sky: a narrow strip of flat overcast pale sky, close to porcelain, top-left (x 0–300, y 0–700). No sun, no glow.
- Type field: the flat jade hull plate, upper left (x 72–640, y 140–620), with no rivet rows across it.

**Type (display: a condensed stencil-adjacent grotesk, e.g. Big Shoulders Stencil or Oswald 700; registry check; body Inter):**
- Date: Inter 600 30 px, blush E8C9C4, x 72, cap top y 140.
- Claim (data-hero): marble FBF7F4 on deep jade (10:1), ≥ 128 px, three lines, x 72, cap top y 196, last baseline ≤ y 560. "anyway." in apricot (5.3:1, ≥ 96 px).
- Sub: Inter 500 34 px, porcelain, x 72, top y 590, width ≤ 520.
- The `26,000` stencil and its bar are type, still, at least 50 px above the highest wave crest.

**Seedream 5.5 prompt (c, text-to-image, 1080×1350, no text):**
> Documentary photograph, 50 mm lens just above the waterline, flat overcast daylight: the bow of a large cargo tanker in three-quarter view filling most of the frame. Above the waterline the steel hull is painted deep jade green 17463B, with rust streaks, rivet seams and dried salt. Below the waterline is a red-oxide oxblood 8E1537 antifouling band, glimpsed through the water. A vertical column of short white painted draft bars climbs the bow right of centre, with no numerals. Grey-green sea with white lace foam lapping the hull, the waterline in the lower third. A narrow strip of pale overcast sky at the top left. The upper-left hull is a broad clean flat painted plate, empty. The bottom-right water is calm and in the bow's shadow. No lettering, no numerals, no ship name, no flag, no people, no sun, no sunrise glow, no purple, no blue glow, no watermark.

**Motion (poster.json `motion`):**
- action: "The sea swells and laps against the bow, the waterline rising toward the painted 26,000 mark and sinking back, foam lace sliding up and down the oxblood band in a steady rhythm."
- still: "The hull, the painted draft bars, the 26,000 mark and the sky."
- loop: `cycle`. One swell about 2.8 s. The water band is about 30% of the frame. The crest peaks at least 50 px below the 26,000 mark, and all type sits on the still hull.

**coverTest (c):** claim as locked · tension "anyway" · focal: the waterline one hand under the painted 26,000 · oneThing: the tide rose, but not to the mark · gap: what lifts the last 36.65 points, and what drowns it at 7 pm? · typePx ≥ 128 · contrast 10 · style "documentary hull photograph" · story {news: as a, shows: a ship's draft marks with the water just under 26,000, mode: metaphor + literal (the tanker is the crude story), why: the level is a physical line and the gap is visible} · world {place: a tanker bow at sea, number: 26,000 as a draft mark with the water 36.65 under it, props: oxblood antifouling = the Fed's rate, the tanker = Hormuz crude, headline: claim}.

### Option c · slides 2–8 (one artist: documentary photographs, 50 mm, flat overcast daylight, real paint and salt; the same ship returns)
| Slide | Layout | Art brief (Seedream: slide 2 at 5.5, slides 3–8 at 5.0 Flash, no text) | Placement / negative space | artFact |
|---|---|---|---|---|
| 2 The set-up | art-bottom data band | Photograph of a quay: four stacks of jade-painted shipping containers, heights to scale (Kospi 3.5 : Taiwan 2.4 : Nikkei 1.8 : Asia-Pacific 1.0), beside one oxblood container lying flat on the ground (Wall Street flat). Overcast sky close to porcelain. | Art y 600–1258. Rows y 150–560 as in a, figures the same size. | stack heights = F3, the flat container = F4 |
| 3 The 2027 bill · signature-follow | full-bleed art, copy top | **Cover echo, new pose:** the same jade hull, side view. A dock worker on a hanging painter's cradle paints two new white draft bars above the existing marks. Fresh white paint, a roller, a drip. | Copy y 150–600 on a still hull plate. Follow footer apricot 30 px semibold on deep jade, over still hull. | two new marks = +50 bps pencilled in for 2027 (F2) |
| 4 Tata Sons and the RBI | split-left-art | Still-life photograph on a porcelain table: a sealed envelope with an oxblood wax seal beside a blank-faced desk calendar block. | Art x 0–560. Sol typesets `11 December` on the block. | F12 |
| 5 Hormuz · wild | full-bleed, form change | Aerial photograph straight down on a narrow strait: a line of tankers in single file through the gap, their wakes as apricot-lit lines on grey-green water, two dark headlands. | Copy on a calm headland area, x 72–600, y 150–480. | the queue = the floor under crude; "about $90" typeset |
| 6 Stocks in focus | 2×2 objects | Four photographs of objects on a porcelain seamless backdrop, the same objects as a (share tiles with a slab cut, steel ingot with a sliver lifted, coal lump on a letter tray, a glazed insulator), photographed rather than rendered. | as a | F13–F15 |
| 7 What to watch | three bollards | A quay edge with three mooring bollards in a row. The third holds the heaviest oxblood rope, pulled taut. | Times typeset on plates beside each: 7.30 am · 9:15 am · 7 pm. Closing line on porcelain, y 980–1120. | the taut rope = 7 pm |
| 8 Follow | quiet | A tight crop of jade hull paint with one white draft bar, rivets and salt. Porcelain band below for type. | Brand line ink on porcelain, follow call oxblood. | — |

---

## Notes for Sol
- Every new artwork comes from `engine/seedream.py` (`cover option-a --ref <cleaned x4 bookmark>`, `cover option-c` text-only). Record `seedreamAsset` in concepts.json, and `artworkReference` for a.
- Numbers, labels, the date and the `26,000` stencil are typeset in the renderer, never by Seedream.
- Inspect every output at 100% for marks, wordmarks and stray numerals, and clean them in a `-clean` copy.
- Keep the bottom-right calm on every slide (no box behind "Swipe →", E-092). Chrome inks: ink on porcelain, marble on deep jade.
