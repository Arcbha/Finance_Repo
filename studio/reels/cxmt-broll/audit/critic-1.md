# critic 1/2 · cxmt-broll · FIX

**Verdict: FIX** · 4 blockers (2 machine checks, 2 shot fails) · 5 fixes

The A-roll still matches golden frame for frame. The B-roll is the problem, and the issue is where it sits, not how much there is. Two of the three cutaways land on the exact second the story's subject (CXMT) appears and cover it. Only the Mehrotra cameo works: right person, right word, and the figure it sits over still lands clean.

## Machine checks → shot-list cause
- **✗ Hard cut at 25.5 s.** The collage's second image (Kwak photo) pops in on "squeezes" (25.497 s). That is the same frame as the Dock `squeeze` anchor, so the Dock's payoff plays blurred under a photo.
- **✗ Direction reversals 1.11/s (≤ 1.0).** Three repositions are stacked in 24.2–25.85 s: the Dock focusPull (24.2), the `pull` move on "fourth" (24.754), and the collage entering in two pops (25.009, 25.497). On top of that, the cameos alternate left (5.6 s) and right (16.5 s), each with its own slide in and slide out. Removing the collage, the pull and the Huang cameo takes out an estimated 4–6 reversals (32 → about 26–28).
- Gap, figures, fonts, weights, size, freshness and length all pass. The −3.9% / −0.4% figures still land on clean frames (19.38 s, 21.00 s).

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
|---|---|---|---|---|
| 0 | OpeningFigure | ✓ identical to golden | ✓ | ✓ hero −3.9% in first second |
| 1 | StatCard | ✓ | ✓ morph only | ✓ |
| 2 | LinkLine | ✓ | ✓ | ✓ |
| 3 | EntityCard | ✓ | ✗ Huang cameo slides in at 5.62 s, 0.3 s after the C-X-M-T letters finish (5.34 s) | ✗ the story's protagonist is blurred out in its first second; the "Server DRAM" tag (6.35 s) lands under the cameo, unseen |
| 4 | HeroObject | ✓ | ✗ the card-to-chip morph (6.0 s) plays under the cameo, so two moves happen at once | ✗ Huang and the chip share the frame until 6.55 s |
| 5 | InsideObject | ✓ | ✓ one push on "smaller" | ✓ |
| 6 | HeadlineProof | ✓ | ✓ | ✓ |
| 7 | SearchToChart | ✓ | ~ the cameo exit (18.21 s) overlaps the start of the −3.9% bar's count-up; punch + ghost band on "stock" is one designed beat (ok) | ~ Mehrotra covers the query and send; the figure itself lands clean |
| 8 | Dock | ✗ duotone collage with a tilted, cropped headline = a v1-style stacked plate; an unlabelled face | ✗ focusPull, then pull, then 2 pops in 1.6 s; hard cut | ✗ CXMT "4th supplier" lands at 24.75 s and is blurred 0.25 s later; two images on top of the blurred dock |
| 9 | EndBrand | ✓ | ✓ | ✓ |

v1 failures: the collage brings back stacked clutter and a repeated headline (the same Mint image already had its own shot at 14–15.8 s). The cameo name tags are black plates plus a pill, the "template label" look (see ENGINE line).

## Viewer pass ("Netflix, not Discovery")
- Past 3 s: yes. The −3.9% hook holds.
- Past 10 s: probably. The dive into the blue G5 at 9.25 s is a real break.
- Past 20 s: yes. The Mehrotra cutaway on "Micron closed" is the best Vox-pop moment in the reel: the person matches the spoken word, and it is labelled.
- Swipe moment: **24.8–25.8 s**. The payoff ("fourth supplier squeezes") turns into a blurred dock under a headline the viewer has already seen and a face with no name. It reads as noise, not a cutaway.
- Huang at 5.6 s: NVIDIA is never spoken. The viewer gets "China's CXMT said…" over a photo of NVIDIA's CEO and may read a link the script doesn't claim.
- Pattern breaks after the fixes: 0 · 3.05 morph · 6.0 morph · 9.25 dive · 12.7 push · 14.0 focusPull · 16.5 cameo · 22.26 punch + ghost band · 24.2 focusPull · 27.2 sweep. That is every 3–4 s with no cutaway stacked on a subject.
- Freshness ✓ (closest reel 0.44).

## Fixes
- broll · remove the `collage` entry (at ["word:supplier","word:squeezes"], images headline.png + photo-kwak.jpg) · because hard cut 25.5 s ✗; it covers the CXMT newcomer (24.754) and the squeeze (25.497); the headline repeats shot 6; one subject
- moves · remove the `pull` entry (at "word:fourth", amt 0.15) · because reversals ✗; it stacks on the Dock `in: focusPull` (24.2 s) and the newcomer landing, so the frame makes two repositions at once
- broll · remove the `cameo` entry "Jensen Huang" (at "word:said", side left) · because it blurs CXMT 0.3 s after its letters land and hides the "Server DRAM" tag and the morph to chip; NVIDIA is not in the script; the left/right alternation adds reversals
- shot 7 (SearchToChart) · broll cameo "Sanjay Mehrotra" `out` → "word:closed" (was "word:minus") · because the −3.9% bar starts counting at 18.209 s and should start on a clean frame (figure reads when it lands)
- ENGINE: cameo name tag without a plate: name in Inter 600, role in tertiary Inter on the canvas, no black box or blue pill · because golden has no plates (contrast-v1 "template labels")

Note (not a fix): the "stock" ghost band's exit tail is still visible at 24.8 s over the Dock entry. Recheck on loop 2 once the pull move is gone.
