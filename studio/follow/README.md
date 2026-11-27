# The follow call: on slide 3 AND the last solo slide (from 2026-11-27)

Editor 2026-11-25, verbatim: "implement a rule nowonwards that follow ruppe mehcnaics as the last solo slide. … Also come up with
new creatives on why to foloow us, for latest capital kmarket upts, latest foresightns, for anything big hanppening etc. make a rule."
(It grew out of the APL Apollo carousel, whose last slide carried "Follow Rupee Mechanics for such foresights in advance.")

## Slide 3 (editor 2026-11-27) — in addition to the rules below

**A nudge, once:** slide 3's follow line is a subtle footer (tag size, bottom quarter, the colorist's footer accent) — never a bold box or pill — plus "Follow us here" with the arrow ending where Instagram shows Follow (header, x 0.25–0.60, top edge). Gates "Follow accent", "Follow arrow placement".

Editor 2026-11-27: "Follow Rupee Mechanics should come on 3rd as part of other text in a contrasting accent, then an individual slide should also be coming at the end. That's the rules."

Editor, verbatim: "now onwards will have 2 signature art: one on the cover, and the next one the 3rd slide with follow us coming there as well, with an arrow towards where the follow button is when the page is unfollowed; the 3rd slide art comes in the background in a way the regular text is visible and it complements it".

- The follow call moves to **slide 3**, which becomes the post's **second signature art** (`slot: signature-follow`): the slide keeps its own story text, the signature artwork sits in the background and complements it, and the follow line (this library, `follow` id, same rotation) + **"Follow Rupee Mechanics"** sit on it with an **arrow pointing up toward the top-left**, where Instagram shows *Follow* beside the page name for viewers who don't follow us (`followArrow`).
- **Rules 1–6 below all still hold**: the post still ENDS on the solo follow slide, receipt second-last (Editor 2026-11-27, on trump-tariff-exporters: "the last slide is not of follow rupee mechanics one, why that. Make one rule around it so it doesn't get missed."). The follow call appears twice: slide 3 (with its story, figures allowed there) and the solo last slide (no figures).
- **Gate "Follow visible"**: OCR reads "Follow Rupee Mechanics" off the rendered slide 3 and last slide — the spec alone is not proof.
- carousel.json, the gate and an example: engine/CAROUSEL.md § Slide 3.

## Bad-taste vocabulary — never again (editor 2026-11-27, gold-rebound)

Editor, verbatim: "Not liking the visuals of follow on slides. Dont modify it but change that altogether. remmeber this as bad taste vocabulary".
These follow treatments are rejected as a *look*; the rules above (slide 3 nudge, pointer to the Follow button, solo last slide) still hold,
but each post invents a new visual for them from its own world. Changing a colour or a curve of one of these is not a new design.
- ✗ "Follow us here" in a small label beside a hand-drawn curved swoosh arrow that flicks up to the header (slide 3).
- ✗ The follow nudge as a plain accent sentence footer under the body ("Follow Rupee Mechanics: markets move every day, we explain why.").
- ✗ The solo follow slide as: follow line in heading type, then "Follow Rupee / Mechanics" stacked two lines in a big accent display face,
  then a sub line, over a dark ground with a decorative motif strip (the gold chain catenary).
- ✗ The same follow kit repeated post to post (label + arrow + sentence). A follow call is an object of the post's world
  (gold-rebound: a jeweller's tag, a minted coin), the pointer part of that object.
Also rejected the same day: Boska (fine high-contrast display serif) as the headline face (PLAYBOOK T61).

## The rule
1. **Every carousel ends on a solo follow slide.** The last slide does one job: give the viewer a reason to follow
   Rupee Mechanics. No figures, no receipt tiles, no story recap: one line from `lines.json` (head + sub) and the brand.
2. **The receipt moves to second-last** (`receipt: true`): the whole story in one savable frame, then the follow slide.
   The old "CTA on the second-last slide" (COVER-PLAYBOOK §3) is replaced by this.
3. **Reels end the same way.** The trailer bar already closes on a Rupee Mechanics follow screen (TRAILER-PLAYBOOK, Nvidia v8).
   Pick its line from this library too.
4. **One line per post, rotating.** `python3 engine/follow.py suggest <slug>` ranks lines for the story (deal, results, IPO, macro,
   price move, global, commodity, sector); after the editor accepts the post, `python3 engine/follow.py record <slug> <id>`. A line
   rests 8 posts. The editor adds lines to `lines.json`; Claude may propose new ones (same voice rules) in the post's storyboard.
5. **It looks like the post, not like a template.** Same palette (colorist's `color.json`), same type pair, same visual inventory
   (glass card, poster light, the post's medium); the brand name is the largest thing on it. The follow line is the hero, the
   sub line sits under it at body size, then "Follow Rupee Mechanics" as the action.
6. **Voice:** plain Indian English, sentence case, no caps, no letter-spacing, ≤ 24 words in all. Reasons to follow are what we
   actually do: daily capital-market updates, foresights (read the move early), the big days explained, every figure from two
   sources, no jargon. Never promise returns, tips, calls or guaranteed predictions (SEBI finfluencer rules).

## carousel.json
```json
{"type": "end", "slot": "signature-return", "component": "CTA", "follow": "foresight-risk",
 "line": "Spot the risk before the price does.", "cta": "Follow Rupee Mechanics for foresights on the stories that matter.",
 "copy": ["Spot the risk before the price does.", "Follow Rupee Mechanics for foresights on the stories that matter."]}
```
The slide before it carries `"receipt": true`.

## The gate
`engine/carousel.py` audit **"Follow slide"**: last slide is `end` with a `follow` id from `lines.json` that is not resting, carries
"Follow Rupee Mechanics", has no ₹/%/figures, ≤ 24 words, and is not itself the receipt; "Carousel framework" wants the receipt on
the second-last slide. Posts made before the rule (us-stocks-3-risks, balrampur-chini-pla-plant, pharma-us-pricing-edge,
apl-apollo-tata-steel) are exempt (`FOLLOW_GRANDFATHERED`).

## The lines (24, in `lines.json`)
| theme | examples |
|---|---|
| capital market updates | "Markets move every day. We explain why." · "One big market story, every day." · "Missed today's market? A few slides, and you're caught up." |
| foresights | "Read it before the market does." (+ "for such foresights in advance", the editor's) · "Read the next move early." · "Spot the risk before the price does." · "Know the story before the crowd does." |
| anything big happening | "Something big just hit the market?" · "Big news. Clear numbers. No noise." · "When markets shake, we show the numbers." |
| by story type | price move · deals · results · IPO · RBI/Fed/Budget · global · commodities · sectors |
| trust and voice | "Two sources for every number. Always." · "Your portfolio deserves the full story." · "Finance, without the jargon." · "Save this. Then follow for the next one." |
