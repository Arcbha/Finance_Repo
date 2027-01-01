# Cover playbook: golden for every carousel (editor, 2026-11-18)

Source: the editor's "The Carousel Playbook" (adarshxdesign, kept as `studio/playbooks/carousel-playbook-adarshxdesign.pdf`),
paraphrased for our format. Style reference for covers: the editor's "50 design styles" reel (`references/inbox/ig-DTuwsd6DuuV.mp4`,
card `references/cards/ig-DTuwsd6DuuV`): learn the poster grammar (Swiss, Constructivism, Tech Spec, Brutalism, Experimental type…),
never copy a poster. The library expands the horizon; it never limits creativity.

**When it is checked:** at storyboard level (the storyboard carries a `## Cover test` block, scored before anything is built) and at
every render (`engine/carousel.py` audit "Cover test" + "Carousel framework"). **A cover that fails one rule is fixed before slide 2 is touched.**

## 1. The cover formula
**Bold claim + tension word + one focal point + huge type + contrast.** The cover decides most of the reach.

| # | Rule | What it means for us | Gate |
|---|---|---|---|
| 1 | **Say one thing** | one message; a second idea moves to slide 2 (no kicker that carries a second claim) | `coverTest.oneThing` (the single message, in one line) |
| 2 | **Make it big** | readable on a phone at arm's length: the claim's largest line ≥ 120 px on the 1080 canvas, the claim ≤ 9 words (one limit everywhere: engine/carousel.py gate "Cover headline", 2026-11-28) | `coverTest.typePx` ≥ 120 · words ≤ 9 |
| 3 | **Contrast is king** | dark ground + bright type (or the reverse); never mid-tone on mid-tone | `coverTest.contrast` ≥ 7 (measured ratio of claim type on its ground) |
| 4 | **Claim, not topic** | "Three US buyers are squeezing India's drugmakers" provokes; "Indian pharma exports" describes | the title has a verb; `coverTest.claim` true |
| 5 | **Leave a gap** | tease the answer, never give it away: the cover opens the question slide 2 starts to answer | `coverTest.gap` (the open question, in one line) |
| + | **Tension word** | one word that bites: squeezing, costing, nobody, quietly, before, killing, mistake… | a tension word in the title (list in carousel.py, or `coverTest.tension`) |
| + | **One focal point** | one object or one number owns the frame; everything else is quiet. **A stranger must name it in one second**: an everyday object (a capsule, a pill strip, a rupee note), never a specialist one (a lathe chuck "is not making sense", editor 2026-11-18). Who is doing what is labelled on the object ("US buyer" on each jaw) | `coverTest.focal` (what it is, in plain words) |
| + | **Full name + ticker** (editor 2026-11-29) | the company by its full listed name in the claim ("Kalyan Jewellers", never "Kalyan"); the NSE ticker on the cover small and quiet (tag size, soft ink, e.g. `NSE: KALYANKJIL` under the claim), never the headline | the cover's text; desk-editor final |
| + | **Drive the story** (editor 2026-11-26) | the overall picture gives a stranger the context of the news that follows, in one glance. How is open, and varies post to post: literal (the story's own product, the deal's two prices, the place), metaphor (a symbol charged with THIS story, e.g. the green bull flicking a red AI chip off the frame = "AI money got scared, the Sensex jumped") or a mix. The slides need not repeat what the cover shows; the cover's job is the impact and the context. Visuals provided lend the treatment, the idea comes from the news (§8) | `coverTest.story` (`news`, `shows`, `mode`, `why`) · `inspiration[]` when a reference was used |


### 1b. Plain words on the cover (editor 2026-11-29, FIRM: "Why build the market means what? What market, which market? Don't use short forms in cover. Make rule.")
- No short forms on a cover: write the thing out (grey market premium, not GMP; National Stock Exchange of India, not NSE). Only
  household names stay: SEBI, RBI, IPO, US, UK, AI. A stock post's quiet `NSE: <TICKER>` tag is a label, not the claim.
- The claim names what it is about: never a vague "a market?", "this move", "the plan". A newcomer reading only the cover knows
  what the post is about. Gate "Cover plain words".


### 1c. One plain sentence, then the numbers (editor 2026-11-29, FIRM: "your approach towards this line is very AI and not human. It's very difficult to scroll-stop someone and make them understand by 'Same ₹1 lakh' headline. It should be either one simple sentence … and then mentioned below in sub-heading that Kalyan rose xx% vs xx% of gold … whatever you are inferring, spell it out clearly as explaining to a 10-year-old")
- The cover claim is ONE plain sentence that states the conclusion you inferred, the way you'd say it to a 10-year-old:
  "A gold stock beat gold itself." Never a compressed, clever or colon-split line ("Same ₹1 lakh: gold shrank, X nearly doubled.").
- The sub-heading (body size) spells out the numbers behind it in full words: "₹1 lakh in Kalyan Jewellers shares became ₹1.86
  lakh (+86%). The same ₹1 lakh in gold fell to about ₹80,000 (−20%)." Dates small.
- Test: read only the claim. Does a stranger know what happened and why it matters to them, without the picture? If not, rewrite.
- **Every cover carries its dek (editor 2026-12-14, FIRM: "The headline should be followed with a sub tagline which explains the context in one-two sentence max. Follow the rule of explaining to the child")**: poster.json `dek` + carousel slide 1 `dek`, 1–2 sentences, ≤ 26 words, ≤ 16 a sentence, one `data-sub` line at body size right under the claim (studio/SLIDE-GRAMMAR.md §2). It is not counted in the 12-word budget or the 3 groups; gate "Headline + dek".
- **Date label in its fixed place (editor 2026-12-14, E-101):** the first line of the cover's text column at 136 px on the 72 px margin, tag size — never beside, over or above the wordmark; the top 124 px stay empty (poster.py COVER_BAR, gate "Header band").
- Keep the cover ≤ 12 words (§6 budget, editor 2026-11-29: "Shorten the cover"): when the numbers would overflow, set them on the picture's own objects (labels on the feathers, the bars, the tag) and spell them out again on slide 2 — never a long sub-heading block.

## 2. Hook formulas (fill the blank with the story; keep the four S's of SCRIPT-RULEBOOK §3)
- Curiosity: "Nobody talks about ___", "The ___ mistake you don't know you're making", "___ explained in one carousel".
- Contrarian: "Stop doing ___. Do ___ instead.", "___ is overrated. Here's what works.", "Everything you learned about ___ is outdated."
- Proof and numbers: "___% of ___ fail because of one thing", "How ___ went from ___ to ___".
- Fear and mistakes: "Your ___ isn't bad. Your ___ is.", "This ___ is silently costing you ___."
- Our markets version: the claim is about the viewer's money or a company they know, and names the tension ("₹2,400 crore spent, nothing sold yet").
- **Price against price (editor 2026-11-25, APL Apollo: "Cover mention 2100 a share against a market price of XXX, so that it drives
  context and curiosity. learn it.")**: when the story has a deal, offer, IPO, buyback or target price, the cover sets it beside the
  market price at a stated cutoff ("Tata Steel pays ₹2,100 a share. The market price: ₹1,478."). Two numbers that disagree are the
  context and the gap at once: the stranger asks "why so far apart?" and swipes. The market price carries its time in small type
  (e.g. "NSE, Wed 12 PM"), checked on two sources like any price. `coverTest.anchor` = "<deal price> vs <market price @ cutoff>".

## 3. The carousel framework (every slide has ONE job)
| Slide | Job | Measures | Our mapping |
|---|---|---|---|
| 1 | open a loop: create the itch, never finish the thought | swipe rate | HOOK (cover, the `signature`) |
| 2 | **the densest slide**: deliver the first payoff fast, treat it as a second cover | dwell time | LOCK-IN as `data` or `proof` |
| 3 | **the second signature + the follow call** (editor 2026-11-27): the slide's own story text over a signature background art that complements it, plus "Follow The Rupee Magazine" and an arrow toward Instagram's Follow button | follows (caught at peak interest) | `slot: signature-follow`, the post's own follow line (2026-11-30), `textOn`, `art` (arrow retired 2026-11-28) — studio/follow/README.md § Slide 3 |
| 4 … n-2 | delay + deliver: one idea a slide, end each mid-thought | completion | BODY 1/2/3 + rehooks (wild, explainer, proof) |
| 2nd-last | **closing**: the last story beat and one closing line, no CTA line (editor 2026-12-01) — **no summary / receipt slide** (editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required") | saves, shares | `cta` |
| last | **the solo follow slide**: one reason to follow The Rupee Magazine, nothing else | follows | `end` + the post's own head + sub (2026-11-30, `follow.py check`), studio/follow/README.md |
This refines SCRIPT-RULEBOOK §8. **From 2026-11-27 (editor: now onwards will have 2 signature art: one on the cover, and the next one the 3rd slide with follow us coming there as well, with an arrow towards where the follow button is when the page is unfollowed; the 3rd slide art comes in the background in a way the regular text is visible and it complements it):** slide 3 adds a follow call as the post's second signature art, and the post still closes on the solo follow slide (closing + CTA right before it; no summary slide since 2026-11-27) (Editor 2026-11-27, on trump-tariff-exporters: 'the last slide is not of follow rupee mechanics one, why that. Make one rule around it so it doesn't get missed.'; audits "Follow on slide 3", "Follow slide", "Follow visible", "Closes on the follow slide"). Before that, **from 2026-11-25 (editor: "follow ruppe mehcnaics as the last solo slide"):** the receipt is second-last and the last slide is the solo follow slide (studio/follow/README.md, audit "Follow slide"); posts made before that keep the old order.

## 4. The 3-second test (5/5 or don't post)
Can a stranger read it involuntarily (big enough)? · Is there ONE focal point? · Is it a claim, not decoration? · Under 10 words? ·
Would YOU stop scrolling? Scored in the storyboard's `## Cover test` and in carousel.json `coverTest.score` (must be 5).
Reposting with a better cover is always allowed.

## 5. carousel.json
```json
"coverTest": {"oneThing": "…", "typePx": 132, "contrast": 12.4, "claim": true, "gap": "…", "tension": "squeezing",
              "focal": "one glossy capsule, three-quarter view", "heroShare": 40, "style": "product-hero poster", "score": 5}
```
Slide-level (from 2026-11-27): slide 3 has `"slot": "signature-follow"`, `"follow": "<line id>"`, `"followArrow": "up-left"`, `"textOn"`, `"art"`; the second-last slide carries `"cta"` (no `"receipt"` slide from 2026-11-27); the last is `end` with `"follow": "<line id>"`.

## 6. Product-hero covers (editor reference ig-DfTr86vkwrr, 2026-11-19; rewritten 2026-11-21 after the Red Bull review, E-042)
The editor's "after" frames look premium because the OBJECT is the poster and the type is a few loud words beside it. Our first pill cover
borrowed the parts list (lead-in, sub copy, badge, pill) and got a text page with a toy beside it. Learn the grammar; never copy a layout.
- **Hero first.** One object owns the frame: ≥ 35 % of the area (aim 40 %+), cut by exactly two frame edges, its printed mark whole and
  readable (a cut "ade in / ndia" fails). Three-quarter view with perspective: tilted 15–30° and an end, rim or dome toward the lens.
  Never side-on (a side-on capsule is a flat sausage, however well it is lit).
- **It must look photographed.** A real cut-out photo, a generated product shot, or 3D that passes the stranger test ("is that a photo?").
  Real proportions and construction (a capsule is a short wider cap over a long body with a rolled edge, not two equal halves). No
  decoration that breaks the object's logic (condensation on a pill), no blown bloom streaks.
- **Text budget: ≤ 3 groups, ≤ 12 words** burnt in (the object's own print and the brand chrome don't count): an optional lead-in that
  names the subject · ONE headline (≤ 5 words, about one word a line) · one small action pill ("See how →"). No sub paragraph. A number
  badge only when it replaces a group, and it sits ON the object, never in the empty space beside it.
- **Type by mood.** Product, energy or tension: a heavy grotesque sans, italic welcome (Inter Tight / Satoshi 900 italic, Archivo
  expanded), sentence case (the house type rule: no caps, no letter-spacing). Soft, wonky or bookish serifs only for warm or nostalgic stories.
- **Colour tone on tone.** The ground is the hero's own colour family, lit as a gradient: brightest behind the object, darkest behind the
  type (contrast ≥ 7 there). One contrast accent used ONCE, best on the object itself (its print). Type near-white. Nothing else saturated:
  two strong reds or a stray brand colour in the frame split the eye.
- **One focal order.** The eye goes object → headline → action, nothing in between. If anything else is the brightest or most saturated
  spot, cut it.
- **The still shows the claim.** The frame we post must visibly carry the tension word (the word SQUEEZED set compressed, a crack, a
  pinch). An animation that only happens in the video doesn't count.
- **Two references → say which one wins.** When the editor gives a layout reference and a palette reference, write in the storyboard which
  one sets the layout and which the colours, and check the palette against the tone-on-tone rule before building.
- **Brief by numbers, not "like the sample".** e.g. "[object] at 40 % of the frame, three-quarter view, product-photo light, ground = the
  object's colour, 3-word headline in a heavy italic sans, one action pill, nothing else".
- Iterate on the still, not the video: `python3 engine/render.py <reel> stills <frame>` (≈ 20 s) → `python3 engine/carousel.py <slug> --cover`
  (slide 1 only) → `--audit --no-preview`. Re-render the video once the still is approved.

## 7. The grid thumbnail (2026-11-20, E-041)
Instagram shows slide 1 in the profile grid, and for a video its first frame (no choice). So the cover is a STILL of the finished poster
(`"clip": {"src": …, "frame": <the held final frame>}`), or a video that opens on the finished poster. The grid crops to 3:4 (34 px a side):
aim to keep cover text ≥ 72 px from the left/right edges; closer than 54 px (under 20 px of air after the crop) fails. Audit "Grid thumbnail" measures the burnt-in text.

## 7b. Covers are picture-built — no SVG illustration (editor 2026-12-01, E-086, FIRM; replaces "code-built" of 2026-11-26)
Editor, on the motocross cover redrawn as flat vector: "Is it not the same 2d flat art? Where are coming back and back to this." Then:
"Can we stop svg illustration totally. Upscale images and use."
**Pictures are pixels.** The cover's picture is the editor's art (upscaled and used — §7f, §7g), a real photo, an archive print, an
engraving/riso/collage/duotone pass over a photo, a 3D scene (stage3d: real models, paper, glass, metal, DOF) or a shader ground.
Code still does everything around the picture: composition, crop, type, light, grade, motion, compositing, and furniture (rules,
pills, ticks, a date dash — ≤ 24 SVG shapes). Code never draws the picture: no character, person, face, hand, animal, vehicle,
prop or scene in SVG paths or 2D canvas, in any style. Charts are data and live on `medium: chart` slides only. Gate "No SVG
illustration" (floor). Record `coverTest.build` (`reference` | `photo` | `archive` | `3d` | `shader` | `mix`).

### Cover typography at phone size

Render and inspect each cover option and the final cover at 360 px wide. Read the headline as it
appears against the actual artwork. Check for fragile letter strokes, clear spacing, and whether the
type leaves enough room for the artwork. For covers created from 2026-12-06, the poster engine checks
actual headline text ranges for the 54 px grid gutter, caps the headline block at 32 percent of cover
height, and measures the selected Latin type's crossbar at phone size to catch hairlines.

## 7c. Drawn likenesses in illustrated covers
When the editor asks for a drawing or caricature, draw each requested face from scratch in the illustration's own style.
Use photos as off-canvas likeness references for the person's distinctive features. Build new shapes, lines and paint.
Keep the original artwork's light, perspective, edge quality, palette and texture consistent across foreground and background faces.
Photo crops, warps, tracing photo edges, embossing, posterization and painterly filters on face pixels do not count as drawing.
An original stylized face layer may be authored as vector or raster artwork and composited into the existing illustration.
Inspect every requested face at full size and in the cover thumbnail for likeness and cohesion before rendering.
This exception applies to drawn likenesses in illustrated art. Keep the existing rules for photographic covers and avoid photoreal
fabrications of real people.

## 7d. Inspiration is a creative choice, not a fence (editor 2026-11-27, FIRM)
Editor 2026-11-27: "when I give for inspiration, you can make your own pose crop and composition or you can heavily copy the one given or
you can use a real person image as well, depending on the context of the post and what's looking best. This is not a hard-based rule. You
have to make a creative choice of what's best — for example the marble statue for the gold one, you can actually take it as it is and maybe
improve or customise it."
When the editor hands over a visual (reference, artwork shelf, bookmark, `studio/editor-assets/<slug>/`), pick the route that looks best
for THIS post — no route is the default and none is forbidden:
- **Own** — our own pose, crop and composition, learning the grammar from the visual.
- **Heavy copy** — take the given picture's subject, pose, crop and composition largely as it is (the marble statue for the gold post),
  then improve or customise it for the story: re-light, re-grade, add the story's object, data and type.
- **As-is / real image** — use the given image itself, or a real photo of a real person (any source, URL in notes), as the picture.
- **Mix** — any combination (a real photo cut into a 3D or shader scene, a copied figure in our own photographic scene).
Choose by the story's context and the 3-second test, not by habit; vary it post to post. Record `coverTest.route`
(`own` | `heavy-copy` | `as-is` | `real-photo` | `mix`) and one line of why in `inspiration[].ours`.
What still holds: never the reference's brand name, logo or copy text; never a photoreal fake of a real person (drawn caricatures follow §7c), and never a real person shown doing what they didn't; colour still goes through the colorist; the cover still drives the story (§8).

## 7e. Bookmarks — chosen by fit, a visible thread, full creative freedom (editor 2026-11-27: "guidelines are guidelines and not rules. It should expand the horizon and not limit")
Context: the 27 Nov evening cover took the oldest bookmark (a taped sculptural head) for a bank-liquidity story, borrowed only its
"treatment", and the result shared nothing a viewer could see; the post-market's storybook page went the same way and was then
replaced. Two fixes, both guidance for the artist, not fences:
- **Choose by fit.** A scheduled run gets every unused bookmark as a candidate (`schedule.py art auto` → `candidates`). After the
  stories are picked, look at each picture and choose the one whose subject, mood, composition or drawing style can carry *today's*
  story (`art choose <bookmark> <date> --slot <slot> --note "why it fits"`). If none fits, take none — the bookmarks wait for a
  better story and the cover is made in code. A forced match is worse than no match.
- **Record the decision, always** (editor 2026-11-30, after premarket-2026-11-30 looked past 50 unused pictures in silence: "was no
  artwork referred?"): the cover's `coverTest.artwork` = `{"offered": <n>, "looked": "<the 2–3 closest pictures, by bookmark id>",
  "chose": "<art id>" | null, "why": "<what fit, or why none carried today's story>", "taste": {"from": ["<bookmark id>", …], "took": "…"}}`.
- **60/40, and taste always** (editor 2026-11-30: "the idea of artwork is also to give you reference of the design taste I have … when
  you are doing your own you should inspire from the design taste you have, both used and unused. Make rule that 60% you will use
  artworks and 40% only yourself"). View the taste sheet (`schedule.py art taste <slug>`, every picture used and unused) before the
  concepts. ≥ 60 % of the last 10 posts take a picture as the cover's base; the other 40 % are our own, inspired by the sheet —
  name 1–3 bookmark ids and what you took (drawing style, texture, crop, light, palette treatment, composition, mood) in
  `taste`. "Fits by story" still decides WHICH picture; the share decides WHETHER: while the share is under 60 %, pick the best fit
  and bend it to the story (§7d routes). Gate "Artwork 60/40".
  Trial only (switch 42_real_subjects): a cover that stands on the company's own mark is outside the share, both ways. It may take no
  saved picture, and the next post doesn't have to make up for it (editor 2026-12-29: never force a reference where it adds nothing;
  2027-01-01: real subjects first). The reason and the record are still asked for (E-722).
- **Leave a thread the editor can see.** The editor picked that picture because something in it moved them. Whatever route you
  take (§7d — own, heavy copy, as-is, mix, all open), aim for at least one thing a viewer would recognise from it: the composition,
  the drawing style or texture, a figure's pose, the palette treatment, the light, the mood, the world. Then go further than the
  picture did — that is the point. Record `coverTest.lineage` (one line: what carried over and what you added) and build a
  side-by-side `studio/posters/<slug>-cover/lineage.jpg` (bookmark | our cover) so the editor sees the thread. Going fully your
  own way is allowed when it is clearly the better post; say in `lineage` what the picture opened up and why the story wanted more.
- **The editor's note is a voice in the room, not an order** (editor 2026-11-28: "Claude can take inspiration from it but it can
  also reject that suggestion and craft something of its own so that I get a fresh AI creative touch … not hardbound either way
  … it should not be a robot that just does what I noted"). A bookmark's `note` (written when saved, or edited later in RM Inbox
  → Bookmarks) is the editor's idea for how to use the picture. Read it first and weigh it seriously — it is the best clue to why
  the picture was saved — then decide like an art director: take it as given, bend it, combine it with your own idea, or set it
  aside for a fresher one when today's story wants something else. Neither "always follow" nor "always differ" is the rule; the
  better post is. Never treat it as a spec to execute literally. Say which way you went and why in `coverTest.lineage`
  ("note: took / bent / set aside — because …"), so the editor sees it was heard.
- **Used means on the post.** `art use` only reserves a picture; `art settle` (run by carousel.py) marks it used if the final post
  shows it and releases it otherwise, so a replaced or set-aside picture is offered again.
The audit shows "Art lineage" as a note (◦), never a fail.
This overrides "a photo is raw material only" and "never copy a reference's subject" wherever they appear.

## 7f. Small pictures come out full resolution (editor 2026-11-28: "I am uploading images in small resolution — Claude will redevelop parts of it as high resolution as per our benchmarks?")
Bookmarks and editor art often arrive small (phone screenshots, saved thumbnails). Their size never limits the post: every post
still meets the house benchmark (1080×1350, drawn at 2× — CAROUSEL.md `supersample`). Whatever route §7d picks:
- **Every picture is used, never redrawn** (editor 2026-11-30 for photos; 2026-12-01 for drawings too, E-086: "Upscale images and
  use."): a photo, mockup, poster, print or drawing — upscale it below and use its own pixels.
- **Use the picture itself** (as-is, heavy copy, a crop of it): upscale it — the SOP is `studio/UPSCALE.md` (editor 2026-12-01:
  "Don't spend tokens going online finding something": no web hunt for a high-res original). `python3 engine/upscale.py <file> --min-short <px>`
  (Real-ESRGAN x4plus on this machine; `--lanczos` for the plain enlarge). Make both, look at a 100 % crop of each and keep the
  cleaner one: the AI sharpens edges and texture but can smear fine repeating detail (chains, lettering), then clean the artefacts.
- **Upscale not clean enough? Still no redraw** (E-086). Try in order: both upscalers and the cleaner one; a second pass on the cleaned
  result; a tighter crop shown smaller; a deliberate print finish that owns the softness (halftone / riso grain over the upscale,
  `data-lowres-ok`); a different picture. A small picture is never licence to redraw it in code.
- Gate "Picture resolution" (poster.py) fails any `<img>` the browser blows up past ×1.25; `data-lowres-ok` only for a deliberate
  pixel or halftone look. Carousel photo slides keep their ≥ 1000 px short-side gate.
- Upload the largest copy you have anyway: RM Inbox keeps up to 2000 px a side.

## 7g. Keep the editor's aesthetic — two modes, both keep the look (editor 2026-11-30, FIRM, E-079)
Editor, on the tote-bag cover redrawn as flat SVG: "The artwork I had shared was already in the best shape just the text maybe needed
to add … Just taking an idea of artwork like a girl holding the bag and drawing is not what we want to do, we want to use the same
aesthetic play and design language as well." On the redo: "This is good … This is what I wanted. Keep it like this." And: "keep the
aesthetics but make it better or make it different. like you did with Dino TV in inflation post, Red Bull Mercedes F1 artwork post,
you brought your fresh angle in those. By keeping the same visual artscape. The option should be use it in the same aesthetic manner
like you did with bag OR same aesthetic language but bring in fresh/new perspective like above 2 examples."

When a bookmark / editor picture is the cover's base (`art choose`, 60 % share), its **look is fixed**: medium, rendering, light,
texture, crop grammar, colour relationships, type mood. Only two ways to use it, chosen per post by the story (record
`coverTest.mode`):

**Mode A — `keep` (the tote bag, midday-2026-11-30).** The picture itself is the cover; we add the story layer.
- Recipe: `python3 engine/upscale.py <art> --scale 4` → remove its old text, logos, signatures (inpaint/patch, `-clean.png`) →
  frame to 1080×1350 @2× (full-bleed crop, or extend a flat ground) → `<img>` in poster.html → our words set in the picture's own
  type style where its own text was; plus only what the note asks. No props piled on a picture that already reads.
- Record `coverTest.base` (that file), `route: "as-is"`, `build: "reference"`.
- Pick it when the picture already says the story (the right object, the right mood) and only needs the words.

**Mode B — `reimagine` (Dino TV inflation, evening-2026-11-28; the F1 garage, postmarket-2026-11-27).** Same visual language,
a fresh perspective: the picture's world is kept, its subject is recast as this story's metaphor.
- Kept from the picture: medium and rendering (flat storybook figures with stripe piping and riso grain stay that; a startled
  creature-suit cartoon with arched bubble type stays that; a studio photo stays a photo), composition grammar (one-point garage,
  rivals facing off across the centre; hands-up startle under an arched word), texture, light, palette relationships.
- Made new: the subject and the scene: rivals become a bull and a bear, cars become barrels and a cracked rupee coin; the
  startled suit becomes the scared investor, the arched name becomes the figure 6.09%, a thermometer breaks the RBI's 6% ceiling.
  It should look like the same artist made a new piece for this story: better or different, never a downgrade.
- **The medium never changes, and the pixels are the picture's own** (E-086). A drawing is re-composed from its own upscaled pixels —
  crops, cut-outs, mirrored or re-arranged pieces, an extended ground, our type and data set in its label style — never redrawn in
  code (the motocross print, V-06); a photo stays photographic: our
  composite on the cleaned, upscaled photo (relight, re-prop, swap the printed object, a real photo of the story's object cut in
  with matched light), never a photo translated into flat 2D vector (bad vocabulary V-05).
- Record `coverTest.language = {"medium": "photo|illustration|3d|print|…", "kept": "<what of the look stayed>", "fresh": "<the new
  angle>"}`, `coverTest.artMedium` (the picture's medium), `coverTest.base` — the upscaled picture, required as a visible `<img>` for keep and reimagine alike (gate "Editor art kept").
- Pick it when the picture's world is right but its subject isn't this story.

**One artist, one series — every editor-art cover, not only photos (editor 2026-12-01, E-082, on the origami GST post — "the same
problem we had when we created the bag carousel post of US Tariffs").** Editor: "the carousel visual language and aesthetic is not
similar to the one it used for reference which was of Origami … It should be like the original art guy created the 2 pieces of
artwork, one we used and one which is saved. If I give too many rules to you, things will get hardcoded and then you will not have
the independence to use your own creative visual art." So the rule is a principle, not a recipe:
- Picture the artist who made the editor's piece. Every slide of this post is a **new piece by that same artist**, for this
  story: same medium, same material, same light and lens, same surface and finish, same colour relationships. What each slide shows,
  its composition and its idea are ours to invent — the hand that made it is fixed.
- **A photographed object is a photo.** Papercraft, clay, a toy, a set, a model on a cutting mat: the editor's picture is a
  photograph of a real thing, so ours must read as one — real paper fibre and creases, soft daylight, contact shadows, shallow
  focus, the same surface under it. A clean CG low-poly render of "papercraft" is a translation, not the same artist (the GST
  cover's smooth 3D pig). Use the art's own pixels (cut-outs of its folded pieces, its mat, re-arranged and relit) and/or a 3D scene
  dressed with the material (paper texture, bevelled folds, DOF, grain) that matches the photo side by side.
- **Data is made from the material:** numbers folded or cut from the same paper, bars as paper strips standing on the mat, a
  "100 squares" grid as folded tiles — never a flat chart, riso print, gradient card or a different medium beside it.
- Every slide 2…n−1 declares `medium: "editor-art"`; "Medium mix" (≥ 3 media) does not apply to such a post; gate "Same artist"
  (carousel.py). The batched review (carousel.md step 5) views the editor's picture beside `contact.jpg` and asks of each slide:
  "would the same artist have made this?" — a no is a fix.

**The whole post follows the cover (editor 2026-11-30, on the tariff redo, E-080).** A photo cover (`artMedium: photo`) sets the post's
language, not just slide 1: slides 2–8 are built from that photo and its world: crops and cut-outs of the photo itself (upscaled,
`assets/crops/`), its dyed cloth / texture as grounds, its backdrop and its colours (the colorist measures the palette FROM the photo),
the house type, studio light + grain. Never a flat code-drawn illustration beside it. Recipe that worked (india-us-tariff-25-or-17):
crop the cleaned, upscaled photo (cloth, hand, sleeve, strap, bag) → each slide uses one crop as ground or window → a soft studio
gradient + grain **under** the text (text must stay OCR-readable: a big dark photo block under small coloured text breaks the
"Follow" gate: mask the photo away from the footer) → data as sized type (numerals, lists) rather than bar charts → colorist `approve` for any accent the
photo's backdrop makes unreadable. Gate "Cover family" (carousel.py).

Either mode: the editor's note is weighed as §7e says; colour still goes through the colorist (tokens that sit in the picture's own
colours); never the picture's brand, copy or signature. Gate "Editor art kept" (engine/poster.py): mode declared; `keep` → the
cleaned picture is an `<img>` in the poster; `reimagine` → `language.kept` + `language.fresh` written and `language.medium` =
`artMedium`, and a photo picture still reaches the poster as an `<img>`.

## 7h. Famous business, public-facing leaders → their real faces (editor 2026-12-11, FIRM, E-097)
Editor: when the news is about a famous business with public-facing founders, CEOs or board members (Tata, Reliance, Birla, Zomato, Adani,
Mahindra, Paytm, Infosys…), the post uses their faces and is made around them. On evening-2026-12-10 (Tata Sons v. RBI) the cover was a
storybook garden keeper with "no real person, no likeness" and cows; Noel Tata or N Chandrasekaran was the obvious face. The rule existed
only in chat, so no agent, brief or gate carried it.
- **Who:** `studio/leaders.json` lists the groups and example faces; the leader that fits THIS story's facts (Noel Tata for the Trusts and the
  listing fight, Chandrasekaran for the operating group). Verify the current office-holder in notes.md.
- **One face or several (editor 2026-12-13: "a company has two faces or more, like an Ambani story with scions — make choices
  accordingly"):** pick by what the story is about. A business line → the person who runs it (Jio → Akash, Retail → Isha, new energy →
  Anant, the group/results → Mukesh). A story about them together (succession, heirs, a family split, a handover) → two to four faces
  in one considered frame (a row of portraits, a family-tree crop, a passing-the-baton pair), each a real photo. `python3 engine/leaders.py
  need <slug>` prints the suggestion from `studio/leaders.json` (`role`, `for` words); the artist decides. Several faces are recorded as a
  list: `leaderFace: [{person, slide, photo, source}, …]`.
- **Where:** the cover, or at least one slide, carries a real leader photo, sourced from any website, upscaled (`engine/upscale.py`), signature
  and watermark removed. The story is built around them: the cover's picture and claim are about what that person decides or faces.
- **How:** a real photo, cut-out, duotone, collage, engraving or riso pass of the photo (§7b: pixels, never a code-drawn face). Never an AI
  fake of a real person, never shown doing what they didn't (§7d still holds); the quote or position is only what the sources say.
- **Style still free:** an editor-art cover (keep / reimagine) may place the real face in its world; the photo is a creative layer, not a fence.
- **Record:** `carousel.json` → `leaderFace {person, slide, photo, source}` or `leaderFace {none: "<≥ 8-word reason>"}` (no public leader fits the
  story: a sector, a commodity, a regulator). Gate "Business face" (carousel.py) fails a post dated 2026-12-11 or later that names a listed
  group without one. Strategy files must name the face before any option is built: `poster.py concepts` stops a carousel cover whose cover-strategy.md names neither a leader from the list nor a line `No leader face: <≥ 8-word reason>` (`engine/leaders.py strategy`, E-098).

## 8. The cover drives the story (editor 2026-11-26, default for every carousel)
Editor: "the cover of the carousel should visually drive the context of news that follows. Take inspiration from the visuals provided
but make things basis the news that follows." Refined the same day, on the green-bull cover (`market-rally-nov25`): "not necessary all
the following elements will come but the visual drives the impact … overall picture should drive the context. It should be a mix,
sometime this, sometimes that."
- **The overall picture carries the context.** Seeing only the cover, a stranger knows roughly what happened and feels the tension.
  It is judged as a whole picture, not a checklist: the slides need not repeat the cover's object, and the cover need not show the
  slides' elements.
- **Literal, metaphor or a mix, and vary it.** Literal: the story's own object (the product, the two prices, the plant, the person).
  Metaphor: a symbol charged with THIS story, so it could not front another post unchanged. Exemplar: the green bull (`market-rally-nov25`).
  A bull alone says "markets went up"; the bull's horn flicking a red AI chip off the frame says "AI money got scared and ran into India".
  Mix: a symbol built from the story's own object. Don't let every cover take the same route (`poster.py check` lists the last covers' modes).
- **Fails:** a picture that is decoration, a stock market symbol with nothing of this story in it, or a reference copied with nothing of this story added (a heavy copy is fine when it is customised for the story, §7d).
- **Visuals provided = inspiration.** Reference cards, editor artwork (`studio/editor-assets/<slug>/`, the artwork shelf) and the 50-styles
  grammar set the treatment (crop, light, texture, type mood, composition), or, when it looks best, the picture itself (§7d: own · heavy copy ·
  as-is · real photo · mix). The idea comes from this news. Write one line per reference: what it lent and what is ours. Replicate mode (AGENTS.md) still swaps in our subject, words and data.
- **Record** (audits "Cover drives the story" in `engine/carousel.py`, "Cover story" in `engine/poster.py`: the fields are present; the
  judgement is the 3-second test):
  ```json
  "coverTest": {…, "story": {"news": "AI money fled US tech and landed in Indian stocks; the Sensex rose 1,502",
                             "shows": "a giant green bull's head, horn flicking a red AI chip off the frame",
                             "mode": "metaphor", "why": "bull = the rally, the flicked chip = the AI scare it shrugged off"},
                   "inspiration": [{"ref": "<card id | editor file>", "took": "riso cut-out, two inks", "ours": "the bull + the AI chip, from the story"}]}
  ```
  `mode` is `literal`, `metaphor` or `mix`. `inspiration[]` is required when a reference or editor visual was used.

## 8b. Both routes: abstract and direct (editor 2026-11-29, on the two Kalyan Jewellers covers)
Editor: "the peacock was good, I had liked the creativity of that. It was abstract from the news but was unique creativity. We should
do such designs as well, along with such direct creativity as well of salesman in the image."
- **Abstract** (`mode: metaphor`): a symbol nobody else would draw, charged with THIS story, one step removed from the news.
  Exemplar: `evening-2026-11-29-cover`, a giant tarnished-brass temple-jewellery peacock bowing its neck to the ground (gold fell),
  dropping one lit sapphire into a tiny figure's hand (the jeweller's rise). Unique beats obvious: never a stock bull, arrow or coin pile.
- **Direct** (`mode: literal | mix`): the story's own character or object doing the story. Exemplar: `evening-2026-11-29-v2-cover`,
  a loupe-eyed jeweller holding the shrunken gold biscuits and the tower of rupee notes at one height, to scale (made before 2026-12-01 in code; today it would be a photographed or 3D jeweller — §7b, E-086).
- **Both belong, and they alternate**: never three carousel covers in a row on one side (gate "Cover route" in `engine/poster.py`;
  `poster.py check` prints the last routes). Each is judged by the 3-second test and by being unique, not by which side it is on.

## 9. Slide 3 brings the cover's character back (editor 2026-11-28, on evening-2026-11-28)
Editor, verbatim: "the 3rd slide visual rule needs to be better like cover art. Now it comes generic. Make a rule that a character or
signature thing shown on cover art comes back in 3rd slide, not in the same pose or something but in a different way, maintaining
the contextual manner."
- Slide 3's signature art is made like the cover (the poster-artist, the cover's style and world), not a generic background
  texture: the cover's character, mascot or signature object returns.
- **Different, not repeated:** a new pose, angle, scale or action — never a copy or crop of the cover. The thermal dino who jumped
  back from the thermometer on the cover now, say, holds the RBI's rulebook up against the heat, or peers at the 7 Oct date.
- **In context:** what it does acts out slide 3's own point (its text), so the art and the words tell the same beat.
- The text still reads first (open space, scrim or plate), and there is no arrow (CAROUSEL.md § Slide 3).
- Declare `coverEcho {"element": "the dino-suit investor", "cover": "hands up, leaping back", "s3": "…", "context": "…"}` on slide 3;
  gate "Follow on slide 3" checks it is there and that the pose differs.
- **The character returns, the shape doesn't** (editor 2026-11-30): slide 3 is the one place the cover's world comes back. Its
  props that are round — the sun, a coin, a dial — do not travel to slides 2, 4…N or the follow slide; carry the idea in a new shape
  there (VISUAL-MATRIX §3 "Carry the idea, never the shape", gate "Round shapes").

## 10. Creative independence: the data becomes a world (editor 2026-11-29, FIRM)
Editor, verbatim, on the market-top5-nov26 cover (the Nifty as a floating city under a glass ceiling marked 26,000, the IT tower's
flag stopping 25 points short, SOLD/SALE tags and an oil drop as the day's other stories): "empower our workflows that they can
independently create such visuals both in terms of thinking and visual independence to pursue these. They were not prompted from
my side but it went to make it itself." Exemplar: studio/exemplars/market-top5-nov26-cover.md. Published; 343 views, 43 likes, 3 shares.

**The artist does not wait for a prompt, a reference or a bookmark to have the idea.** Every cover (and slide-3 art) starts from
the story's own numbers and structure and invents a world where they are physical:
1. **Place:** what is the market / company / reader's money in this picture? (an island-city, a jeweller's tray, a dam, a scale)
2. **Number as a thing:** the headline number becomes an object you can measure by eye: a level is a glass ceiling, a fall is a
   water line, a gap is a bracket, a split is two stacks to scale. The picture alone says the claim.
3. **Props:** the other stories of the day become small objects in the same world (tags drifting off, an oil drop, a bouncing bar),
   never a list. One world, one focal point.
4. **Medium is a free choice:** flat vector, isometric, paper-cut, 3D (three.js), engraving, a code-drawn face — whatever makes this
   world read fastest and look best; the house rules hold (colorist's palette, type ladder, two-source facts, one focal point).
5. **Three concepts, one from the story alone:** `concepts[]` with at least one `"from": "story"` (no reference, no bookmark, no
   editor visual); references and the editor's art inform the treatment, never replace the thinking. Keep the strongest by the
   3-second test and "does the picture alone tell the headline?".
6. **Write the world:** `coverTest.world` {place, number, props, headline}. Gate "Data becomes a world" (engine/poster.py, covers
   first rendered from 2026-11-30).
The same independence applies to every slide's art (studio/SHAPES.md §4: art carries a fact) and to unattended runs (pre-market,
post-market, deep dives): no editor input is needed to make the post's best picture.

## 11. Two cover options — the editor chooses (editor 2026-12-04, FIRM; supersedes the 2026-12-01 three options × 3 slides)
Editor 2026-12-01: "you should give me 3 options … same artstyle … same artstyle different palette … Wild creative". Editor 2026-12-04
("Go with your two-cover plan"): measured on midday-2026-12-04 the three-option step alone cost 35 % of a Claude session (concepts ≈ 6 %,
palette ≈ 11 %, building the options ≈ 18 %); the losing option's three stills were pure waste. From 2026-12-04 every cover (carousel,
pre/post-market, deep dive, poster) comes as **two covers, nothing else**, in `studio/posters/<slug>/concepts/` (`poster.py concepts`,
RM Inbox → Studio → Cover options):
- **a · same art** — the editor's artwork / the taste sheet's style, kept or reimagined from its own upscaled pixels (§7g, §7e).
- **c · wild** — a wild creative idea of our own for this story, any pixel medium (photo, archive print, riso/engrave/collage, 3D,
  shader, the editor's art used radically). Never SVG/canvas illustration (§7b).
No `new-palette` option and no slide 2/3 stills before the pick (`concepts.json` kinds are exactly `same-art` + `wild`, no `slides`;
`poster.py concepts` fails otherwise). One palette from the colorist (a short brief: reshape 1–3 library palettes, no second palette).
Then `python3 engine/carousel.py <slug> --options` and `jobs.py block <job> "COVER OPTIONS <slug>: …"` — the run stops. The pick (the
editor's tap, or the studio's pick after 60 min — `jobs.py autoqueue`) arrives as build-now revise "Cover option <id>" and the run continues:
1. **Opus (cover and palette):** creates the two slide 1 options and chooses their shared palette in the same call. Saves
   `cover-strategy.md` with the visual direction for fresh infographics and backgrounds tied to each option.
2. **Sol:** finishes the chosen cover from the saved option, shoots its loop and makes every slide and visual after the cover
   in that direction. Sol also handles slide revisions and reuses the saved palette.

Picks are in `studio/cover-picks.jsonl`. The previous two-cover workflow was budgeted at ≈ 26% of a Claude session,
after the older workflow used ≈ 45%. Measure the new one-call workflow against the same Claude session window.

**No box behind "Swipe →"** (editor 2026-12-09, E-092): the carousel's footer sits straight on the picture. Never a plate, pill or scrim under it; keep the picture's bottom-right calm in the Seedream prompt and use the colorist's most legible approved ink for `chromeColors.swipe`. Gate "No box behind Swipe".
