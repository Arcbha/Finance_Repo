# Desk — midday-2026-12-09 · Swiggy Limited deep dive

## Final

**Verdict: 3 fixes.** The story works and is SEBI-clean: Swiggy Limited's record ₹169 low and same-day bounce from one report is told in order, the insight ("the market now pays for a smaller loss, not a bigger map") leads on slide 3, every on-screen figure matches F1–F7 with its two sources, the source outlet is never named, there is no buy/sell/target, no calendar hook has gone by, the follow lines are the post's own (slide 3 footer, solo slide 8), slide 7 closes without a CTA line, and there is no summary slide. Voice: `engine/voice.py check` PASS; `engine/follow.py check` PASS.

The three fixes below are journalism, not mechanics. (The engine audit is still FAIL on two gates outside this desk — "Cover moves" (slide 1 is a still, needs the cover loop) and "Sameness review" (no sameness.md); the post is not ready until both clear and it re-audits.)

**Cold read:** slides 6, 7 and 4 lose a reader who never saw the news — all three are counted below.

### Fix 1 — slide 6 (the screenshot slide): name the company
Slide 6 is declared the slide that stands alone when forwarded, but nothing on it says *Swiggy*: heading "₹1 lakh at the high is worth about ₹42,000 now.", the chart labels, and the body are all anonymous. A forwarded screenshot is an unnamed chart.
**Change:** heading → **"Swiggy Limited: ₹1 lakh at the high is worth about ₹42,000 now."** (12 words, inside the heading limit); keep the body and the two chart labels as they are.

### Fix 2 — slide 7 (closing): three columns, each a whole point
Column 2 ends "Watch whether more cities go," and column 3 opens "and how Blinkit and Amazon Now react." — read as columns, the third starts mid-sentence on a lowercase "and how". "The January quarter" also misnames the quarter: the next report is the **December** quarter's (Oct–Dec 2026, results out in January).
**Change** the three column texts to: **"The December quarter shows if Instamart's loss narrows."** / **"Watch whether more cities exit."** / **"Rivals: how Blinkit and Amazon Now react."** Keep the heading "What to watch next" and the closing line "A record low and a rally: one report, one new price."

### Fix 3 — slide 4 (small-city explainer): state the plan, drop the unglued shorthand
"About 10 smaller cities exit." reads as done; F2 (Mint + ET) is a plan — "plans to exit around 10 cities" — and the caption already says "planned". "Dark store" is industry shorthand never explained, and the open line slide 3 fed in already says "a small-city store".
**Change:** heading → **"Why does a small-city store lose money?"**; second body sentence → **"Instamart plans to exit about 10 smaller cities."** Keep "Each store has fixed costs; too few orders cannot cover them."

### Also noted (not blocking this pass)
- Slide 2: "In its last quarter, Instamart lost ₹895 crore." A first-timer is never told what Instamart is — one clause ("Instamart, Swiggy Limited's grocery-delivery business") would make it child-simple next time. The ₹895 crore is the adjusted EBITDA loss (F4), fairly put as "lost".
- Slide 3: "₹421.60" is the 12 Dec 2025 intraday high, while slide 6 uses the ₹416.50 close; both are F6 and slide 2 labels the ₹169 as an intraday record, but ₹421.60 is never labelled intraday/close — worth a word next pass.
- Slide 5: the carton-handle cut-out sits after "rally" as a visible photo rectangle rather than reading as the full stop its art promises; tighten the cut or drop it when the wild slide is next touched.
- Taste signals (audit ◦): the cover's "NSE / SWIGGY" is the small NSE ticker a deep-dive cover is required to show — keep. Font rotation and neighbouring grounds are the colorist's/poster-artist's calls, not desk fixes.

### Craft and shape (for the record)
- **Shape "zoom":** the spine holds — slides 2, 3 and 6 return to the one year line, 4–5 explain the dip; no mini-roundup.
- **Insight:** genuinely non-obvious (the low and the bounce came from the same report) and it leads on slide 3.
- **Same artist:** holds — every slide 2–8 is the same photographic carton/glossy-seat/butter world with the same light and finish; the chart on 6 is a printed sheet on that same set. No slide leaves the medium.
- **Ceiling:** the cover beats the editor's bookmark on idea — the seat's profile turned into the year's price line, with the printed down/up tick — but not on finish: the screen-printed arrows read as fuzzy rope rather than flat ink.
- **Screenshot:** slide 6, after Fix 1.
