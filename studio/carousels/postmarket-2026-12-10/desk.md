# Desk · postmarket-2026-12-10

## Final

Read: out/01–08.png, build/slide-2..7.png, contact.jpg, carousel.json copy, caption.txt, notes.md (F01–F23), audit.txt.

**Verdict: FIX — 3 changes** (plus one mechanical gate for the director).

What holds: cover claim "The Fed raised. India's close paid for it." is true to the day (25 bps hike 9 Dec, hawkish
2027 dots) and is paid off by slide 3 (the dots) → slide 4 (who fell) → slide 5 (supply) → slide 6 (where money went) →
slide 7 (what to watch). Every printed figure is in notes.md: F01/F02/F03/F04 (slide 2), F05–F08 (slide 4), F09/F10
(slide 5), F11/F12/F18/F19 (slide 6), F20/F22/F23 (slide 7). ₹4,279 crore is consistent (7% of SAIL at ₹148) and carries
the outlet's own two prints. F22 prints only as "on Wednesday 9 December" ✓; F19 prints as "by midday" ✓; "9% discount
to Wednesday's close of ₹162.25" checks out (148/162.25). No outlet named on screen, no buy/sell/target, no hype
("record exchange" from notes never reached a slide — good). Slide 3's follow footer is quiet and in accent; slide 8 is a
solo follow slide with no summary and no third-party marks; slide 7 has no CTA line. `engine/voice.py check` = VOICE PASS;
`engine/follow.py check` = own lines. Caption matches the post and names no outlet.

### Fix 1 · slide 4 — the insight is in the JSON but not on the slide
The four sector numbers print with no sentence saying the fall was selective; copy[1] ("IT lost 1.85% …hardly moved") is
counted in the word budget and never rendered (slides 2/5/6/7 do print their copy[1]).
Change: delete copy[1]; replace copy[14]
**old:** "Your IT and metal holdings took the fall."
**new:** "Your IT and metal holdings took the fall; PSU banks and autos hardly moved."
(35 words, under 50; no figure repeated, so "one number, one place" stays clean.)

### Fix 2 · slide 3 — "dollars stay home" is a claim notes.md does not carry
copy[3] states a law of the market; notes.md supports the dot→US rate step but nothing for the dollar/flow step, and
slide 7 shows foreign investors *bought* ₹3,412.23 crore on Wednesday — a cold reader can see a contradiction.
Change: copy[3]
**old:** "Higher dots keep US rates high, so dollars stay home."
**new:** "Higher dots mean US rates stay high for longer, so the rupee ends weaker."
And add the support to notes.md beside the lens: ET 10 Dec, "Fed's hawkish rate outlook raises concerns over FII flows
into India; rupee, bond yields in focus" + F18 (rupee 92.76 from 92.53, −0.25%) as the day's price of it.

### Fix 3 · slide 5 — SAIL is never given its listed name
Child-simple rule: a company appears by its full listed name once, and "SAIL" is its ticker.
Change: copy[1]
**old:** "The government offered up to 7% of SAIL at ₹148."
**new:** "The government offered up to 7% of Steel Authority of India at ₹148."
(48 words, under 50; the tag keeps "SAIL"; copy[4] "SAIL's books get none of it" then reads fine.)

### Gate for the director (blocks publish, not a journalism fix)
`audit.txt`: ✗ **Cover moves — slide 1 is a still**; the post needs the cover loop (`poster.py loop`, ≥ 6% of the frame
moving at peak). Everything else in the audit passes.

### Cold read: FAIL on slides 4 and 5
Slide 4 — four index numbers with nothing telling the reader why these four (fixed above). Slide 5 — "SAIL" unexpanded,
so a reader who never saw the news does not know the company being sold (fixed above). Slides 2, 3, 6, 7 and the cover
pass: each says who, what, when, and each graphic says what it shows.

### Watch (not counted as fixes)
- Slide 7: "Nasdaq futures 1.2 per cent" is F20's **Nasdaq 100** futures — one word more accurate.
- Slide 7: "tomorrow" is Friday 11 December; a forwarded post loses the day. "on Friday 11 December" would carry.
- Slide 2 and slide 4 are 73–77% one flat colour and slide 4's art is a printed card, not the cover's gouache — §7g
  "one artist, one series" is the poster-artist's call on those two; I judged copy, not pixels.

### Ceiling
On its idea the cover beats the bookmark: the bear's tree keeps most of its fruit while two branches go bare and the
vermilion fruit drops — selective loss in one glance, and the Fed's dots do not need a chart. I could not read the loop
pixels (OCR of out/01.png is mid-animation), so the art-level "does it beat the editor's picture" call sits with the
director; the idea does, and that is the harder half.

## Verdict after fixes (planner, final render)
PASS — fixes 1–3 applied: slide 4 selectivity line printed in the closer (copy[1] removed); slide 3 claim reworded to the hawkish-outlook / FII-flow source (notes.md); slide 5 names Steel Authority of India. Audit PASS, freshness PASS, cover loop PASS.
Cold read: PASS (slides 4 and 5 fixed as listed; planner re-read the reworded lines against notes.md)
