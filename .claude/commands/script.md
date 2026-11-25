---
description: Director writes the script, prices.json, reel.json and sources assets for a reel
argument-hint: <slug>
---
<!-- Port of .opencode/commands/script.md — keep the two in step. -->
Role: read `.opencode/agents/director.md` once and act as that agent (ignore its `model`/`mode` frontmatter; "press Tab → builder" means: tell the user to run the next slash command here).

Reel: $1. Read AGENTS.md phases "Any reel work", "Script" and "Assets" (read-list files only).
1. Read the story: the screenshot(s) in reels/$1/assets/ and/or a link. A link (in the arguments or the chat) → `python3 engine/article.py <url> --slug $1 --kind reel` → read `news/inbox/$1/article*.md` (PARTIAL/✗ → ask for screenshots). Extract company, ticker, claim, dated events, figures.
2. Cross-check prices on NSE + Yahoo Finance (webfetch). Fill reels/$1/prices.json (points, splitDate, events, checks with nse+yahoo, corporateActions, lastTrade, traded, readAt) and the Data cross-check section of notes.md.
3. Source ≥2 real assets from the web into reels/$1/assets/ and list them in notes.md.
4. Fill reels/$1/reel.json (canvas/pattern/side/accent/tickerY/backgroundMove) respecting rotation. The canvas and accent come from the **colorist** ("choose reels/$1" → reels/$1/color.json, iron gate E-043), never your own pick; the audit's G0 blocks without it.
5. Write the Narration in reels/$1/script.md (Status: draft) by the golden rulebook `studio/SCRIPT-RULEBOOK.md`: hook (four S's) · lock-in (named type) · body 1 · rehook · body 2 · CTA, with its `## Structure` map above the narration. Show me only the narration block and one line on anything unsourced. Wait for my OK, then set Status: locked and tell me to run /vo $1.
