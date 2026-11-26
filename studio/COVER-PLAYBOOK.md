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
| 2 | **Make it big** | readable on a phone at arm's length: the claim's largest line ≥ 120 px on the 1080 canvas, the claim ≤ 10 words | `coverTest.typePx` ≥ 120 · words ≤ 10 |
| 3 | **Contrast is king** | dark ground + bright type (or the reverse); never mid-tone on mid-tone | `coverTest.contrast` ≥ 7 (measured ratio of claim type on its ground) |
| 4 | **Claim, not topic** | "Three US buyers are squeezing India's drugmakers" provokes; "Indian pharma exports" describes | the title has a verb; `coverTest.claim` true |
| 5 | **Leave a gap** | tease the answer, never give it away: the cover opens the question slide 2 starts to answer | `coverTest.gap` (the open question, in one line) |
| + | **Tension word** | one word that bites: squeezing, costing, nobody, quietly, before, killing, mistake… | a tension word in the title (list in carousel.py, or `coverTest.tension`) |
| + | **One focal point** | one object or one number owns the frame; everything else is quiet. **A stranger must name it in one second**: an everyday object (a capsule, a pill strip, a rupee note), never a specialist one (a lathe chuck "is not making sense", editor 2026-11-18). Who is doing what is labelled on the object ("US buyer" on each jaw) | `coverTest.focal` (what it is, in plain words) |
| + | **Drive the story** (editor 2026-11-26) | the cover's picture IS the news that follows: its focal object, scene and number come from this story (the company, its product, the deal, the mechanism slides 2+ explain), so a stranger who sees only the cover knows what the post is about. Reference visuals the editor provides are inspiration for the grammar (light, crop, treatment, type mood), never the subject: rebuild the idea from this story's facts (§8) | `coverTest.story` (`news`, `shows`, `anchor[]`) · `coverTest.inspiration[]` when a reference was used |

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
| 3 … n-2 | delay + deliver: one idea a slide, end each mid-thought | completion | BODY 1/2/3 + rehooks (wild, explainer, proof) |
| 2nd-last | **the receipt** (from 2026-11-25): the whole story compressed into one savable, shareable frame | saves, shares | `receipt: true` (a soft save/send line allowed) |
| last | **the solo follow slide** (editor 2026-11-25): one reason to follow Rupee Mechanics, nothing else | follows | `end` + `follow` line id, studio/follow/README.md |
This refines SCRIPT-RULEBOOK §8. **From 2026-11-25 (editor: "follow ruppe mehcnaics as the last solo slide"):** the receipt is second-last and the last slide is the solo follow slide (studio/follow/README.md, audit "Follow slide"); posts made before that keep the old order.

## 4. The 3-second test (5/5 or don't post)
Can a stranger read it involuntarily (big enough)? · Is there ONE focal point? · Is it a claim, not decoration? · Under 10 words? ·
Would YOU stop scrolling? Scored in the storyboard's `## Cover test` and in carousel.json `coverTest.score` (must be 5).
Reposting with a better cover is always allowed.

## 5. carousel.json
```json
"coverTest": {"oneThing": "…", "typePx": 132, "contrast": 12.4, "claim": true, "gap": "…", "tension": "squeezing",
              "focal": "one glossy capsule, three-quarter view", "heroShare": 40, "style": "product-hero poster", "score": 5}
```
Slide-level (from 2026-11-25): the second-last slide has `"receipt": true`; the last slide is `end` with `"follow": "<line id>"` (studio/follow/lines.json).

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

## 8. The cover drives the story (editor 2026-11-26, default for every carousel)
Editor: "the cover of the carousel should visually drive the context of news that follows. Take inspiration from the visuals provided
but make things basis the news that follows."
- **Start from the slides, not the references.** Before any concept, write the news in one line (what slides 2+ say) and pick the
  cover's focal object from it: the company's own product, the deal's two prices, the factory, the person, the mechanism slide 3 draws.
  A generic market picture (bull, candles, rupee rain) that could front any story fails.
- **Context in one glance.** The cover shows *what* the story is about and *where the tension sits*; the slides answer *why* and *how
  much*. The cover's subject, number and tension word reappear in the slides that follow (the gap opens on the cover, slide 2 starts
  closing it).
- **Visuals provided = inspiration.** Reference cards, editor artwork (`studio/editor-assets/<slug>/`, the artwork shelf) and the 50-styles
  grammar set the treatment (crop, light, texture, type mood, composition). The object, words, figures and scene are rebuilt from this
  news. Write one line per reference: what it lent (grammar) and what is ours (from the story). Replicate mode (AGENTS.md) still swaps
  in our subject, words and data.
- **Gate** (`engine/carousel.py` "Cover drives the story", `engine/poster.py` "Cover story"):
  ```json
  "coverTest": {…, "story": {"news": "Tata Steel pays ₹2,100 a share for a stake in APL Apollo",
                             "shows": "a steel tube tagged ₹2,100 beside a ₹1,478 market price tag",
                             "anchor": ["APL Apollo", "₹2,100"], "slides": [2, 3]},
                   "inspiration": [{"ref": "ig-DfTr86vkwrr", "took": "object-as-poster, tone-on-tone light", "ours": "the steel tube and the two prices"}]}
  ```
  Every `anchor` (the story's subject, a key figure: 1–3 terms) must appear on the cover (title, kicker, sub or `shows`) AND in the
  slides that follow. `inspiration[]` is required when a reference or editor visual was used; each entry names `took` and `ours`.

