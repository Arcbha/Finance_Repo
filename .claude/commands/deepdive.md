---
description: Deep-dive carousel — the midday or evening post on ONE subject (a stock/company, a sector or a macro theme) chosen from that edition's menu in RM Inbox (or the menu's top pick after an hour). 8 slides, no summary slide; usually not a repeat of the day's pre/post-market posts (DEEPDIVE §3).
argument-hint: "<midday|evening> [YYYY-MM-DD] [note]"
---
Deep dive, **$1** edition, **$2** (default today, IST). Slug `$1-<date>`. Read `studio/schedule/DEEPDIVE.md` first — the agenda, the lens, the usually-not-a-repeat rule and the 8-slide format (§5). Never spends credits.

0. **Job:** `python3 engine/jobs.py start $1-<date> "/deepdive $1 <date>" --pipeline carousel --next "story"`.
1. **The subject:** `news/deepdive/<date>/$1.json` → the candidate named in `chosen` (the editor's pick, status `chosen`) or else `top` (status `auto`); the editor's `note` there (and the build request's note) is a brief — follow it. Set `"status": "building"`. No menu file (the menu run failed) → run `/deepdive-menu $1 <date>` steps 1–3 yourself and take the top candidate.
   Re-check DEEPDIVE §3 now (the post-market post may have been made since the menu): if the subject became a repeat and isn't the day's big story (§3 exception), take the next candidate that isn't, and note why; a chosen pick from the editor is always built as chosen.
2. **The story:** `python3 engine/article.py <first source> --slug $1-<date> --kind carousel`, then the second source as a lead → `news/inbox/$1-<date>/` (`meta.json` `"kind": "carousel"`, story = "<Midday|Evening> deep dive, <date>: <subject> — <angle>", `notes` = the editor's note). Facts: two sources per figure; prices NSE + Yahoo as always.
3. **Artwork:** `python3 engine/schedule.py art auto <date> --slot $1`; for each pick `python3 engine/schedule.py art use <id> $1-<date>` (the poster-artist builds the cover from it; its note is the brief). None → the normal cover flow.
4. **Carousel:** `/carousel $1-<date>` end to end in the **8-slide deep-dive format** (DEEPDIVE §5) — colorist, slot plan, cover, slides, spacer, render, audit, RM Inbox preview. No summary/receipt slide: closing + CTA on slide 7, solo follow slide 8.
5. **Desk editor — final:** **desk-editor** "final $1-<date>" (also checks it's one subject explained in depth, not a roundup, and not a repeat unless it is the day's big story explained far beyond the roundup slide); max 2 loops. Ready only with the audit PASS and the desk-editor PASS.
6. **Land it:** set the menu file `"status": "built"`, `"slug": "$1-<date>"`; `python3 engine/jobs.py done $1-<date>`. One final line: `$1-<date> · carousel · audit PASS|FAIL (<gates>) · <cover line>`.
