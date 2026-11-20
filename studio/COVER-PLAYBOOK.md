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

## 2. Hook formulas (fill the blank with the story; keep the four S's of SCRIPT-RULEBOOK §3)
- Curiosity: "Nobody talks about ___", "The ___ mistake you don't know you're making", "___ explained in one carousel".
- Contrarian: "Stop doing ___. Do ___ instead.", "___ is overrated. Here's what works.", "Everything you learned about ___ is outdated."
- Proof and numbers: "___% of ___ fail because of one thing", "How ___ went from ___ to ___".
- Fear and mistakes: "Your ___ isn't bad. Your ___ is.", "This ___ is silently costing you ___."
- Our markets version: the claim is about the viewer's money or a company they know, and names the tension ("₹2,400 crore spent, nothing sold yet").

## 3. The carousel framework (every slide has ONE job)
| Slide | Job | Measures | Our mapping |
|---|---|---|---|
| 1 | open a loop: create the itch, never finish the thought | swipe rate | HOOK (cover, the `signature`) |
| 2 | **the densest slide**: deliver the first payoff fast, treat it as a second cover | dwell time | LOCK-IN as `data` or `proof` |
| 3 … n-2 | delay + deliver: one idea a slide, end each mid-thought | completion | BODY 1/2/3 + rehooks (wild, explainer, proof) |
| 2nd-last | **the CTA**: send / save / follow / comment keyword (people leave on the last slide, so ask here) | comments | the meme slide's foot or its own slide: `cta` on that slide |
| last | **the receipt**: the whole story compressed into one savable, shareable frame, plus the brand and Follow | saves, shares | `signature-return` + end card, `receipt: true` |
This refines SCRIPT-RULEBOOK §8: the CTA moves to the second-last slide; the last slide is the receipt (closing line + the story in one frame + brand/Follow).

## 4. The 3-second test (5/5 or don't post)
Can a stranger read it involuntarily (big enough)? · Is there ONE focal point? · Is it a claim, not decoration? · Under 10 words? ·
Would YOU stop scrolling? Scored in the storyboard's `## Cover test` and in carousel.json `coverTest.score` (must be 5).
Reposting with a better cover is always allowed.

## 5. carousel.json
```json
"coverTest": {"oneThing": "…", "typePx": 132, "contrast": 12.4, "claim": true, "gap": "…", "tension": "squeezing",
              "focal": "the chuck gripping the pill dial", "style": "constructivism", "score": 5}
```
Slide-level: the second-last slide has `"cta": "…"`; the last slide has `"receipt": true`.

## 6. Poster anatomy (learned from the editor's reference ig-DfTr86vkwrr, "How to fix a boring design", 2026-11-19)
The "after" frames share one anatomy. Learn it; never copy a layout.
- **One dominant headline**: 2–3 lines at the hero size, heaviest weight, tight leading (≈ .9), one face. A small lead-in line above it
  (body size, bold) may carry the subject so the headline can be the tension ("India's drugmakers are being / *Squeezed* …").
- **Supporting copy clearly smaller** (body size), grouped tight under the headline; then a gap; then the action.
- **The key number on a sticker badge** (a circle or burst, rotated a few degrees, in the accent colour) touching the hero object:
  the one thing the eye finds second.
- **One action pill** (cream/white, an arrow): "Swipe to see how →". Small, but obviously tappable-looking.
- **Colour**: one saturated ground (lit as a gradient, never flat) + one accent that pops off it + the type colour. No mid-tones.
- **Hero image**: oversized, close-cropped by two frame edges, on a diagonal, lit like a product shot; type and image sit in clear
  zones (type left/top, object right/bottom) and may touch, never fight.
- Group → gap → group: headline group, the badge on the object, the action. Breathing room is part of the hierarchy.

## 7. The grid thumbnail (2026-11-20, E-041)
Instagram shows slide 1 in the profile grid, and for a video its first frame (no choice). So the cover is a STILL of the finished poster
(`"clip": {"src": …, "frame": <the held final frame>}`), or a video that opens on the finished poster. The grid crops to 3:4 (34 px a side):
aim to keep cover text ≥ 72 px from the left/right edges; closer than 54 px (under 20 px of air after the crop) fails. Audit "Grid thumbnail" measures the burnt-in text.
