# POSTERS — the poster-artist's taste memory

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References point a direction to grow in,
never a fence: learn the grammar, then make something the references never showed. Replicate mode (AGENTS.md, editor
2026-11-24) is the one exception, and only when the editor asks for it.

Owner: the **learner** edits this file on `/rate` of a poster (evidence counts) and in `/consolidate`. The **poster-artist**
reads it in full before every poster (it stays ≤ 150 lines). The studier writes poster grammar into reference cards (tag `poster`);
lessons arrive here only once they show up in a poster we made.

Status: **firm** = 2+ confirmations (a rated poster ≥ 4, or the editor said so) · **candidate** = 1 · **demoted** = contradicted.
Format: `P<n> [status, evidence] rule — why (source)`.

## 1. Grammar (what makes a poster stop the thumb)
- P1 [candidate, 1] **One subject, one light.** Black the subject out and light only the part that carries the emotion (the centre
  of the face); everything else falls to the ground colour or to black. — nvidia-real-doomsday
- P2 [candidate, 1] **Type behind the subject.** Giant display type sits behind the figure so the subject's silhouette eats the
  middle of the word; the word stays readable from its ends (DOO…DAY). Crop at most one end letter at the frame edge. — nvidia-real-doomsday
- P3 [candidate, 1] **Depth by overlap.** Let the crown/shoulder overlap the headline's lower edge by ~20 % of its cap height. — nvidia-real-doomsday
- P4 [candidate, 1] **Gaze = the reference's gaze.** A straight-to-lens model needs a straight-on photo of our subject; a 3/4 photo
  breaks eye contact. Search Commons for every candidate and pick by gaze before anything else. — editor 2026-11-24
- P5 [candidate, 1] **Texture is printed, not filtered.** A dot screen whose dot size follows a tone field (glow behind the head,
  noise, spray) reads as print; a flat colour plus grain reads as digital. — nvidia-real-doomsday
- P6 [candidate, 1] **Letters fade toward their base** (opaque cream at the cap, ~40 % at the baseline), so the ground shows
  through and the type sits *in* the poster, not on it. — nvidia-real-doomsday (editor side-by-side)
- P7 [candidate, 1] **Data as glass cards.** The story's figures live in 1–2 UI cards (one white, one dark translucent),
  bottom-right, ~20 % of the width each, number ≥ 45 px, date + closes under it. Every figure cited (two sources). — nvidia-real-doomsday

- P14 [candidate, 1] **Draw props as greyscale tone maps and ink them with the figure's recipe**, so drawn and photographed parts share one illustration language; shape photo tone at ~0.25 scale, take lines from full detail (clean planes, no blotches). Newest move: code-drawn-puppeteer-hands. — trump-tariff-exporters-cover (4/5, published)
- P15 [candidate, 1] **A bookmarked two-rivals picture maps onto bull vs bear.** Keep the composition, let posture carry the result (tall and smug vs slumped), swap the machines for story props (barrels = oil, cracked coin = rupee). Newest move: shutter-half-down-close. — postmarket-2026-11-27-cover (4/5, published)
- P16 [candidate, 1; editor-standing, see PLAYBOOK T72] **The data becomes a world.** A level is a place: draw it as a glass ceiling across the frame marked with the number, stop the hero's tip just under it (`flag-tip-under-the-line`, mast grown from the lit hero tower) and measure the miss with a labelled I-beam `gap-bracket` ("25 pts"); the day's other stories are small props in the same world (SOLD/SALE tags, oil drop, bouncing bars), one focal point, a light-weight sentence title in the sky. Number and picture say the same thing. Moves: `glass-ceiling-stop`, `flag-tip-under-the-line`, `gap-bracket`. Recipe rule: reset per-object transforms before drawing scene-wide lines. — market-top5-nov26 (published; 343 views, 43 likes, 3 shares; editor "empower our workflows…" 2026-11-29). **P16 [+1, 2 = firm] evening-2026-11-29-v4**: each ₹1 lakh drawn as a peacock feather to scale (0.79 vs 1.86), a cut-diamond eye for the gain and a pewter coin eye for the loss, the cover's feather becoming a quill on slide 3; editor "This visual direction works", "Visuals are good" (the headline font and line failed, not the picture; see T73, E-073).

## 2. Process (how a poster gets made)
- P8 [firm, editor] **Three concepts, build one.** Each concept names its lead recipe, ground, display face, the one focal point
  and the new move. Pick the one that fits the story *and* stretches the registry.
- P9 [firm, editor] **Side-by-side before delivery.** Reference(s) | ours at the same height; write every visible difference;
  fix; repeat (max 4 loops). In replicate mode this is a gate (`compare.jpg`).
- P10 [candidate, 1] **Sample, don't guess.** Read colours off the reference with PIL (ground, dots, highlight, card fills) and the
  dot pitch from a zoomed crop; hand the colours to the **colorist** as the brief (iron gate: the colorist decides, color.json), and match
  measured tones in the grade (e.g. face highlight ≈ reference ±15). — nvidia-real-doomsday
- P11 [candidate, 1] **Pin landmarks on a grid** (`engine/poster.py grid <photo>`) before placing light or type; place the eyes→lips
  span against the headline's cap height. — nvidia-real-doomsday
- P12 [candidate, 1] **background-clip:text clips at the element box.** Display type wider than the frame needs a wider box
  (left:-200px; width:1480px) or its end letters vanish. — nvidia-real-doomsday (E: Y clipped)
- P13 [candidate, 1] **UI scale for phones.** Reference UI sizes × ~1.5 on a 1080-wide poster (labels ≥ 15 px, sub lines ≥ 12.5 px). — nvidia-real-doomsday

## 3. Carousel cover mode (`for: carousel-cover`)
- The poster is slide 1 of a carousel: COVER-PLAYBOOK applies in full (claim ≤ 10 words + tension word, one focal point, type ≥ 120 px,
  contrast ≥ 7, 3-second test 5/5) and its `coverTest` lives in poster.json (the carousel inherits it).
- Leave the top 110 px (wordmark) and bottom 92 px (Swipe →) empty: the carousel draws its chrome there. No own masthead.
- Text ≥ 54 px from the sides (aim 72): the profile grid crops 4:5 to 3:4.
- ≤ 12 words in ≤ 3 groups (card labels and print on objects are `data-t="object"` and don't count).
- Credits go to the carousel caption (the carousel adds them).
- **The cover drives the story** (editor 2026-11-26, COVER-PLAYBOOK §8): the overall picture gives the news's context and impact; literal,
  a metaphor charged with this story (the green bull flicking the AI chip) or a mix, varied post to post; references lend the treatment only.
  `coverTest.story` {news, shows, mode, why} + `inspiration[]`.

- **Abstract and direct, both** (editor 2026-11-29, COVER-PLAYBOOK §8b): the bowing brass peacock (abstract, unique, removed from the
  news) and the jeweller holding both stacks (direct, the story's own character) were both liked. Alternate them; never three covers in a
  row on one side (gate "Cover route").

## 4. Recipes (engine/poster_recipes) — the toolkit grows with every poster
| recipe | what | learned from |
|---|---|---|
| silhouette-spotlight | black silhouette, lit centre of the face, eye shade band, chin fade | nvidia-real-doomsday |
| halftone-field | tone-driven dot screen, glow + spray, figure halo, bottom darkening, letter dots tile | nvidia-real-doomsday |
| cutout | natural-colour cutout with soft drop shadow | starter |
| duotone | photo on two inks, cover-fit | starter |
| garage-close | one-point flat pit garage, ceiling panels going dark, half-down shutter + ember, riso grain | postmarket-2026-11-27-cover |
A poster may write its own recipe in `studio/posters/<slug>/recipes/<name>.py` (same `build(p, ctx)` contract). When the poster
rates ≥ 4, the learner promotes the recipe into `engine/poster_recipes/` and adds a row here.

## 5. The learning curve (how each poster teaches the next)
1. Before: `python3 engine/poster.py check <slug>`: the moves already used, the last poster's lead recipe + ground, best-rated posters.
2. Every learn-mode poster declares `newMove`: one move no earlier poster used (audit "New move"), from a studied reference
   transformed, or invented. Two posters in a row never share the lead recipe AND the ground (audit "Rotation").
3. After: the editor rates (`/rate <slug> "notes" published|not-published` → `engine/poster.py rate`); the learner turns the notes into
   evidence here; a new move that rates ≥ 4 becomes a candidate rule; confirmed twice → firm.
4. `python3 engine/poster.py curve` shows the curve: moves per poster, cumulative distinct moves, ratings over time.

## 6. Do-not list
- Never ship an image with an artist signature, watermark, stock/licence name or credit stamp burnt in (editor 2026-11-27: "remove the artist signature from the statue neck. Put a rule that if you ever see a signature or license name in a image remove it"). Inpaint a `-clean` copy before it goes into a layer (gold-rebound: the "Knj" mark on the statue's neck, removed with OpenCV inpaint).
- Don't redraw a real sculpture or photographic hero in code when the editor hands over a real image for it (gold-rebound 2026-11-27, editor: "The statue you made is comically, carton whereeas my refernce was real statue type which could be used as Hero Image gnere for hte poster" · "use the statue in its same shape size manner … just have more gold on it"). A code-raymarched bust reads as a cartoon next to a real marble photo. Use the editor's image as the hero, and build any additions from its own pixels (clone/warp the real gold) or photoreal to match. COVER-PLAYBOOK §7c code-drawn faces suit illustrated styles, not a real-statue hero genre.
- Never type a colour the colorist hasn't approved (`studio/posters/<slug>/color.json`; render is blocked otherwise).
- Never carry over a reference's brand name, logo or copy text (replicate mode included). Its figure, pose and composition may be copied heavily and customised when that looks best (COVER-PLAYBOOK §7d).
- Never an AI-generated likeness of a real person. A face is either drawn in code in the post's illustration style (editor 2026-11-27, COVER-PLAYBOOK §7c — stylised, never a photoreal fake) or fed by a real photo (any source, P12) with its source URL.
- Never a figure without two sources (`data-cite` or `facts[]`).

## 2026-11-28 · evening-2026-11-28 (editor: "correct use of artwork"; slide 3 must echo the cover)
- On slide 3 the cover's character acts out the slide's sentence with a prop taken from its text (the dino-suit investor braces
  under the RBI's 7 Oct notice: "Next: hike / pause", both boxes unticked) — a character in action, not a background texture.
- Keep the cover's world at the same coordinates (the 6% ceiling line at the same height) so the swipe reads as the same place,
  a moment later.
- Leave clear air between the slide's copy and the art's rules: a wrapped copy line ran into the 6% line and read as struck
  through (desk-editor loop 3).
