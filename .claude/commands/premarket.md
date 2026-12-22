---
description: Pre-market post — gathers ET and Mint (section feeds) since the last close, picks the 4–5 things a trader/investor needs before 9:15, and builds the morning carousel (with any artwork saved for today). Runs itself at 07:00 IST on market days (GitHub schedule.yml + the RM kick task → build-now).
argument-hint: "[YYYY-MM-DD] [notes]"
---

**Writing rules and the fresh reader (editor 2026-12-16, E-105).** Read `studio/COPY-LESSONS.md` before writing. Before the first render run `python3 engine/editorial.py check <slug>` and fix every line it prints (headline names who did what, one home per figure, no dangling "this", no "X is the Y" definition, short company name after the first). After the final render run `python3 engine/cold_read.py run <slug>` (a reader who sees only the exported slides; in a chat give `cold_read.py brief <slug>` to a fresh subagent and store its reply with `cold_read.py save`), fix what it flags, at most two rounds. `jobs.py done` needs its PASS for posts from 2026-12-17.

For market carousels follow engine/SLIDE-REVIEW.md § Market desk and cover options. State the literal event, remove duplicate numbers and disconnected definitions, check ink over the actual art, and supply cited slide 2 marketMoves with signed percentages and named baselines.

Pre-market post for **$1** (default: today, IST). Editor 2026-11-25: "fetch the news items from ET, Mint and Google News, figure out the top 4–5 things before market start which are useful for a trader/investor." Spec: `studio/schedule/README.md`. Never spends credits. Slug `premarket-<date>`.

## Format (editor 2026-11-27) — 8 slides, every pre-market post (no summary slide — editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required")
**Shorter edition** (2026-12-23, switch `12_reserve_stories`, test post only until measured): when the engine counts fewer than five different
stories even after the reserve articles, `edition-size.json` says 7 or 6 slides; the middle story slides go, closing and follow stay last.
Only `engine/reserve_stories.py` writes that file; nobody shortens a post by hand.
Editor: "a mix of macro-economic updates that are going to come today in India or the US market (which may impact India), geopolitical things working out, and then some specific stock events." Sources: ET and Mint (their RSS, `engine/morning.py`) for the news; every figure confirmed on a second source (NSE/BSE, RBI, SEBI, company filings, or the other outlet). No buy/sell calls, no targets (SEBI).

| # | slot | job | what goes on it |
|---|---|---|---|
| 1 | `signature` | cover: the ONE theme of the morning | the biggest thing that sets today's tone, as a claim + tension word (COVER-PLAYBOOK) |
| 2 | `data` | the set-up in numbers (lock-in) | GIFT Nifty vs last close, US close (Dow/Nasdaq), Brent, rupee, yesterday's FII/DII net — one frame |
| 3 | `signature-follow` | global & US events today that reach India | US data due tonight (CPI/jobs/Fed speakers, IST times), big US earnings, the Fed/dollar/yields link + **Follow The Rupee Magazine** in the accent |
| 4 | `proof` | India macro today | data releases (CPI, IIP, GDP, trade), RBI/SEBI/government actions, IPOs opening or listing — each with its time (IST) |
| 5 | `wild` | geopolitics working out | war/ceasefire, tariffs and trade deals, oil supply, China — and the one line on how it reaches Indian stocks |
| 6 | `explainer` | stocks in focus (4–6) | results, orders, deals, block deals, regulatory news — one plain sentence each, company names, no tips |
| 7 | `explainer` | what to watch through the day (closing) | the 3–4 moments with IST times (results after market, US data at 7 pm, a court/RBI decision) + one closing line — no CTA line (editor 2026-12-01: the "Come back in January / see it this month" tag is gone; the solo follow slide is the one ask) |
| 8 | `end` + `follow` | the solo follow slide | the post's own follow head + sub, written from today's set-up (`follow.py check`, never a library or recent line), "Follow The Rupee Magazine", no figures |

**Date label, always (editor 2026-11-27):** the cover shows `<D Month> · Open` (e.g. "28 November · Open"); gate "Date label". Slide 3's follow is a subtle footer + the arrow to Instagram's Follow button, not a bold CTA (engine/CAROUSEL.md § Slide 3 nudge).


0. **Job:** `python3 engine/jobs.py start premarket-<date> "/premarket <date>" --pipeline carousel --next "gather"`. A market holiday (`studio/schedule/market-holidays.json`, or NSE's holiday page says so) → `jobs.py done`, one line, stop.
1. **Gather:** `python3 engine/morning.py gather --date <date>` → `news/morning/<date>/candidates.md`. Feed errors are fine if ≥ 3 feeds answered; otherwise say which and stop.
2. **Pick 4–5 (storyteller agent):** "Pre-market picks for <date> from news/morning/<date>/candidates.json — no script yet." Rules for the pick:
   **An editor's link** in the build note ("Editor's story link: <url>", RM Inbox → Build now, editor 2026-11-27) is a must-include pick: read it with `engine/article.py <url> --slug premarket-<date>-link --kind carousel` (second source as always) and give it a slide.
   - Useful before 9:15 for a trader or investor: overnight global cues (US close, Asian open, GIFT Nifty), flows (FII/DII), stocks in focus (results, deals, block deals, orders, regulatory action), macro/policy (RBI, Fed, inflation data, crude, rupee), IPOs/listings today. Prefer what moves prices TODAY; drop opinion, explainers, "should you buy".
   - Each pick: one line what happened, one line why it matters at the open (the stock/sector/index it touches), two sources (read with `python3 engine/article.py <url> --slug premarket-<date>` for the first, the second outlet's link from the cluster or a fresh search; Google News links are redirects — find the outlet's own page). Prices from NSE + Yahoo as always. No buy/sell calls (SEBI).
   - Writes `news/inbox/premarket-<date>/meta.json` (`"kind": "carousel"`, story = "Pre-market, <date>: …", the picks, `leads`) and `article.md` (the picks with figures and sources). Never names an outlet on screen (T36).
   - Checkpoint: `jobs.py stage premarket-<date> picks --next "artwork + carousel"`.
2b. **Desk editor — picks (content quality, editor 2026-11-27):** run the **desk-editor** agent "picks premarket-<date>"; apply its ≤ 3 changes (the storyteller re-picks), max 2 loops.
2c. **The clock is not the idea (editor 2026-11-30, E-077):** the cover and slides tell the day's story, not the time of day — no dawn, sunrise, first light, dusk, sunset or night-sky world, no sun on a horizon, unless the story itself is about time. The date label already says "· Open".
3. **Artwork — chosen by fit (COVER-PLAYBOOK §7e, editor 2026-11-27):** `python3 engine/schedule.py art auto <date> --slot premarket` → `picks` (the editor's chosen art: use it) or `candidates` (every unused bookmark picture). With candidates, pass them into the carousel's single Opus cover call. AFTER the stories are picked the poster-artist looks at each picture within that call and chooses the one that can carry today's story — `python3 engine/schedule.py art choose <bookmark> <date> --slot premarket [--image NN.jpg] --note "why it fits"` → prints the id — or none (the bookmarks wait; code-built cover). Then `python3 engine/schedule.py art use <id> premarket-<date>` (it only reserves it; carousel.py's `art settle` marks it used if the post shows it). `for: cover` → the poster-artist builds the cover from it with a visible thread (`coverTest.lineage` + `lineage.jpg`), its note is the brief. **Either way, record it** on the cover: `coverTest.artwork {offered, looked, chose, why, taste}`. **60/40 (editor 2026-11-30):** 60 % of posts take a bookmark picture, 40 % are our own — but our own still draws on the editor's taste: `python3 engine/schedule.py art taste <slug>` (every picture, used and unused) and `taste {from: [1–3 bookmark ids], took: "…"}`. While fewer than 60 % of the last 10 posts used one, this post must (gate "Artwork 60/40").
4. **Carousel:** run `/carousel premarket-<date>` (`.claude/commands/carousel.md`) end to end — colorist, slot plan, cover, slides, render, audit, RM Inbox preview — in the **Format** above (8 slides; the picks fill slides 3–7). Keep the run tight: it should be ready before 9:00 IST.
4b. **Desk editor — final:** **desk-editor** "final premarket-<date>" on the render — inside carousel.md step 5's ONE batched review (with the freshness review, same turn), fixes applied together, max 2 rounds in all; then the cover loop is shot once (slide 1 moves, gate "Cover moves", editor 2026-12-01). The post is ready only with the audit PASS **and** the desk-editor PASS.
5. **Land it:** `python3 engine/jobs.py done premarket-<date>`; interactive session → PR + merge; scheduled run → `python3 engine/jobs.py merge premarket-<date>` (the automerge Action puts it on main so RM Inbox shows it). Push notification (one line): "Pre-market post ready for review: <n> stories — <3-word gist each>". It is never posted to Instagram by itself; the editor shares it from RM Inbox.
6. Anything that needs the editor (paid voice, an unclear pick, colour without color.json) → `jobs.py block premarket-<date> "<question>"`, notify, stop.

**Creative independence (editor 2026-11-29, COVER-PLAYBOOK §10):** the poster-artist invents the cover's world from the day's numbers on its own (no editor input needed): the headline number as a physical thing, the other stories as props, `coverTest.world` written; gate "Data becomes a world".
