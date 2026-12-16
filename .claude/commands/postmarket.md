---
description: Post-market post — gathers ET and Mint (section feeds) since the 09:15 open, picks the 4–5 things that happened in the session and what to watch next, and builds the evening carousel (with any artwork saved for it). Runs itself at 15:20 IST on market days (GitHub schedule.yml + the RM kick task → build-now) while its switch in RM Inbox → Pre & Post is on.
argument-hint: "[YYYY-MM-DD] [notes]"
---
For market carousels follow engine/SLIDE-REVIEW.md § Market desk and cover options. State the literal event, remove duplicate numbers and disconnected definitions, check ink over the actual art, and supply cited slide 2 marketMoves with signed percentages and named baselines.

Post-market post for **$1** (default: today, IST). Editor 2026-11-26: the Pre & Post tab "will take care of the carousel posts which cater to important events and trade setup … and events that happened in post market". Same pipeline as `/premarket` (`.claude/commands/premarket.md`) with these differences; never spends credits. Slug `postmarket-<date>`.

## Format (editor 2026-11-27) — 8 slides, every post-market post (no summary slide — editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required")
Editor: "a similar one for post market: what happened during the day — stocks, events, etc." Built at 15:20 IST from the session's news (`morning.py gather --session post`); closing figures are confirmed on NSE/BSE after 15:30 before the post is called ready. Sources ET and Mint, second source for every figure, no buy/sell calls.

| # | slot | job | what goes on it |
|---|---|---|---|
| 1 | `signature` | cover: the day's verdict | what the market did and the one reason, as a claim + tension word |
| 2 | `data` | the close (lock-in) | Nifty, Sensex, Bank Nifty with the % of their value, breadth (advances/declines), India VIX |
| 3 | `signature-follow` | why it moved | the driver of the day (policy, global, flows, a heavyweight) + **Follow The Rupee Magazine** in the accent |
| 4 | `data` | sectors | the 2 leading and 2 lagging sectors with their moves |
| 5 | `wild` | the stock story of the day | the single biggest company move and why |
| 6 | `explainer` | stocks in the news (4–6) | results, orders, deals, block deals, regulatory action — one plain sentence each, with the day's move |
| 7 | `proof` | flows, the world and tomorrow (closing) | FII/DII provisional, rupee, Brent, US futures / Asia, tomorrow's calendar (results, data, IPOs) + one closing line — no CTA line (editor 2026-12-01: the "Come back in January / see it this month" tag is gone; the solo follow slide is the one ask) |
| 8 | `end` + `follow` | the solo follow slide | the post's own follow head + sub, written from today's session (`follow.py check`, never a library or recent line), "Follow The Rupee Magazine", no figures |

**Date label, always (editor 2026-11-27):** the cover shows `<D Month> · Close` (e.g. "28 November · Close"); gate "Date label". Slide 3's follow is a subtle footer + the arrow to Instagram's Follow button, not a bold CTA (engine/CAROUSEL.md § Slide 3 nudge).


0. **Job:** `python3 engine/jobs.py start postmarket-<date> "/postmarket <date>" --pipeline carousel --next "gather"`. Market holiday → `jobs.py done`, one line, stop.
1. **Gather:** `python3 engine/morning.py gather --date <date> --session post` → `news/morning/<date>/post-candidates.md`.
2. **Pick 4–5 (storyteller agent):** what moved today and why — the close (Nifty/Sensex/Bank Nifty with two-source closes), sector and stock movers with the reason, results and orders announced in the session, FII/DII provisional flows, block/bulk deals, policy or global news that broke during the day — plus one "set-up for tomorrow" line (results due, events, global cues to watch). No buy/sell calls (SEBI). Two sources per figure; prices NSE + Yahoo. Writes `news/inbox/postmarket-<date>/meta.json` (`"kind": "carousel"`, story = "Post-market, <date>: …") + `article.md`. Checkpoint `jobs.py stage postmarket-<date> picks --next "artwork + carousel"`.
   **An editor's link** in the build note ("Editor's story link: <url>", RM Inbox → Build now, editor 2026-11-27) is a must-include pick: read it with `engine/article.py <url> --slug postmarket-<date>-link --kind carousel` (second source as always) and give it a slide.
2b. **Desk editor — picks (content quality, editor 2026-11-27):** run the **desk-editor** agent "picks postmarket-<date>"; apply its ≤ 3 changes (the storyteller re-picks), max 2 loops.
2c. **The clock is not the idea (editor 2026-11-30, E-077):** the cover and slides tell the day's story, not the time of day — no dawn, sunrise, first light, dusk, sunset or night-sky world, no sun on a horizon, unless the story itself is about time. The date label already says "· Close".
3. **Artwork — chosen by fit (COVER-PLAYBOOK §7e, editor 2026-11-27):** `python3 engine/schedule.py art auto <date> --slot postmarket` → `picks` (the editor's chosen art: use it) or `candidates` (every unused bookmark picture). With candidates, pass them into the carousel's single Opus cover call. AFTER the stories are picked the poster-artist looks at each picture within that call and chooses the one that can carry today's story — `python3 engine/schedule.py art choose <bookmark> <date> --slot postmarket [--image NN.jpg] --note "why it fits"` → prints the id — or none (the bookmarks wait; code-built cover). Then `python3 engine/schedule.py art use <id> postmarket-<date>` (it only reserves it; carousel.py's `art settle` marks it used if the post shows it). `for: cover` → the poster-artist builds the cover from it with a visible thread (`coverTest.lineage` + `lineage.jpg`), its note is the brief. **Either way, record it** on the cover: `coverTest.artwork {offered, looked, chose, why, taste}`. **60/40 (editor 2026-11-30):** 60 % of posts take a bookmark picture, 40 % are our own — but our own still draws on the editor's taste: `python3 engine/schedule.py art taste <slug>` (every picture, used and unused) and `taste {from: [1–3 bookmark ids], took: "…"}`. While fewer than 60 % of the last 10 posts used one, this post must (gate "Artwork 60/40").
4. **Carousel:** `/carousel postmarket-<date>` end to end in the **Format** above (8 slides); started at 15:20 IST, ready ≈ 16:30 IST once the closing figures are confirmed.
4b. **Desk editor — final:** **desk-editor** "final postmarket-<date>" on the render — inside carousel.md step 5's ONE batched review (with the freshness review, same turn), fixes applied together, max 2 rounds in all; then the cover loop is shot once (slide 1 moves, gate "Cover moves", editor 2026-12-01). The post is ready only with the audit PASS **and** the desk-editor PASS.
5. **Land it:** as /premarket step 5 (push: "Post-market post ready for review: …"). Step 6 (editor questions) as /premarket.

**Creative independence (editor 2026-11-29, COVER-PLAYBOOK §10):** the poster-artist invents the cover's world from the day's numbers on its own (no editor input needed): the headline number as a physical thing, the other stories as props, `coverTest.world` written; gate "Data becomes a world".
