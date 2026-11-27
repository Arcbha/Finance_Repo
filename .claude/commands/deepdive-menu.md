---
description: Deep-dive menu — 4–5 ranked candidate subjects (one stock/company, sector or macro theme each) for the midday or evening deep dive, never a repeat of the day's pre/post-market posts. Runs itself at 10:30 / 18:30 IST on market days; RM Inbox shows it as a newsletter to choose from.
argument-hint: "<midday|evening> [YYYY-MM-DD]"
---
Deep-dive menu for the **$1** edition of **$2** (default today, IST). Read `studio/schedule/DEEPDIVE.md` first — it is the agenda; follow it exactly. Never spends credits. Output: `news/deepdive/<date>/$1.json` (§4 of DEEPDIVE.md). No carousel is built here.

0. **Job:** `python3 engine/jobs.py start menu-$1-<date> "/deepdive-menu $1 <date>" --pipeline carousel --next "gather"`. A market holiday → `jobs.py done`, stop.
1. **Gather:** `python3 engine/morning.py gather --date <date> --session post --top 25` (news since the 09:15 open; for the midday edition add the pre-market file `news/morning/<date>/candidates.json` as background). Also scan Mint and ET (markets, companies, economy) for explainers in the news today.
2. **Exclusions (DEEPDIVE §3):** list every story in `news/inbox/premarket-<date>/` and `news/inbox/postmarket-<date>/` (meta.json picks, article.md), `studio/carousels/{premarket,postmarket}-<date>/carousel.json`, the other edition's `news/deepdive/<date>/*.json` (its `chosen` or `top`), and the deep-dive subjects of the last 7 days (`news/deepdive/*/*.json`). Write them in `excluded`.
3. **Candidates (storyteller agent):** "Deep-dive menu, $1 edition, <date> — DEEPDIVE.md §2–4." 4–5 candidates, ranked, at least one each of stock/company, sector and macro; midday = in play in today's session, evening = the bigger read worth understanding tonight. For each: lens, subject, the cover claim (≤ 9 words, a tension word), why today, the angle nobody's headline made, why it's not a repeat, the 2–3 figures it would stand on, two sources that both contain those figures (ET/Mint + a primary page; `python3 engine/article.py <url>` to read). No buy/sell calls.
4. **Desk editor — picks:** **desk-editor** "picks menu-$1-<date>" judges the menu against DEEPDIVE.md (not a repeat, useful today, balanced lenses, sourced, safe) and may reorder or swap ≤ 2 candidates; 1 loop.
5. **Write** `news/deepdive/<date>/$1.json` with `"status": "menu"`, `made` (now, IST), `decide_by` (the edition's build time from `studio/schedule/recurring.json`: midday 11:30, evening 19:30), `top` = the first candidate. `python3 engine/jobs.py done menu-$1-<date>`.
6. End with one line: `menu · $1 · <date> · <n> candidates · top: <title>`.
