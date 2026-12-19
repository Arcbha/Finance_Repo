# Cover strategy · ambani-jio-accenture-20261205

Poster slug `ambani-jio-accenture-20261205-cover` · for `carousel-cover` · 1080×1350 · hold_cover: true. Sol makes both covers with Seedream 5.5, then stops at Studio → Cover options.

**News in one line:** Jio Platforms and Accenture will build AI tools with Reliance's own businesses (telecom, retail, energy), then sell them to companies in the US and Europe. Each partner puts in US$240 million at the start, US$480 million together. The venture is expected to be operating by mid-to-late 2027.

**Freshness:** the last cover on this story is resting. That means no centred top hat, no symmetric jars, no performers on ropes, no headline panel over a hard horizontal seam, no giant numeral in a side column (E030), no navy. The two options differ in medium, layout and where the headline sits (top-left on a painting vs bottom-left on a scan).

**Studio's pick:** `a`, because the cover is built on the editor's art. Cover picks have gone a for five posts in a row, and c is built to the same floor.

## Palette (colorist, one for both options)

`color.json` is in this carousel folder and in `studio/posters/ambani-jio-accenture-20261205-cover/`. Seeds p0011 and p0041, reshaped. Palette checks and the colour gate pass.

| token | hex | job |
| --- | --- | --- |
| cream_sky | #F6E9C8 | a's painted sky and ground · c's headline type |
| paper | #FBF6EA | data/proof/follow grounds, plates |
| sea_teal | #2C6E6C | the world: coat, tent shade, scan metal, chart base |
| signal_teal | #3DB5AA | X-ray metal glow, second series, dark grounds only |
| brass | #E3A23F | the product (the AI tool), figures on dark |
| coral | #EE6B57 | the ONE hot hit per frame, display on dark only, never a ground |
| oxblood | #7E2236 | painted depth: tent stripes, wagon wood |
| ink | #121A19 | type on cream/paper |
| ink_soft | #3E4A48 | secondary type |
| scan_black | #0B0F0F | c's ground |

Contrast: ink on cream_sky ≈ 14.6:1 · cream_sky on scan_black ≈ 16:1. Seedream prompts name the colours in words. The grade and the renderer's tokens bring them onto these hexes. Sol checks with `color_check`. Any colour outside these tokens must go to the colorist for `approve`.

---

## Option a · same-art · "The show goes on tour"

- **kind** `same-art` · **mode** `reimagine` · **artMedium** painted gouache/oil circus-poster illustration · **route** reimagine: own composition in the editor's painted vocabulary, with Mukesh Ambani drawn as part of the painting (§7c).
- **Idea:** the act built at home is leaving on a world tour. Ambani, as the impresario, waves off a circus wagon train. Its lead cage-wagon carries a glowing brass automaton, which is the AI tool. Two matched horses pull it in exact step, which is the 50:50 deal. On the far horizon sit faint skylines of the buyers abroad.
- **language** `{medium: "painted gouache/oil illustration, visible brush strokes, soft stage light, rounded cloud masses", kept: "the brushwork, the warm stage light on faces, the cream-teal sky with sculpted clouds, the showman's tailcoat and theatrical grandeur", fresh: "action instead of pose: a departure seen on a diagonal, the showman off-centre at the side, the product moving, no jars, no tightrope"}`
- **Better than the reference, in one named way:** the character acts the story. He is sending the product out and is not just presenting it.

**Seedream call**
```
python3 engine/seedream.py cover option-a --prompt "<prompt below>" \
  --ref studio/editor-assets/ambani-jio-accenture-20261205/cover-inspiration.jpg \
  --ref studio/carousels/ambani-jio-accenture-20261205/assets/mukesh-ambani-likeness.png
```
Refs: `cover-inspiration.jpg` is for style only: brushwork, light, sky. `mukesh-ambani-likeness.png` is for likeness only and stays off-canvas, never pasted or traced.

**Prompt a (exact):**
> Vertical 4:5 painted illustration in the style of a hand-painted gouache and oil circus poster, visible confident brush strokes, soft theatrical warm light, sculpted cream clouds, the same painterly finish as the first reference image. Scene: a circus wagon train departing on a world tour, seen on a strong diagonal. Lower left foreground, waist-up, turned three-quarters toward the right: an Indian businessman in his late sixties with the exact likeness of the man in the second reference image, a full round face, warm brown skin, dark hair combed back with a side parting, clean-shaven with no moustache, a small mole on his right cheek, a broad warm smile, wearing a deep sea-teal velvet showman's tailcoat with brass buttons over a white shirt and a deep red patterned tie. He holds a black top hat raised high in his right hand, waving it in farewell toward the departing train, his left hand open toward it. His face is painted in the same brushwork and light as the rest of the picture, lit warmly from the upper right, not photographic. Right half, receding from the middle-right foreground toward a far horizon at the upper right: a painted circus wagon train on a dirt road. The lead wagon is close and large, a glass-sided cage wagon with oxblood-red wood and brass trim, inside it a small elegant brass clockwork automaton acrobat mid-flip, glowing softly from within with a warm coral-orange light. Two identical dapple-grey draft horses of exactly the same size, in perfectly matched harness, stride in step pulling it. Three smaller wagons follow behind into the distance. Behind the man, left middle ground: a striped big-top tent in oxblood and cream with its flag fluttering, the home ground. On the far horizon at the upper right, small and misty: the faint painted silhouette of a tall-tower city skyline and an old European city with spires and a dome. Upper half of the frame, especially the upper left: open pale cream sky with soft sculpted clouds and calm sea-glass teal patches, completely empty, for a headline. Colour: sea-glass teal, warm cream, brass gold, oxblood red, one coral glow inside the cage. No navy, no violet. No text, no letters, no numbers, no logos, no signage, no labels on the wagons, no signature, no watermark, no border, no frame.

**Layout (Sol, renderer)**
- **Art crop:** full bleed 1080×1350. Ambani's face centre at about x 230, y 760, face height ≥ 190 px so it reads as him at thumbnail size. Lead wagon and horses at x 520–1040, y 600–1100. Top 110 px and bottom 92 px quiet: sky at the top, road and grass at the bottom. Nothing important under the chrome.
- **Claim (9 words):** `Jio Platforms is betting its AI can sell abroad`. Tension word `betting`.
- **Display face:** **Bodoni Moda 900**, sentence case. It has not been used on the last ten covers. It is a high-contrast poster serif, at home in a painted showbill. Three lines: `Jio Platforms is` / `betting its AI` / `can sell abroad`, about 128 px, line-height 0.98, ink #121A19. Left at x 72, cap-top about y 150, block ends about y 560. Right edge ≤ 1008 (72 px gutter). Fit with `PK.fitWidth`. Put `betting` in Bodoni Moda 900 italic. It stays ink, no coral on cream.
- **Deck (3 words, optional):** `US$240 million each` in Inter 600, 46 px, ink_soft, left x 72, 28 px below the claim. Total 12 words.
- **Semantic labels:** none on the art. If Sol wants the partner names, set them as renderer type on two small cream brass-rimmed plaques hung on the two horses' harness collars, rotated and skewed to the harness perspective (about −8° and a matching skew). `Jio Platforms` and `Accenture` in Inter 600 at ≥ 30 px. The default is to omit them.
- **Focal point:** the glowing cage-wagon, with Ambani's face as the entry point. `data-hero` = the claim.
- **Loop (Sol shoots after review):** cut-out layers. The wagon train moves forward along its diagonal, the horses' legs stride, the far wagons move slower (parallax). Ambani's hat arm waves in an arc, and the automaton's coral glow swells. ≥ 10 % of the frame at the peak. No camera push, no moving text.

**coverTest (a):**
```json
{"claim": "Jio Platforms is betting its AI can sell abroad", "tension": "betting",
 "focal": "the glowing brass automaton in the lead cage-wagon", "oneThing": "a tool built at home is setting out to be sold abroad",
 "gap": "what is in the wagon, who pays for it, and who buys it?", "typePx": 128, "contrast": 14.6, "score": 5,
 "style": "painted circus poster, reimagined", "mode": "reimagine", "artMedium": "painted gouache/oil illustration",
 "base": "seedream option-a (img)", "route": "reimagine — editor's painted vocabulary, own composition, drawn likeness (§7c)",
 "story": {"news": "Jio Platforms and Accenture will build AI tools with Reliance businesses and sell them to companies abroad; US$240 million each to start",
           "shows": "the impresario waving off a touring wagon that carries the product, pulled by two equal horses toward foreign skylines",
           "mode": "metaphor", "why": "a home show going on tour is the plain picture of 'built in-house, now for sale abroad'"},
 "inspiration": [{"ref": "studio/editor-assets/ambani-jio-accenture-20261205/cover-inspiration.jpg",
                  "took": "painted brushwork, warm stage light, cream-teal cloud sky, showman's tailcoat",
                  "ours": "departure on a diagonal, an off-centre real subject in action, the product as a brass automaton, no jars or rope act"}],
 "world": {"place": "a circus home ground at the moment the touring train leaves", "number": "US$240 million each = two identical horses in matched harness",
           "props": ["big-top tent (the Reliance home ground)", "cage-wagon with the brass automaton (the AI tool)", "far skylines (US and Europe)"],
           "headline": "Jio Platforms is betting its AI can sell abroad"},
 "from": "artwork"}
```

---

## Option c · wild · "Through the scanner"

- **kind** `wild` · **medium** false-colour airport baggage X-ray scan, photographic, crisp
- **Idea:** the toolkit is packed for its flight abroad. A suitcase on the scanner belt shows, in X-ray, what Reliance's three businesses built: a miniature cell tower (telecom), a shopping trolley (retail) and a pipeline valve wheel (energy), all wired to one glowing chip pack. The case has two identical halves, which is the 50:50 deal.
- **What makes it wild:** a scanner image as the cover. Nobody shows strategy as luggage, and the X-ray is the scroll-stopper. There is no person and no painting.
- **language:** this option does not use the editor's art (`from: "story"`).

**Seedream call**
```
python3 engine/seedream.py cover option-c --prompt "<prompt below>"
```
Refs: none. It is a new medium, and the likeness is not used.

**Prompt c (exact):**
> Vertical 4:5 image that looks like a real airport security baggage X-ray scan, false-colour scanner rendering on a pure near-black background, crisp translucent layered X-ray look with fine internal detail and soft edge glow. A hard-shell suitcase seen from directly above, rotated about twelve degrees clockwise, large, filling the upper two thirds of the frame and bleeding off the top right corner. The case is divided into two identical halves by a central zip line. Packed inside, as overlapping translucent X-ray shapes: in the left half a miniature telecom cell tower with antenna panels and a small shopping trolley; in the right half a pipeline valve wheel with a short length of pipe and a coil of cable; all of them connected by thin cables to one small square circuit chip pack in the centre, which glows a hot coral-orange as the single brightest object. Metals render in luminous sea-glass teal and aqua tones, softer materials in warm brass amber, the chip in coral. Faint parallel rollers of the conveyor belt visible at the edges, slightly darker. The lower third of the frame is empty near-black, smooth and clean, for a headline. Colours limited to near-black, teal, aqua, brass amber, one coral. No navy, no violet, no purple. No text, no letters, no numbers, no scanner interface, no logos, no labels, no tags with writing, no watermark, no signature, no border.

**Layout (Sol, renderer)**
- **Art crop:** full bleed. The suitcase occupies y 0–830, bleeding off the top right. The coral chip sits at about x 600, y 470. The top 110 px stays dark under the wordmark: Sol nudges the crop so the case edge is not under it, or adds a scan_black top vignette. Lower third is clean scan_black.
- **Claim (9 words):** `Jio Platforms is packing its AI for buyers abroad`. Tension word `packing` (declared in coverTest.tension).
- **Display face:** **Big Shoulders Display 800**, sentence case. It is condensed industrial type, like airport and cargo lettering, and new against the recent covers. Three lines: `Jio Platforms is` / `packing its AI` / `for buyers abroad`, about 148 px, line-height 0.95, cream_sky on scan_black. Left x 72, block bottom at y 1230 (well above 1258). Top about y 815. Right ≤ 1008. Put `packing` in coral #EE6B57: one hit, ≥ 72 px on dark.
- **Number on the object:** one luggage tag drawn by the renderer as furniture. It is a cream_sky rounded tag hanging from the case handle at the upper left of the case (about x 180–420, y 250–330), rotated +12° to match the case, with a thin brass string. Text `US$480 million` in Big Shoulders Display 800, 52 px, ink. Total 12 words. If the tag can't sit flat on the case's plane, omit it.
- **Semantic labels:** none generated. Optional renderer labels on the two halves in tiny scanner caps: `JIO PLATFORMS · 50%` and `ACCENTURE · 50%` in Inter 600, 24 px, signal_teal, rotated +12°. The default is to omit them, because the word budget is spent.
- **Focal point:** the coral chip. `data-hero` = the claim.
- **Loop:** the scanner pass. The suitcase slides in from the right along the belt, and a vertical scan bar sweeps across the frame, turning the case from flat dark into colour layer by layer (≥ 40 % of the frame). It settles back to the finished still. Text fixed.

**coverTest (c):**
```json
{"claim": "Jio Platforms is packing its AI for buyers abroad", "tension": "packing",
 "focal": "the coral chip at the centre of the X-rayed suitcase", "oneThing": "Reliance's businesses built the tools; now they are packed for buyers abroad",
 "gap": "what exactly is in the case, and who will buy it?", "typePx": 148, "contrast": 16.0, "score": 5,
 "style": "false-colour airport X-ray", "mode": "own", "artMedium": "photographic X-ray scan",
 "base": "seedream option-c (img)", "route": "own composition — wild medium from the story",
 "story": {"news": "Jio Platforms and Accenture will build AI tools with Reliance businesses and sell them to companies abroad; US$480 million to start",
           "shows": "a suitcase on the airport scanner with a tower, a trolley and a valve wired to one chip, in two equal halves",
           "mode": "mix", "why": "the three businesses are literal, packing for a flight is the metaphor for selling abroad"},
 "world": {"place": "an airport baggage scanner, outbound", "number": "US$480 million on the luggage tag; two identical halves of the case = 50:50",
           "props": ["cell tower (telecom)", "shopping trolley (retail)", "valve wheel (energy)", "the chip (the AI tool)"],
           "headline": "Jio Platforms is packing its AI for buyers abroad"},
 "from": "story"}
```

---

## Artwork decision (both options)
```json
{"offered": 1, "looked": "studio/editor-assets/ambani-jio-accenture-20261205/cover-inspiration.jpg",
 "chose": "studio/editor-assets/ambani-jio-accenture-20261205/cover-inspiration.jpg",
 "why": "editor restriction for this post: the original magician illustration is the only visual inspiration; no shelf bookmark reserved",
 "taste": {"from": ["cover-inspiration.jpg"], "took": "painted brushwork and stage light (a); c is from the story"}}
```
`lineage.jpg` (inspiration | option a) is made by Sol after rendering. Taste sheet, other bookmarks and other references were not used, as the brief required.

## Review instructions for Sol (before handing to Studio)
1. **Face (a), at full size and at a 216 px thumbnail.** Check Ambani's likeness against the off-canvas portrait: round face, side-parted combed-back dark hair, clean-shaven, warm smile, mole. The face must be paint and match the body: same brush scale, same warm upper-right key light, same edge softness. A photo-sharp face on a painted body, a pasted look, or a beauty-filter smoothness fails and gets a new variant name. Hands get five fingers and the hat grip must be believable.
2. **Perspective.** The wagons shrink consistently toward one vanishing point at the upper right. The two horses must be the same size and in step (this is the data). Any plaque, tag or label lies in its object's plane, with rotation and skew measured from the art. If it can't be matched, omit it.
3. **No generated text.** Zoom the whole image for stray letters, wagon lettering, scanner UI, signatures or watermarks. Inpaint a `-clean` copy if any appear.
4. **Chrome and margins.** The top 110 px and bottom 92 px must be free of type and focal detail. Type stays 72 px from the sides. The claim must be ≥ 120 px with contrast ≥ 7.
5. **Freshness.** Neither option may show a centred hat, symmetric jars, rope performers or a headline panel over a horizontal seam.

## Downstream slides (direction only; Sol builds after the pick)

All slides are 1080×1350. Every art carries one fact of its slide (`artFact`), and data art fills ≥ half the slide. Layouts rotate (`layout`). Neighbouring slides never share a look. The palette roles come from `color.json` → `slides`.

### If a wins: the same painted hand throughout (one artist, one series)
| slide | brief |
| --- | --- |
| 2 data | **Two horses to scale.** A painted close-up of the two matched dapple-grey horses side by side in profile at the harness, each with a cream brass-rimmed collar plaque. The renderer types `US$240 million` on each plaque in perspective, then `US$480 million together` in ink on a paper band above. The horses fill ≥ 55 %. Seedream: same gouache finish, cream_sky ground, no text. |
| 3 signature-follow | **The showman back in a new pose, in context.** Ambani in the backstage workshop of the big top, rolling up his tailcoat sleeves beside workers tuning the brass automaton on a workbench. Three tools hang behind them as hints of telecom, retail and energy: a small antenna, a shop scale, a valve wheel. Copy sits on the left over a painted canvas wall. The follow footer is oxblood on cream, subtle, no arrow. Seedream refs: the chosen cover + the likeness (off-canvas). |
| 4 explainer | **The automaton runs a telecom tent.** The brass automaton on a high painted gantry, adjusting a web of glowing cables between little painted towers across a night circus field. Cables in signal teal, nodes in brass. Ink-dark painted night, cream type. This shows "help an operator run its network with the systems it already has." |
| 5 wild | **The stage door abroad.** A painted stage door opening from the circus backlot onto a foreign theatre street, with coral light spilling through. A gloved Accenture-side hand (no face) holds it open. The sea_teal ground fills the frame. This shows that Accenture brings the clients. Change the scale and framing: a tall narrow door crop, not a wide scene. |
| 6 proof | **The tour bill.** A painted tour poster pinned to a wooden board, with two blank date panels. The renderer types `United States`, `Europe`, `Mid-to-late 2027` into the panels in perspective. Paper ground, coral on 2027 only. |
| 7 signature-return | **Quiet handoff.** At dusk the lead cage-wagon stands at a foreign city gate, and a stranger's hand receives the automaton from a velvet-gloved hand. No coral. Copy is the last line. |
| 8 follow | Paper ground, house type, one small painted brass ticket stub as the follow object (V-01: no kit, no arrow). |

### If c wins: the same scanner hand throughout (false-colour X-ray, photographic)
| slide | brief |
| --- | --- |
| 2 data | **Two identical cases.** Two X-ray suitcases of exactly the same size side by side on the belt, each glowing teal with a brass amber core. The renderer types a tag `US$240 million` on each (Jio Platforms / Accenture) and `US$480 million together` above. Fills ≥ 60 %. |
| 3 signature-follow | **The case opened on the bench.** An X-ray scan seen from a new angle, three-quarter oblique, of the case lid open, with a pair of gloved hands lifting the coral chip out. The left half of the frame is dark for copy. The follow footer is coral on scan_black, subtle, no arrow. |
| 4 explainer | **Inside the cell tower.** A macro X-ray of the miniature cell tower, with signal-teal cable routes branching to small network boxes and brass nodes lighting up along one route. This shows running a telecom network with existing systems. Ink ground, cream type. |
| 5 wild | **The other side of the gate.** Break the scanner grammar: an arrivals-hall conveyor seen photographically (real photo look, shallow focus), the same suitcase emerging through rubber flap curtains, coral light behind them. This shows Accenture's client relationships as the arrival gate. |
| 6 proof | **Boarding pass.** A photographic macro of a blank boarding pass on a dark belt. The renderer types `Destination: United States · Europe` and `Departs: mid-to-late 2027` in its fields, flat to the paper's plane. Paper-plate type, coral on 2027. |
| 7 signature-return | **Empty tray.** The scanner shows the case gone and only the chip's coral outline glowing faintly on the belt, as an open question. No coral fill, quiet. |
| 8 follow | Paper ground, house type, one luggage-tag-shaped follow object typed by the renderer. |

**Display face for the rest of the post:** the chosen cover's face for headings (Bodoni Moda for a, Big Shoulders Display for c), Inter for body.

## Editor typography correction · 2026-12-06

Use option A for the full carousel. The artwork is approved. Retain both Seedream assets and the exact cover headline. Option A now uses Fraunces 650, 120 px, .92 line height, with no italic. Option C's alternate uses Big Shoulders Display 650, 120 px, .94 line height. Carry Fraunces and Satoshi through the finished carousel for editorial continuity. Inspect the final cover at 360 px before building or publishing slides.
