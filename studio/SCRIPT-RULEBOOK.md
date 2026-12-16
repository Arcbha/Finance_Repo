# Script rulebook: golden (editor, 2026-11-17)

**Every script follows this: reels, carousels, Remotion and studio, first drafts and rewrites.** Source: the editor's
"Short-Form Storytelling (Writing Guide)" (Kallaway), kept as `studio/scriptwriting/short-form-storytelling-guide.pdf`.
Paraphrased here for our format; when this file and the PDF disagree, the PDF wins. The editor's aim: **turn ordinary market news into
extraordinary stories.** If a beat only restates the headline, it hasn't earned its place.

The reel-script skill (`.claude/skills/reel-script/SKILL.md`) keeps the house voice, the six storytelling laws, the data and
SEBI rules. **This rulebook decides the structure.** `engine/script_check.py` gates it (section `rulebook`).

## 1. The structure (in this order)
| # | Component | Length | Job |
|---|---|---|---|
| 1 | **Hook** | 1–2 sentences | Name the subject and open the curiosity loop. |
| 2 | **Lock-in** | 2–4 sentences | Raise the curiosity and make them trust that the rest is worth it. |
| 3 | **Body 1** | 3–5 sentences | One non-obvious / contrarian insight, then the facts that prove it. |
| 4 | **Rehook 1** | 1 sentence | Reset the attention clock: contrast + a new curiosity loop into Body 2. |
| 5 | **Body 2** | 3–5 sentences | A second non-obvious insight, then its proof. Two hits of surprise = the follow. |
| 6 | **Rehook 2** | 1 sentence | Required when Body 3 follows. |
| 7 | Body 3 *(optional)* | 3–5 sentences | A third insight, only if it earns the seconds. |
| 8 | Closing *(optional)* | 1–2 sentences | The takeaway, looping back to why they started watching (our LAST LINE). |
| 9 | **CTA** | 1 sentence | One ask, on-topic: a value ramp, never a generic "follow for more". |

Our beat markers map onto it: `[hook]` = Hook · `[context]` = Lock-in · `[price]` usually sits inside Body 1 or 2 (the
price is proof, not a beat of its own) · `[sowhat]` = Body 2/3 + Rehooks · `[end]` = Closing + CTA.

## 2. Principles (every line)
- **Cut the fluff.** A sentence that doesn't move the story goes.
- **As short as the story allows.** Our reels run 30–60 s and our carousels 6–8 slides. Never pad to fill.
- **Obvious logic flow.** Each sentence either continues the last one or clearly starts a new chain. No jumping around.
- **Tease the value early.** By the end of the lock-in, the viewer knows why they should stay.
- **Simplest words.** Words whose meaning is already in them ("bet", "bill", "a third more"), not jargon.
- **Clarity beats everything**, including cleverness.

## 3. Hook: the four S's (write 3 hooks, keep the one that scores 4/4)
- **Subject**: the company / thing is clear in the first sentence.
- **Stakes**: a reason this viewer must keep watching (their money, a surprise, a risk).
- **Simple**: the plainest words.
- **Superclear**: punchy structure, one idea, no setup clause before the subject.

## 4. Lock-in: pick ONE type and name it in the structure map
| Type | What it does | Markets example |
|---|---|---|
| `proof` | tease the evidence that's coming | "₹2,400 crore is already spent." |
| `transformation` | tease the result or emotion it leads to | "By March, this mill could be a plastic company." |
| `contrast` | frame why this differs from the common belief | "Everyone sees a sugar stock. Look closer." |
| `magic-box` | name a term / method they'll want to know | "It's called PLA, and it's made from sugar." |
| `objection` | dismiss their main doubt up front | "No, the 52% isn't from sugar prices alone." |
| `double-down` | intensify the hook's claim | "And the stock is already up 52%." |
Exit feeling: *"I have to keep watching."*

## 5. Body blocks
Each block opens on a **frame that isn't obvious** (the contrarian take or the insight the headline missed), then proves it
in 2–4 sentences: a figure, an example, the reason. A body block that is only a fact list is a headline, not a story.
Aim for two blocks, so the viewer gets two hits of "huh, I didn't know that".

## 6. Rehooks
Attention runs out at about **20–25 s** even when the viewer wants the video. One rehook sentence resets the clock: contrast
the block just finished with something stranger ("That's the easy part. The strange part is what the government just did.").
Make the turn clean: a forced "but wait, there's more" reads as corny. In a 30–40 s reel the first rehook lands by
**~18 s**, and always before 25 s.

## 7. Closing and CTA
- Closing is optional when a CTA runs; ours is the LAST LINE that loops to the hook (law: payoff closes the question).
- **A CTA in every piece**, so conversion can be measured. Make it a value ramp aligned to the topic: save this, send it to
  the friend it's about, check back on a named date. Never a buy/sell call (SEBI).

## 8. Carousels (one component per slide, the swipe is the rehook)
**Cover + framework: `studio/COVER-PLAYBOOK.md` (editor 2026-11-18)**: the cover is a bold claim + tension word + one focal point + huge type + contrast (3-second test 5/5); slide 2 is the densest payoff; the CTA sits on the second-last slide; the last slide is the receipt (the story in one savable frame + brand/Follow). **From 2026-11-25 (editor):** the receipt is second-last and the last slide is a solo "Follow The Rupee Magazine" slide, one line of the post's own (from 2026-11-30 written from this story, never a library or recent line — `engine/follow.py check`; studio/follow/README.md). **From 2026-11-27 (editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required"):** no summary/receipt slide — the closing line + CTA sit on the second-last slide, the solo follow slide is last.
| Slide | Component |
|---|---|
| 1 cover | Hook (≤ 9 words, the four S's) |
| 2 | Lock-in (type named) |
| 3–4 | Body 1 (insight slide, then a proof slide) |
| end of 4 | Rehook 1 = the slide's last line, which makes the swipe necessary |
| 5–6 | Body 2 (and its proof) |
| 7 | Rehook 2 → Body 3 (never a summary slide) |
| last | Closing line + CTA |

## 9. The structure map (required, in script.md above `## Narration`; storyboards and carousels carry it too)
```
## Structure
HOOK: <exact first sentence(s)>
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (<type>): <sentences>
BODY 1 — insight: <the non-obvious frame in one line>
REHOOK 1: <exact sentence>
BODY 2 — insight: <the non-obvious frame in one line>
REHOOK 2: <exact sentence>      (when BODY 3 follows)
BODY 3 — insight: <…>           (optional)
CLOSING: <the LAST LINE>        (optional)
CTA: <one ask>
```
`script_check` fails a script with no map, a missing component, a lock-in type not in §4, a body without an `insight`, or
a hook / rehook sentence that isn't actually in the narration.

## 10. Plain English on screen (editor 2026-11-18, FIRM: carousel audit "Plain English")
"How were rivals capped? Price or quantity? Use full English sentences in explainer slides, else it will get skipped …
'Volume was the edge'? By whom? … 80% what? … hard to copy what? Explain not in essays but with fuller or contextual short sentences."
- **Explainer, proof, data and receipt slides speak in full sentences**: a subject, a verb, a full stop. Labels inside a chart or a
  table may stay labels (≤ 4 words); every line a viewer reads as a statement is a sentence.
- **Name who.** Never "volume was the edge" or "they changed": write "India's drug giants grew by making cheap pills in bulk".
- **Say how, in the noun.** Never "rivals were capped": write "only a few makers could sell it, and only in capped quantities".
- **Every % says of what.** "about 80% of US generic purchases", never "~80%" alone; a margin says "profit margin".
- **Every abstract claim gets its example.** "drugs few companies can copy, like this asthma inhaler", never "hard to copy" alone.
- **No open-ended slogans** ("X is next"): close the thought in the same sentence.
- Short beats long: one idea per sentence, ≤ 16 words, everyday words. Fuller is not longer; it is specific.

## 11. Macro made practical: cause → effect → named companies (editor 2026-11-28, FIRM: carousel audit "Practical")
"It doesn't mention how it's going to impact the balance sheet or P&L of banks … how it becomes a relatable news for someone who
holds a bank. Not in language 'if you hold this stock the…' but in the same slide mentioning that Banks' P&L is now expected to
be… Always take a theoretical news to practical terms: mention bank names, a few, and which bank has shortfalls or which bank's
stock price went up or down, so a theoretical macro news becomes practical news with cause and effects."
- **Order of priority** (editor 2026-11-28: "this should be first priority; if the news is such that it cannot be put forth like
  that, then it moves to the closest practical impact on the capital market or sector"):
  1. **First priority — named listed companies** (below). Always try this first.
  2. **Only if the news genuinely can't be tied to named companies** (no company is evidenced as hit, or the link would need a
     guess): fall back to the **closest practical impact on the capital market or a sector** — a sector index (Bank Nifty, Nifty IT,
     Nifty Auto …), bond yields, the rupee, FD / loan rates, fund flows — stated as cause → effect with its own figure and move
     (two sources). Record why in `carousel.json` `practical.fallback` (`why` + `impact`). Never skip both.
- **Every macro / policy / sector post lands on named companies** (priority 1). At least one slide (usually BODY 2 or the proof slide) names
  2–4 listed companies the story hits, with the measure that makes them exposed (loan-to-deposit ratio, CD borrowing, debt, export
  share …) — two sources per figure, as always.
- **Say the P&L / balance-sheet effect in a plain statement, in the same slide as the cause.** "Banks pay more for money while
  most loans don't reprice until a rate hike, so their interest margins are expected to shrink", then who most. Attributed
  estimates ("analysts at X expect …") when there is one; never our own forecast.
- **Show what the market already did.** The named stocks' moves (and the sector index) over the story's days, from NSE + Yahoo
  closes in `notes.md` checks, up or down — the cause, then the effect, then the price.
- **Never "if you hold this stock" / "your shares"**, never buy/sell/hold language: statements about the companies, not advice.
- The desk-editor checks it in `picks` and `final`; the carousel audit's "Practical" gate looks for named companies on a macro post.

## 12. Explain it like to a small child · full company names (editor 2026-11-29, FIRM, on evening-2026-11-29)
"Second and third points are not clear. A new rule: explain any point that you are making like you are explaining a small child."
"Always mention full names of the stock, like Kalyan Jewellers, not Kalyan."
- **Every point a slide makes is explained in child-simple words**: what the thing is, then why it moves the money. A
  mechanism a reader has to decode ("gold loans shrink", "a duty hike paid") gets its one-line "how": "Banks lend it gold,
  paid back in grams. Cheaper gold means fewer rupees owed." Define every trade word on first use ("the making charge: what
  a jeweller bills for the work").
- Test: would a 12-year-old who has never bought a share repeat the point back correctly? If not, rewrite before the build.
- **A company is always its full listed name** on every slide, the cover and the caption: "Kalyan Jewellers", "Titan", "Senco
  Gold", never a short form ("Kalyan"). The cover carries the NSE ticker too, small and quiet (tag size, soft ink), never as the
  headline: `NSE: KALYANKJIL` (COVER-PLAYBOOK §1).
  - *Refined 2026-12-16 (editor, E-105):* "full name" means a name of two words or more ("Kalyan Jewellers", "Rico Auto"), never the first word alone; the legal "Ltd" form appears once at most, then the short name. "Rico Auto Industries Ltd" on every line read like a filing. A trade word is explained by what it did in this story, inside the sentence, or replaced by plain words; never a standalone "X is the Y" definition (studio/COPY-LESSONS.md).

## 13. The cold reader: every slide explains the story to someone who never saw the news (editor 2026-11-29, FIRM, on evening-2026-11-29-2)
"The whole story board is written in manner viewer already knows the story whereas rulebook mentions explain this to child philosophy."
"Second slide English is weird: it assumes people know about the story; it should say when NSE was about to get listed."
"5th slide has what context? Not able to get it from the English." "Second last slide graphics drive less context."
- Write for a reader who has never heard of this news, and arrives at any slide. Every event a slide mentions carries its
  **who, what and when** in the same slide ("In September, National Stock Exchange of India was about to list on the stock market.
  Before that, its shares changed hands privately at about ₹2,000."), never "its", "the plan", "it" pointing at a story the
  reader is assumed to know.
- A quote never stands alone: say first, in our words, what was announced and why it matters; the quote supports it.
- Graphics carry context, not decoration: a versus/compare slide says in words what each side is and what it means for the reader.
- Evidence over assertion: when the story is about a number (a grey-market premium, a listing gain), show the real list — e.g. the
  biggest recent IPOs with their grey-market premium before listing vs the actual listing price — two sources per row.
- The desk-editor's final runs the **cold read** (reads the post as someone who never saw the news) and writes `Cold read: PASS`
  or the slides that lost it; `jobs.py done` refuses a post from 2026-11-30 without `Cold read: PASS`.

**Regulation stories (editor 2026-11-29: "Yes"):** a regulation story with no sourced company P&L effect (§11) makes itself
practical through the reader's own money: one rupee-maths line (SHAPES §2); lens `regulation` in carousel.json.

## V2.1–V2.3 handoff for daily editions

- State who did what first. “JPMorgan cut its rating on GAIL to neutral” can stand alone. Skip definition questions. Explain unfamiliar terms only when the reader needs help. Show the affected person or business and the reason. A 15-year-old should be able to repeat both after one read. Example — “A bond is a loan you give a company. Its coupon is the interest it promises you.” A 7% annual coupon on ₹1,000 face value means ₹70 a year before tax.
- Label the comparison and time window. A fall to the day's low is an intraday move. Use the closing price for a closing claim. Two events on the same day alone cannot establish cause.
- Write the headline and its plain-language explanation together. Allow one or two sentences, up to 16 words each and 26 total for the explanation. Preserve qualifying words such as “proposed” and “up to” in the graphic.
- Suggest one graphic on slide 2 or 3 only when it makes the numbers easier to understand. For a standalone Sankey, balance the flows and name the denominator. A maximum allocation needs its condition beside the split.
- Keep source references, approved copy and open questions in the handoff. On a call limit, save the verified material and identify the missing facts. Resume there. A draft or pair of cover options is still work in progress.

See studio/PLAYBOOK.md P17–P23 for artwork, colour, pop culture, topic selection and budget rules.
