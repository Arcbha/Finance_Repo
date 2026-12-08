# Bad visual vocabulary

Visual moves the editor has named **bad taste**. Never used again in any pipeline (carousels, posters, reels, pages), not even
modified: changing a colour, a curve or a size of one of these is not a new design. Every agent that designs a visual
(poster-artist, director and section directors, builder, broll-artist, colorist, Claude Code) reads this file before designing.

**What goes here, and what doesn't (editor 2026-11-27: "make a bad visual vocabularly and not all rejections goes there"):**
only a visual the editor explicitly marks as bad taste ("remember this as bad taste vocabulary", "bad taste", "never this look
again"). An ordinary rejection or fix of one post ("change the font", "move this", "not this one") is NOT an entry: it is fixed in
that post and, if it teaches a rule, goes to PLAYBOOK / the error log as usual. When unsure, don't add it; ask.

Each entry: what the look is · where it was used · the editor's words · the date.

## Entries

### V-01 · The follow kit (2026-11-27, gold-rebound)
Editor, verbatim: "Not liking the visuals of follow on slides. Dont modify it but change that altogether. remmeber this as bad taste vocabulary".
- ✗ A small "Follow us here" label beside a hand-drawn curved swoosh arrow that flicks up to the header (carousel slide 3).
- ✗ The follow nudge as a plain accent sentence footer under the body ("Follow Rupee Mechanics: markets move every day, we explain why.").
- ✗ The solo follow slide as: follow line in heading type, then "Follow Rupee / Mechanics" stacked on two lines in a big accent
  display face, then a sub line, over a dark ground with a decorative motif strip (e.g. a chain catenary).
- ✗ One follow kit repeated post to post (label + arrow + sentence).
- Instead: the follow rules (studio/follow/README.md: slide 3 nudge, a pointer to Instagram's Follow button, the solo last slide)
  still hold, but each post invents its follow call as an object of its own world (gold-rebound: a struck bullion coin; a jeweller's tag).
- Checked by: engine/carousel.py `follow3_problems` (gate "Follow on slide 3").

### V-02 · Full-bleed hot magenta slide with dark text (2026-11-28, evening-2026-11-28 slide 5)
Editor, verbatim: "5th slide's pink slide is so bad at contrast, readability and in general bad colour choice/shade".
- ✗ A whole slide flooded in a saturated electric magenta/ultraviolet (#D63CFF-like) ground, with near-black type and dark bars on it.
- ✗ The post's glow accent promoted to a full-slide ground for a "wild" inversion.
- Instead: the glow accent stays a glow (a spot, a line, a number); a WILD slide changes form, not by pouring the accent over the
  whole frame. Body text sits on a calm ground with ≥ 7:1 contrast.
- Checked by: the colorist (`check`), and engine/color_check.py.

### V-03 · The drawn arrow to the Follow button on slide 3 (2026-11-28, evening-2026-11-28)
Editor, verbatim: "stop showing arrow in 3rd slide now onwards esp this long".
- ✗ Any drawn arrow, ruler line or pointer climbing to Instagram's Follow button, especially a long one across the slide.
- Checked by: engine/carousel.py gate "No follow arrow".

### V-04 · Navy / violet-blue velvet as the whole post's ground (2026-11-29, evening-2026-11-29 v3)
Editor, verbatim: "its violet blue was v bad" (on the Kalyan Jewellers v3 cover and slides: navy-to-violet velvet curtains, royal
blue glows, a blue-violet peacock body).
- ✗ A post bathed in navy → violet-blue velvet (curtain folds, blue light shafts) as its ground, with royal-blue / periwinkle glows.
- ✗ The same blue-violet family carried slide after slide as the "luxury" tone.
- Instead: a refreshing tone from the palette library (studio/palettes, Coolors seeds), reshaped for the story; jewel colours used
  as accents on a fresher ground, never a violet-blue wash.
- Checked by: studio/palettes/shelf.json verdict "wrong" (engine/palette_seeds.py check: accent + ground within ΔE 10 fail) and the colorist.


### V-05 · Flat 2D vector redraw of the editor's photo — SVG people and hands (2026-11-30, midday-2026-11-30 cover v1)
Editor, verbatim: "THe visual is so bad its same flat 2D hand drawn type of illustration which we wants to stop. The artwok I had shared was already in the best shape just the text maybe needed to add. See the hands you have drawn are actaully shitty. Just taking an idea of artwork like a girl holding the bag and draing is not what we wnat to do, we want to use the same aeasthic play and design language as well."
- ✗ A flat-fill SVG person: headless torso as one flat shape, a stick-straight flat arm, a hand made of rounded-rect "fingers".
- ✗ An editor photo or mockup (a real tote, a real model, real light and cloth) translated into flat 2D vector — same subject, the aesthetic thrown away.
- ✗ Props added to "tell the story" on top of a picture that already told it (towel, collar, customs sticker on the tote).
- Instead (COVER-PLAYBOOK §7g): mode `keep` — the editor's picture itself, upscaled, old text/marks removed, our words in its own type language; or mode `reimagine` — the same medium and visual language with a fresh angle, made from the picture's own pixels (photo or drawing alike — never redrawn in code since 2026-12-01, V-06).
- Checked by: engine/poster.py gate "Editor art kept" (E-079).

### V-06 · Any figure drawn in SVG or 2D canvas — the editor's printed illustration rebuilt as flat vector (2026-12-01, postmarket-2026-12-01 cover, rated wrong)
Editor, verbatim: "Is it not the same 2d flat art? Where are coming back and back to this." Then: "Can we stop svg illustration totally. Upscale images and use."
- ✗ The editor's printed editorial illustration (halftone bar faces, real perspective, painted dust, detailed riders on white paper)
  "reimagined" as code: flat gradient bars on indigo and a block-shaped SVG/canvas motocross rider — the idea kept, the look thrown away.
- ✗ Any character, person, face, hand, animal, vehicle, prop or scene drawn with SVG paths or 2D-canvas calls, on a cover, a slide-3
  signature or any slide — even "in the picture's own style". Code never draws the picture.
- ✗ A 246 px bookmark taken as licence to redraw instead of upscaling.
- Instead: pictures are pixels — the editor's art upscaled (`engine/upscale.py`) and used (keep, or reimagine from its own crops and
  cut-outs), real photos, archive prints, engraving/riso/collage passes over photos, 3D (stage3d) or shaders. Code builds type,
  layout, light, grade, motion and furniture (rules, pills, ticks ≤ 24 shapes); charts only on `medium: chart` slides.
- Checked by: gate "No SVG illustration" (poster.py + carousel.py, floor) and "Editor art kept" (base `<img>` required for keep and
  reimagine) — E-086.

### V-07 · Parallax / cut-out motion on the cover loop (2026-12-08, premarket-2026-12-08 · postmarket-2026-12-07 · premarket-2026-12-07)
Editor, verbatim: "We don't want parallax or something. We want some actual motion in the objects."
- ✗ The ground or a reflection sliding and wobbling as a block under a still car (the oil cover: "the ground is weirdly shaking").
- ✗ Strips of a photo sliding up while the rest stays — the person rises, half the laptop is left behind, a white gap opens.
- ✗ A rectangle cut out of the picture and moved or darkened, showing a dark square behind the object (the closing bell).
- ✗ Layers drifting at different speeds as "depth"; any crop of the flat picture translated.
- Instead (SHAPES §5, E-090): the objects act. The engine idles and the body shudders, a wisp of exhaust smoke, one glint crosses the
  windscreen; the person types and the screen light flickers; the two bell halves swing in, strike, and rebound apart. Seedance
  animates the picture itself; code moves only parts generated on their own over a clean plate.

