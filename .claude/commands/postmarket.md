---
description: Post-market post — gathers ET, Mint and Google News since the 09:15 open, picks the 4–5 things that happened in the session and what to watch next, and builds the evening carousel (with any artwork saved for it). Runs itself at 17:45 IST on market days via /run-due once switched on in RM Inbox → Pre & Post.
argument-hint: "[YYYY-MM-DD] [notes]"
---
Post-market post for **$1** (default: today, IST). Editor 2026-11-26: the Pre & Post tab "will take care of the carousel posts which cater to important events and trade setup … and events that happened in post market". Same pipeline as `/premarket` (`.claude/commands/premarket.md`) with these differences; never spends credits. Slug `postmarket-<date>`.

0. **Job:** `python3 engine/jobs.py start postmarket-<date> "/postmarket <date>" --pipeline carousel --next "gather"`. Market holiday → `jobs.py done`, one line, stop.
1. **Gather:** `python3 engine/morning.py gather --date <date> --session post` → `news/morning/<date>/post-candidates.md`.
2. **Pick 4–5 (storyteller agent):** what moved today and why — the close (Nifty/Sensex/Bank Nifty with two-source closes), sector and stock movers with the reason, results and orders announced in the session, FII/DII provisional flows, block/bulk deals, policy or global news that broke during the day — plus one "set-up for tomorrow" line (results due, events, global cues to watch). No buy/sell calls (SEBI). Two sources per figure; prices NSE + Yahoo. Writes `news/inbox/postmarket-<date>/meta.json` (`"kind": "carousel"`, story = "Post-market, <date>: …") + `article.md`. Checkpoint `jobs.py stage postmarket-<date> picks --next "artwork + carousel"`.
3. **Artwork:** `python3 engine/schedule.py art pick <date> --slot postmarket` → `art use <id> postmarket-<date>` for each (cover / wild / slide as in /premarket).
4. **Carousel:** `/carousel postmarket-<date>` end to end; ready by ≈ 19:00 IST.
5. **Land it:** as /premarket step 5 (push: "Post-market post ready for review: …"). Step 6 (editor questions) as /premarket.
