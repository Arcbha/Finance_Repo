# The day's four posts, and the two deep dives (editor 2026-11-27)

Editor 2026-11-27: "1 for Pre and 1 for post. then one Mid day post (could be of one specific stock or specific sector or one
macroeconomic) and then one evening detailed post (could be of one specific stock/company or specific sector or one macroeconomic
things taking place). The two detailed ones, mid day one and evening one should not be a repeat of pre and post — our agendas
should be different. Content writer agent or whichever agent in charge of this needs to have full clarity around."

This page is that clarity. The **storyteller** (menus, picks, script) and the **desk-editor** (judging both) read it before any
pre-market, post-market, midday or evening work.

## 1. Four posts, four different jobs

| Post | Time (IST, market days) | Job | Shape | Account (old plan — §6: most weekly left now wins) |
|---|---|---|---|---|
| **Pre-market** | 07:00 build | the **morning roundup**: the 4–5 things to know before 9:15 | many stories, one frame each | Google |
| **Midday deep dive** | menu 11:30 → build 12:30 (every day — weekends and NSE holidays too) | **one subject that is in play today**, explained to the bone: why it is moving / mattering *now*, the mechanism, what to watch | one subject, 8 slides | Outlook |
| **Post-market** | 15:20 build | the **session roundup**: what the market did today and why, tomorrow's set-up | many stories, one frame each | Google |
| **Evening deep dive** | menu 18:30 → build 19:30 | **one slower, bigger read** — the "newsletter" post: a company's business/results/deal, a sector's structural shift, or a macro theme, with history and context; what it means for an investor over months, not minutes | one subject, 8 slides | Outlook |

Roundups go **wide** (many stories, one frame each). Deep dives go **deep** (one subject, every slide adds a layer).

## 2. What a deep dive's subject can be (the lens)
Exactly ONE of:
- **stock / company**: one listed company (results, an order, a deal, a management change, a regulatory hit, an unusual move);
- **sector**: one industry (banks, IT, auto, pharma, cement, defence, PSU, power, metals, FMCG …): what is shifting for all of it;
- **macro**: one economy-wide force (RBI/rates, inflation, rupee, crude, FII flows, GDP/IIP/trade data, the budget, a Fed/US/China/tariff development reaching India).

## 3. Usually not a repeat — the agenda rule
By default a deep dive is a **different** story from that day's pre-market and post-market posts and the other deep dive. This is a
strong default, not an absolute ban (editor 2026-11-27: "Not necessary — it could be Nasdaq crashed and we cover it in a single slide of post-market and also we do a deep dive. But usually we should not end up doing that."):
- **The exception — the day's big story:** when one story is big enough to deserve both a roundup slide and a full explainer (Nasdaq
  crashes, RBI surprises, a heavyweight's results shock the market), it may be the deep dive too. Then the deep dive must go far
  beyond the roundup slide (the mechanism, history, who wins and loses, what to watch), and the menu says why in `not_a_repeat`
  ("covered as one slide in post-market; big enough to explain in full because …"). At most one such candidate per menu, and not
  on most days — the desk-editor pushes back if it becomes a habit (more than about once a week).
- **Usually-excluded subjects** (the menu lists them and why): every pick in `news/inbox/premarket-<date>/meta.json` and
  `postmarket-<date>/meta.json` (and their `carousel.json` stories), the other edition's chosen subject
  (`news/deepdive/<date>/<edition>.json`), and any deep-dive subject of the **last 7 days** unless there is genuinely new news on it.
- A company or theme that appeared as **one line** in a roundup may become a deep dive **only with a new angle** the roundup never
  made (the menu says the angle in one line: "pre-market said X; this explains Y"). When in doubt, and the story isn't the day's
  big one, pick something else.
- **Different lenses on the same day**: if midday is a stock, the evening prefers a sector or macro (and the other way round), unless
  the day's biggest story clearly wins; the menu offers at least one stock/company, one sector and one macro candidate.
- Midday leans **live** (in play in today's session); evening leans **reflective** (the thing worth understanding tonight).
- **Closed days** (editor 2026-11-29: "for leave days the mid day 2 posts to continue"): the midday menu + deep dive still run on weekends and NSE holidays (pre-market, post-market and evening don't). With no session, midday picks what the weekend/holiday news moved or what sets up the week ahead, or a slower company/sector/macro read; figures are the last close, never framed as "today's move".

## 4. The menu (11:30 and 18:30)
`/deepdive-menu <midday|evening> <date>` writes `news/deepdive/<date>/<edition>.json` — 4–5 candidates, ranked, top first:

```json
{"date": "2026-11-28", "edition": "midday", "status": "menu", "made": "…+05:30", "decide_by": "2026-11-28T12:30:00+05:30",
 "excluded": [{"subject": "RBI policy", "why": "pre-market slide 4"}],
 "top": "c1",
 "candidates": [{"id": "c1", "lens": "stock|sector|macro", "subject": "Tata Motors",
   "title": "≤ 9 words, the claim the cover would make", "why_today": "one sentence: why this, today",
   "angle": "one sentence: what the post explains that nobody's headline did", "not_a_repeat": "one sentence (vs pre/post/the other edition)",
   "figures": ["the 2–3 numbers it would stand on"], "sources": [{"outlet": "…", "url": "…"}, {"outlet": "…", "url": "…"}]}]}
```
RM Inbox → Pre & Post shows it as a newsletter. **Build this** (with an optional note) → `status: chosen` + a build request.
**Skip today** → `status: skipped`. No choice by `decide_by` → the scheduler takes `top` (`status: auto`) and builds it with the
bookmark that fits the subject (`schedule.py art auto <date> --slot <edition>` → candidates → `art choose`, COVER-PLAYBOOK §7e; slot `any` art is taken too).

## 5. The deep-dive carousel (8 slides, no summary slide)

**Shapes (editor 2026-11-29, studio/SHAPES.md):** the table below is the default job order; a deep dive now picks a story shape first (case-file · your-money · panorama · versus · zoom) and its slides follow that spine inside these slots (slide 3 follow, CTA on 7, solo follow on 8 stay).

A macro or sector deep dive is made practical (SCRIPT-RULEBOOK §11, editor 2026-11-28): named companies, the P&L / balance-sheet
effect in the same slide as the cause, and what their stocks did — named companies first; only if the news can't be tied to
named companies, the closest practical capital-market or sector impact (sector index, yields, rupee, FD/loan rates).

| # | slot | job |
|---|---|---|
| 1 | `signature` | cover: the claim about this ONE subject (COVER-PLAYBOOK) |
| 2 | `data` / `proof` | lock-in: the one number that makes it matter today |
| 3 | `signature-follow` | what happened / the context, + Follow The Rupee Magazine (engine/CAROUSEL.md § Slide 3) |
| 4 | `explainer` | the mechanism: how it works (the business, the rate, the supply chain) |
| 5 | `wild` | the non-obvious insight (rehook) — what most coverage missed |
| 6 | `data` / `proof` | the evidence: history, peers, the trend |
| 7 | `explainer` | what it means and what to watch next (dates, levels, triggers) + the closing line — no CTA line (editor 2026-12-01: the "Come back in January / see it this month" tag is gone; the solo follow slide is the one ask) |
| 8 | `end` + `follow` | the solo follow slide: its own head + sub from this subject (studio/follow/README.md, `follow.py check`) |
Slugs `midday-<date>` and `evening-<date>`. Two sources per figure, ET/Mint + a primary source, no buy/sell calls (SEBI),
the outlet never named on screen. A post is ready only with the engine audit PASS and the desk-editor PASS.

## 6. Accounts (Claude plan usage)
A carousel uses about half of one account's 5-hour window. **Account choice is `engine/accounts.py rank()`** (editor 2026-12-01, replacing
"most weekly usage left first" of 2026-11-29; before every run `engine/claude_usage.py` reads each account): (1) **weekly deadline first**: weekly % left ÷
hours to its weekly reset, so what is about to refill is used first; (2) **equal → balance**: pressures within 20 % → keep the account whose 5-hour window is
already open, then the one with more weekly left, so both run dry together; (3) **stagger the 5-hour windows**: never open two together; an account below 25 %
in its window hands over to the other (if that has ≥ 40 %), a spent window (< 5 %) goes last, so one account is always fresh when the other runs out.
`python3 engine/accounts.py explain main B` prints the reason for each; tests `python3 -m unittest engine.test_accounts`. The RM Inbox chat (studio/chat/README.md)
uses the same order. The Account column
above is history only; the per-post preference no longer decides. Every account at its limit → the run waits and continues by itself after the reset.
**Weekly guard:** when every account has < 15 % of its weekly limit left, the evening deep dive is skipped that day (pre, post and
midday still run). Watch the weekly bars in RM Inbox → Pre & Post → Claude usage left.
