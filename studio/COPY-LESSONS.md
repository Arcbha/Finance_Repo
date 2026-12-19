# Copy lessons — the editor's corrections, as before/after pairs

Every writer reads this before writing a word (storyteller, the copy draft in `engine/edition.py`, which gets the
pairs in its prompt, the planner's line review, the desk-editor). It grows from the editor's notes: when the editor
faults a line (chat, `/rate`, RM Inbox), the learner adds the pair here, the failing line first, then the line that
would have worked. Learn the move, never reuse the words. Gates: "Writing: named, one home, no gloss" (carousel.py),
`python3 engine/editorial.py check <slug>` (run it before rendering), and the fresh reader (`engine/cold_read.py`).

## The rules behind the pairs (editor 2026-12-16, E-105)

1. **A headline names who did what.** It holds a name or a number a reader can check. A mood, a pun or a
   metaphor alone is not a headline. A metaphor may sit beside the fact, never replace it.
2. **One home per figure.** A number appears once in the post. If the rows show it, the dek explains what it
   means. The closing and watch-list slides say what comes next, not what slide 2 said.
3. **No glued definitions.** Write the plain words ("the US central bank") or explain the term by what it did
   in this story, in the same sentence. Never "The Fed is the US central bank" stuck onto a line about Wall Street.
4. **Name the thing.** "this", "that", "it" only after the thing is named on the same slide. Name the expense:
   "spent ₹30 crore flying parts", never "paid this".
5. **Every % names its base**: vs previous close, vs open, vs a year ago.
6. **Short company name.** "Rico Auto" after the first mention; the legal "Ltd" form once at most.
7. **One question, one answer.** Each sentence answers the question the previous one raised. A slide whose
   words a newcomer cannot follow without the source fails, however many gates it passes.
8. **A picture before a paragraph.** Comparable figures go in a graph (slide 2 of a single-story post).

## Pairs

From premarket-2026-12-16 and midday-2026-12-16 (editor 2026-12-16: "Heat leaves the chip is so bad ai slop
language", "What's the purpose of writing same no in paragraph and then below?", "the previous sentence doesn't
mention anything of Fed, then why explaining", "rico paid this. What paid this? So poorly written", "the whole
slide was related to air freight. I couldn't make of it").

- ✗ Heat leaves the chip
  ✓ US chip stocks fell again overnight; the India–US tariff deal is signed
- ✗ Trade deal signed. The chip is cooling.
  ✓ India–US tariff deal signed. US tech fell 1.3% overnight.
- ✗ Overnight, the AI trade let go — again.
  ✓ US tech shares fell after inflation data revived rate fears
- ✗ US investors sold tech after inflation data revived rate fears. The Fed is the US central bank; Wall Street fell.
  ✓ US investors sold tech after inflation data made a rate cut by the US central bank look further away.
- ✗ Dek: On 15 Dec Nifty closed 25,900.60, Sensex 84,459.91 — flat. (the same figures in the rows below)
  ✓ Dek: A flat close and a slightly lower early read: little for the open to work with. (the rows carry the figures)
- ✗ Freight burned the profit.
  ✓ Rico Auto flew parts by air; the bill wiped out its profit
- ✗ Ocean transit stretched; Rico Auto Industries Ltd flew parts. Extra operating cost: about ₹46 crore.
  ✓ Ships took longer, so Rico Auto flew parts to carmakers instead. That added about ₹46 crore of costs.
- ✗ Rico Auto Industries Ltd paid this in operating cost.
  ✓ Rico Auto spent about ₹30 crore of it on air freight alone.
- ✗ A loss on the books, a gain on the screen.
  ✓ Rico Auto lost ₹26.3 crore; its shares rose 4.75%
- ✗ Rico Auto Industries Ltd … (on every slide)
  ✓ Rico Auto Industries Ltd once, then Rico Auto
- ✗ Indian investors: GIFT Nifty near 25,885 at 6:35 am is the early read, not the open.
  ✓ GIFT Nifty, an early indicator Indian traders watch, pointed to a slightly lower start.
