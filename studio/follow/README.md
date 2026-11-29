# The follow call: on slide 3 AND the last solo slide (from 2026-11-27)

Editor 2026-11-25, verbatim: "implement a rule nowonwards that follow ruppe mehcnaics as the last solo slide. … Also come up with
new creatives on why to foloow us, for latest capital kmarket upts, latest foresightns, for anything big hanppening etc. make a rule."
(It grew out of the APL Apollo carousel, whose last slide carried "Follow Rupee Mechanics for such foresights in advance.")

## Slide 3 (editor 2026-11-27) — in addition to the rules below

**A nudge, once:** slide 3's follow line is a subtle footer (tag size, bottom quarter, the colorist's footer accent) — never a bold box or pill — plus "Follow us here" with the arrow ending where Instagram shows Follow (header, x 0.25–0.60, top edge). Gates "Follow accent", "Follow arrow placement".

Editor 2026-11-27: "Follow Rupee Mechanics should come on 3rd as part of other text in a contrasting accent, then an individual slide should also be coming at the end. That's the rules."

Editor, verbatim: "now onwards will have 2 signature art: one on the cover, and the next one the 3rd slide with follow us coming there as well, with an arrow towards where the follow button is when the page is unfollowed; the 3rd slide art comes in the background in a way the regular text is visible and it complements it".

- The follow call moves to **slide 3**, which becomes the post's **second signature art** (`slot: signature-follow`): the slide keeps its own story text, the signature artwork sits in the background and complements it, and the follow line (this library, `follow` id, same rotation) + **"Follow Rupee Mechanics"** sit on it with an **arrow pointing up toward the top-left**, where Instagram shows *Follow* beside the page name for viewers who don't follow us (`followArrow`).
- **Rules 1–6 below all still hold**: the post still ENDS on the solo follow slide, the closing + CTA slide second-last (no summary/receipt slide — editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required") (Editor 2026-11-27, on trump-tariff-exporters: "the last slide is not of follow rupee mechanics one, why that. Make one rule around it so it doesn't get missed."). The follow call appears twice: slide 3 (with its story, figures allowed there) and the solo last slide (no figures).
- **Gate "Follow visible"**: OCR reads "Follow Rupee Mechanics" off the rendered slide 3 and last slide — the spec alone is not proof.
- carousel.json, the gate and an example: engine/CAROUSEL.md § Slide 3.

## Bad visual vocabulary
The rejected follow looks (label + swoosh arrow, plain sentence footer, stacked "Follow Rupee / Mechanics" end slide) are entry V-01 of `studio/BAD-VISUAL-VOCABULARY.md`: the rules here still hold, the look is invented per post.

## The rule

**The line fits the story** (editor 2026-11-29: "Why tata news had this as the last image text. Ipo has what relevance to the tata story. Always mention a text which has a relevance to story; in case not, then mention for such stock market news follow Rupee Mechanics to stay ahead"): on slide 3 and on the solo last slide, the follow line shares a theme tag with THIS story (`python3 engine/follow.py suggest <slug>` lists only lines that fit; "any" alone is not enough). When none fits, use `stay-ahead` — "For stock market news like this, / follow Rupee Mechanics to stay ahead." — which never rests. Gates "Follow slide" / "Follow on slide 3" (E-073).
1. **Every carousel ends on a solo follow slide.** The last slide does one job: give the viewer a reason to follow
   Rupee Mechanics. No figures, no receipt tiles, no story recap: one line from `lines.json` (head + sub) and the brand.
2. **Closing + CTA second-last** (`cta`), then the follow slide. **No summary / receipt slide** from 2026-11-27 (editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required"); 2025-11-25 → 11-27 posts had a receipt there.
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
The slide before it carries the closing line + `"cta"` (no `"receipt"` slide).

## The gate
`engine/carousel.py` audit **"Follow slide"**: last slide is `end` with a `follow` id from `lines.json` that is not resting, carries
"Follow Rupee Mechanics", has no ₹/%/figures, ≤ 24 words, and is not a receipt; "Carousel framework" wants the closing + CTA on
the second-last slide and no summary/receipt slide (`RECEIPT_GRANDFATHERED` exempts earlier posts). Posts made before the rule (us-stocks-3-risks, balrampur-chini-pla-plant, pharma-us-pricing-edge,
apl-apollo-tata-steel) are exempt (`FOLLOW_GRANDFATHERED`).

## The lines (24, in `lines.json`)
| theme | examples |
|---|---|
| capital market updates | "Markets move every day. We explain why." · "One big market story, every day." · "Missed today's market? A few slides, and you're caught up." |
| foresights | "Read it before the market does." (+ "for such foresights in advance", the editor's) · "Read the next move early." · "Spot the risk before the price does." · "Know the story before the crowd does." |
| anything big happening | "Something big just hit the market?" · "Big news. Clear numbers. No noise." · "When markets shake, we show the numbers." |
| by story type | price move · deals · results · IPO · RBI/Fed/Budget · global · commodities · sectors |
| trust and voice | "Two sources for every number. Always." · "Your portfolio deserves the full story." · "Finance, without the jargon." · "Save this. Then follow for the next one." |

## 2026-11-28 · no arrow, the cover's character on slide 3 (editor, on evening-2026-11-28)
"Stop showing arrow in 3rd slide now onwards, esp this long." Slide 3 has no arrow, pointer or ruler toward Instagram's Follow
button: the follow call is the accent line in the slide's text only (gate "No follow arrow"). Slide 3's art brings back the
cover's character in a new pose, in context (COVER-PLAYBOOK §9).
