# Cover strategy — midday-2026-12-21 (poster-artist + colorist, Opus)

**News in one line:** NSE's 1.9 crore shares (0.8% of capital) and Hero Motors' 1.8 crore (4%) become *eligible* for sale today; nobody has said they will be sold. Larger unlocks follow: Turtlemint 54% (28 Dec), SBI Funds Management 70% (18 Jan).
**Cover claim (locked, do not change):** "NSE and Hero Motors shares unlock today" · dek as in carousel.json slide 1.
**Tension word:** unlock (amber). **Gap to slide 2:** "today's two are small — what's coming is bigger".

**No leader face:** a lock-in expiry rule across several companies (NSE, Hero Motors, Turtlemint, SBI Funds Management); no one leader acts in the story, and a single CEO face would imply that person is selling. `leaderFace.none` stays.

## Art decision (60/40: base picture taken)
- Offered 76 unused bookmarks; looked closest at `20261130-173110-shots-30` (3D toy paper character, glasses, warm fire, pine wood), `20261130-173110-shots-25` (blue underwater data illustration, 70%/50% bars), `20261130-173110-shots-29` (3D toy politician).
- **Chose `bm-20261130-173110-shots-30-midday-2026-12-21`** (reserved with `art use`; file `studio/editor-assets/midday-2026-12-21/cover-bm-20261130-173110-shots-30-midday-2026-12-21.jpg`, 243×191 → upscale ×4 before Seedream i2i, `engine/upscale.py --scale 4`).
- Why: the reference is literally a paper character — a share certificate becomes the hero with no metaphor stretch; its calm by-the-fire pose acts "eligible is not sold".
- Mode **reimagine** (picture too small to keep). `language {medium: "3D toy-diorama render, soft matte vinyl/clay", kept: "rounded paper character with round wire glasses and paper sheets on its head, felt toy pines, one warm light source, shallow focus", fresh: "the fire becomes a lantern (no burning shares), the character holds its opened padlock, navy night becomes pine green"}`.
- Ceiling move (named): the reference character just sits; ours **acts the headline** — the lock is open in its hand and it stays seated.

## coverTest records (Sol copies into poster.json)
```json
{"claim": "NSE and Hero Motors shares unlock today", "tension": "unlock", "focal": "the opened brass padlock held up on the certificate character's finger",
 "oneThing": "the lock is off, the shares are still sitting there", "gap": "today's two are small; the January one is 70%",
 "mode": "reimagine", "artMedium": "3D toy render", "route": "reimagine — the editor's paper character recast as a share certificate",
 "base": "studio/editor-assets/midday-2026-12-21/cover-bm-20261130-173110-shots-30-midday-2026-12-21.jpg",
 "story": {"news": "NSE and Hero Motors shares become eligible for sale today", "shows": "a share-certificate character holding its opened padlock, seated by a lantern", "mode": "metaphor", "why": "unlocked is not sold — the character does not get up"},
 "world": {"place": "a toy pine wood at lantern light", "number": "the two companies' lock comes off today (0.8% and 4% stay on the dek)", "props": ["opened brass padlock", "slack chain", "lantern", "log"], "headline": "NSE and Hero Motors shares unlock today"},
 "artwork": {"offered": 76, "looked": "20261130-173110-shots-30, 20261130-173110-shots-25, 20261130-173110-shots-29", "chose": "bm-20261130-173110-shots-30-midday-2026-12-21", "why": "a paper character by a warm light: the certificate itself, calm, holding its open lock", "taste": {"from": ["20261130-173110-shots-30", "20261130-173110-shots-31"], "took": "3D toy-render softness, one warm key light, a single character on a calm saturated ground"}},
 "lineage": "bookmark shots-30 paper character by fire → certificate character with opened padlock by a lantern; save lineage.jpg (bookmark | cover)"}
```

## Palette (colorist, `color.json` in this folder and `studio/posters/midday-2026-12-21-cover/`)
pine `#12463A` (dark ground) · sage `#EEF1DE` / mint `#D9EAD3` (light grounds) · paper `#FBF8EC` (type on pine, certificate paper) · ink `#14201C` / soft `#3E4B45` · **amber `#F2A93B` = unlocked today** (text on light: `#8F5205`) · **lock-red `#D8413A` = still locked, later dates** (text: `#A3221C`). Seeds p0019 + p0522 reshaped. Rhythm 1 pine · 2 sage · 3 pine · 4 mint · 5 pine · 6 sage · 7 mint · 8 pine.

## Signature object
**The certificate character** (a folded share-certificate body with a guilloche border, thin round wire glasses, a few loose sheets on its head) **and its brass padlock**. Its padlock glows amber when open; anything still locked carries a clay lock-red padlock.

## Cover a · same-art (STUDIO PICK)
- **Seedream i2i** from the upscaled bookmark (5.5 for the cover). Prompt core = `color.json` `seedream` + subject below.
- **Subject:** the certificate character sits on a mossy toy log, three-quarter view facing camera-left, one arm raised holding an opened brass padlock dangling from its shackle on one finger; a slack brass chain lies coiled loose around its feet and the log; a toy lantern on the ground beside it lights its face amber; felt toy pines behind, out of focus.
- **Framing:** character + lantern in the lower 55% (y ≈ 600–1300 of 1350), padlock at y ≈ 650–800, right of centre (x ≈ 600–760). Camera at character eye level, 50 mm feel, locked.
- **Negative space for copy:** top 124 px plain pine (wordmark); y 140–560 deep pine wood falling to near-flat pine `#12463A` — headline (paper, ≥ 120 px, 3 lines, "unlock" amber) and dek (mint, body size) sit here, left-aligned at x 72. Bottom 92 px calm (Swipe).
- **Light/texture:** one warm lantern key from low left, cool pine fill, soft contact shadows, fine vinyl texture, gentle bokeh. No sun, no sky glow, no fire.
- **Negative prompt:** lettering, numbers, logos, navy, flames, money, people.

## Cover c · wild (photographic)
- **Seedream new** (5.5) from `color.json` `seedream_c`: a wall of brass safe-deposit doors; two doors in the middle row open with keys swinging on rings, amber light from inside; one shut door with a lock-red tag (the later unlocks).
- **Framing:** wall fills y 520–1350, open doors at x ≈ 380–700; top band 140–500 a solid pine type zone (no art behind text). Wild because: a real photo, no character, the calendar as a wall of doors.

## Motion (single final loop, after desk + audit PASS; Sol runs `poster.py loop` once)
- Still first: render the cover still and pass every review before the loop.
- **a:** `{"action": "the opened brass padlock swings gently back and forth on the character's finger like a pendulum, and the lantern flame flickers so its warm light pulses on the character's face and the chain", "still": "the pine trees, the ground, the log, the character's body and head", "loop": "pingpong"}`
- **c:** `{"action": "the two brass keys swing on their rings in the open locker doors, and the amber light inside the open boxes flickers softly", "still": "the wall, the shut doors, the frame", "loop": "pingpong"}`
- Type sits over still pine above the scene, off the padlock's swing area.

## Slide 3 echo (signature-follow, pine)
The same character in a new pose: standing at a toy tree-stump desk under the lantern, bending close to read its own certificate through a small magnifier, the opened padlock now hung on a peg on the stump, chain coiled — reading the expiry clause, still not leaving. Art lower band (y ≥ 760), text zone above on flat pine. Follow footer in amber on pine. `coverEcho`: {element: "the certificate character and its opened padlock", cover: "seated by the lantern holding the open padlock up", s3: "standing at a stump reading its own date clause, padlock hung on a peg", context: "an expiry is a date you read, not a sale"}.

## Slide image briefs (Sol, Seedream 5.0 Flash from slide 3 on; slide 2 on 5.5; same toy-diorama hand throughout; no text/numbers in art — code sets every label)
- **2 · data (sage):** the chart is code: four bars on one 0–100% scale (NSE 0.8, Hero 4 in amber; Turtlemint 54, SBI Funds Mgmt 70 in lock-red), exact values labelled. Art strip below/beside, ≤ 40% height: four small toy glass jars of folded certificates on a clay shelf filled roughly 1/5/54/70%, the two left lids off (amber glow), the two right with clay lock-red padlocks. `artFact`: "today's two are tiny next to January's".
- **4 · numbered (mint):** a toy pegboard with four keys on hooks — a big brass key, a small key, a medium key, a key on a long ring — each with a blank clay tag; soft side light. Art right half, list left.
- **5 · wild (pine):** a toy warehouse shelving wall stacked to the top with tied bundles of certificates, a shop counter in front with a small bell and nobody behind it, lantern light. `artFact`: "$94bn of eligible shares is a stock on a shelf, not a sale". Figure "$94 billion" set by code in amber, top zone.
- **6 · rows (sage):** a toy trading desk with a small rounded monitor showing a few thin bars, a coffee mug, a quiet room; the certificate character peeks round the monitor edge. Art top-right half; rows below.
- **7 · bullets (mint):** a toy wall calendar with blank squares, two squares ringed with chunky clay lock-red rings, the later one larger; dates set by code on top of the rings' positions. Art upper band; bullets below.
- **8 · end (pine):** type-led end card with the editor's logo; small art: the lantern alone on the log, padlock open beside it. No third-party marks.

Next: Sol → `cover-assets` (upscale base, Seedream a + c, `poster.py concepts`, pick a, build slides 2–8).
