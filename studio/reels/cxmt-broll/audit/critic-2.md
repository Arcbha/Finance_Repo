# critic 2/2 · cxmt-broll · ESCALATE

**Verdict: ESCALATE** · 3 blockers (1 machine check, 2 shot fails) · 2 fixes + 1 editor item

The loop-1 fixes worked. CXMT now lands clean at 4.8–6.35 s, there is no hard cut, the Dock payoff is no longer covered by anything, and the Mehrotra cameo leaves on "closed". The new print stack brings the loop-1 problem back somewhere else: it sits on a subject's landing and a transition, and nobody in the voiceover names either face. Since this is loop 2, what remains goes to the editor.

## Machine checks → shot-list cause
- **✗ Direction reversals 1.11/s (≤ 1.0), about 32 in 28.9 s; the target is ≤ 28.** Two clusters cause it:
  1. **Print stack, 13.606–about 14.4 s.** Huang pops in tilted at 13.606, Kwak pops in tilted on top at 13.886, and the stack exits at 14.27. All of that overlaps the HeadlineProof `focusPull` that starts at 14.0. That is 3 repositions plus a camera transition in 0.8 s.
  2. **"stock" ghost band exit, 24.614 to about 24.85 s.** The full-width blue band slides out across the Dock `focusPull` (24.2 s) and the CXMT newcomer landing (24.754 s), so the frame moves twice at once. This is the tail I flagged as a note on loop 1, now confirmed (frame 24.85: band edge still crossing the dock).
  Removing the stack alone should take out about 4–6 reversals, back to the post-loop-1 estimate of 26–28.
- Gap 1.25 s, cuts 0, figures 3/3, fonts, weights, size, freshness 0.44 and length all pass.

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
|---|---|---|---|---|
| 0 | OpeningFigure | ✓ identical to golden | ✓ | ✓ hero −3.9% in first second |
| 1 | StatCard | ✓ | ✓ morph only | ✓ |
| 2 | LinkLine | ✓ | ✓ | ✓ |
| 3 | EntityCard | ✓ | ✓ letters land clean (fixed) | ✓ CXMT and "Server DRAM" are now readable |
| 4 | HeroObject | ✓ | ✓ one morph | ✓ |
| 5 | InsideObject | ✓ G5 matches golden | ✗ push on "smaller" (12.71), then two tilted prints in 0.28 s | ✗ the stack lands on the same frame as `densitySub` (13.606 vs 13.6), so "More memory on every chip" is never on screen (frames 13.55 and 13.7) |
| 6 | HeadlineProof | ✓ | ✗ the focusPull entry (14.0) plays under the stack's exit; the headline is still behind fading prints at 14.4 | ~ clean from about 14.5 s; highlight 14.9 OK |
| 7 | SearchToChart | ✓ | ✓ cameo in 16.46, out 17.77, bar starts 18.209 on a clean frame | ~ Mehrotra covers query and send for 1.3 s; labelled, and it matches the spoken "Micron" (acceptable) |
| 8 | Dock | ✓ collage gone | ✗ the ghost band's exit slides across the focusPull and the newcomer landing (24.2–24.85) | ✓ from 25.0 s; squeeze 25.497 and margins 26.62 clean |
| 9 | EndBrand | ✓ | ✓ | ✓ |

Print-stack material: the white print border with the name set on it reads closer to golden's white cards than the old black plates (ENGINE request done). But two overlapping, tilted prints are literally "stacked clutter" from the v1 contrast, just softer.

## Viewer pass ("Netflix, not Discovery")
- Past 3 s: yes. −3.9% hero in the first second.
- Past 10 s: yes. The dive into G5 at 9.25 s is the strongest break.
- Past 20 s: yes. Mehrotra on "Micron … closed" is still the best cutaway: right face, right word, figure lands clean.
- **Swipe / confusion moment: 13.6–14.4 s.** The voice says "a smaller memory cell followed" while NVIDIA's CEO and then SK hynix's CEO flash for 0.66 s. Huang is readable for 8 frames. The viewer can't tell why these two men are there, and the sentence's payoff ("More memory on every chip") is hidden under them. It's a pattern break, but it doesn't tell the viewer anything.
- Pattern breaks without the stack: 0 · 3.05 morph · 6.0 morph · 9.25 dive · 12.7 push · 14.0 focusPull · 16.46 cameo · 22.26 punch · 24.2 focusPull · 27.2 sweep. That is every 2–5.8 s; the longest stretch, 16.46 to 22.26, is carried by the bar count-ups and toggle. The stack isn't needed for rhythm.
- Freshness ✓ (closest jio-ipo-mix 0.44, 2 cutaways).

## Fixes
- broll · remove the `stack` entry (kind stack, at ["word:followed","word:followed+0.28"], out "word:shown+0.2", Huang + Kwak) · because direction reversals ✗ 1.11/s: 3 repositions (13.606, 13.886, 14.27) on top of HeadlineProof `in: focusPull` (14.0); it covers InsideObject `anchors.densitySub` (13.6) on the same frame; NVIDIA and SK hynix are never spoken
- captions.ghosts · entry {word "stock"} · band → false (keep the ghost word and the `punch` move at "word:stock") · because direction reversals ✗: the band exits 24.614 to about 24.85 across Dock `in: focusPull` (24.2) and `anchors.newcomer` (24.754); the punch still gives the 22.26 pattern break

## Left for the editor (ESCALATE)
1. **Reversals ✗ is unverified until re-audit.** The two fixes above are the expected cure. If it is still above 1.0/s after them, the next cause is the Mehrotra cameo's slide in and out (16.46 / 17.77). Set its `side` so it doesn't cross the query bar, or make the entry a fade.
2. **Editor request "chip-tech CEOs flashing" has no honest anchor in this cut.** The current voiceCut keeps no clause that names NVIDIA or SK hynix. Two options for the editor:
   - (a) voiceCut [16.6, 24.9] → [16.6, 27.75], which restores "Memory sets the cost of every AI server" (raw 25.486–27.657). Then add one Huang · NVIDIA cameo on "word:AI" with out "word:server". This adds about 2.8 s (length 31.7 s, inside 25–40 s) but needs one A-roll event per ≤ 1.5 s there (a ghost on "cost", for example). Golden cut this clause deliberately (the v1 "AI server" panel), so this is the editor's call.
   - (b) ENGINE: let HeadlineProof lift named entities out of its highlighted headline. The Mint headline already reads "Nvidia, Micron, SK Hynix shares slump…", so a small labelled face could rise from the word "Nvidia" or "SK Hynix" after `highlight` (14.9), sitting beside the headline rather than over it. The faces would then come from the evidence on screen, not a cutaway on an unrelated word.
