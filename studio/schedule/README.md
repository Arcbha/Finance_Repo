# Schedule — artwork for later posts, posts that run in the future, the pre-market post (editor, 2026-11-25)

> "An interface where I can save an artwork to be used in, for example, tomorrow morning's post. Also a time where Claude
> will auto-kick the process of creating a story, like at 8 AM: fetch the news items from ET, Mint and Google News, figure
> out the top 4–5 things before market start which are useful for a trader/investor. Essentially scheduling the backend
> of a post for a run in the future."

## How it runs
| What | Where | Tool |
|---|---|---|
| Artwork shelf | `studio/artwork/<id>/art.<ext>` + `art.json` (use_on date or `next`, slot, role, note, status) | `engine/schedule.py art add/list/pick/use` |
| Future runs | `studio/schedule/items/<id>.json` (kind, run_at IST, links, brief, artwork, status) | `engine/schedule.py add/list/due/start/finish` |
| Daily runs | `studio/schedule/recurring.json` (the source of truth) — `premarket` 07:00 · `midday-menu` 11:30 → `midday` 12:30 IST every day (weekends and holidays too, editor 2026-11-29) · `postmarket` 15:20 · `evening-menu` 18:30 → `evening` 19:30 IST, Mon–Fri; the market-day runs skip `market-holidays.json` | same |
| Pre-market news | `news/morning/<date>/candidates.{json,md}` (ET + Mint section RSS since the last 15:30 close — no general Google News since 2026-11-26; feeds and weights in `morning.json`) | `engine/morning.py gather` |
| The clocks | GitHub `.github/workflows/schedule.yml` (07:03 · 10:33 · 11:33 · 15:23 · 18:33 · 19:33 IST + hourly :47) **and** the **RM kick** scheduled tasks (07:02 · 10:32 · 11:32 · 15:22 · 18:32 · 19:32 IST) → the RM clock session → `engine/kick.sh` → build-now (§ Two clocks). The old RM scheduler (07:45/12:45/17:45/21:45 → `/run-due`) never existed on the account (E-059) | ids in `studio/schedule/scheduler.json` |
| Landing on main | unattended runs call `jobs.py merge <slug>` → `.github/workflows/automerge.yml` merges the branch | RM Inbox previews read main |

- **07:00 IST, market days:** `/premarket` → gather → the storyteller picks 4–5 (global cues, flows, stocks in focus, macro,
  IPOs; two sources each; no buy/sell calls) → today's saved artwork goes in (cover / WILD / slide) → `/carousel` end to end →
  preview in RM Inbox → push notification "Pre-market post ready for review", aimed at ≈ 9:00 before the 9:15 open.
  Starts 07:00 (editor 2026-11-27) so the carousel is ready well before the open.
- **15:20 IST, market days (when on):** `/postmarket` → `morning.py gather --session post` (news since the 09:15 open) → the session's
  4–5 events + tomorrow's set-up (closing figures confirmed on NSE/BSE after 15:30) → artwork with `slot: postmarket` → `/carousel postmarket-<date>`.
- **Any other scheduled run**: carousel/poster items are queued by the hourly GitHub scheduler (:47) or the next RM kick; reels and
  custom items have no clock of their own — scheduled from the chat they get a one-shot scheduled task at the exact minute (→ `/run-due`).
- Nothing is ever posted to Instagram by itself, and no credits are spent: voice, paid SFX and editor sign-offs stop the
  run with a question (`jobs.py block`) and a push notification. Usage limit mid-run → build-now continues it on the next account, or after the reset (:00/:11/:41 cron, RM kick).

## From the chat
- "Save this for tomorrow's morning post as the cover: <note>" + the image → `python3 engine/schedule.py art add <file> --use-on <date> --slot premarket --for cover --note "…"` (`--use-on next` = whichever morning post comes next).
- "Carousel on <link> at 6 pm tomorrow" → `python3 engine/schedule.py add carousel --at "<date> 18:00" --link <url> [--brief "…"] [--art <id>]`, then a one-shot scheduled task at that minute that runs `/run-due`.
- `/premarket [date]` runs the morning post now; `/run-due` runs whatever is due.

## RM Inbox (rm-inbox repo — files it commits to Arcbha/Finance_Repo `main`)
Built 2026-11-25: News takes a link alone; the **Plan** tab has the pre-market switch, Save artwork, Schedule a post, Coming up and the Artwork shelf. The contract below is what the page writes — change it here first, then `app.js` in rm-inbox, in one session with both repos attached.

**1 · News by link** (already works): the news form's link → `news/inbox/<slug>/meta.json`
`{"story", "url", "kind": "reel|carousel|poster", "notes", "images": [], "added"}` — or `news/queue/<stem>.json` =
`{"url", "slug"?, "kind"?, "note"?}`. The **news** Action reads it within a minute; a failure appears as `read_error` in
meta.json (show it, offer screenshot upload).

**2 · Artwork tab** — upload one picture (keep the original file; any image, a short video or PDF) and fill:
| Field | Values → JSON |
|---|---|
| Use for | Next morning post → `"use_on": "next"` · A date (picker) → `"YYYY-MM-DD"` · Just keep it → `null` |
| Slot | Pre-market post → `"premarket"` · Post-market post → `"postmarket"` · Any post → `"any"` |
| Use as | Cover → `"cover"` · WILD slide → `"wild"` · A slide → `"slide"` · Claude decides → `"any"` |
| Title, Note | free text (the note is the brief: "make the bull the cover, keep the red") |

Commit both in one commit: `studio/artwork/queue/<stem>.<ext>` (the bytes) and `studio/artwork/queue/<stem>.json` =
`{"file": "<stem>.<ext>", "use_on", "slot", "for", "title", "note", "added": "<ISO>"}`; `<stem>` = `upload-<unix ms>`.
Shelf view: every `studio/artwork/*/art.json` (thumbnail `studio/artwork/<id>/<file>`, status saved / used, `used_by`).
Errors: `studio/artwork/queue/<stem>.error.txt` (Retry = delete it; Remove = delete the stem's files).

**3 · Schedule tab** — fields: Kind (Carousel · Poster · Reel visuals · Custom), Run at (date + time, IST), Story link(s)
(first = the story, more = second sources), Brief, Artwork (multi-pick from the shelf, by id), Slug (optional).
Commit `studio/schedule/queue/<stem>.json` =
`{"kind", "run_at": "YYYY-MM-DD HH:MM", "tz": "Asia/Kolkata", "links": [], "brief", "artwork": [ids], "slug"}`.
Upcoming view: `studio/schedule/items/*.json` (status pending / started / done / failed / cancelled; Cancel = set
`"status": "cancelled"`), daily runs: `studio/schedule/runs/*.json`. Switches: `recurring.json` → `runs[id=premarket|postmarket].enabled`.
Changing a time there also needs `schedule.yml`'s timer and the RM kick task moved (ask Claude; `python3 engine/rules_check.py` flags a clock that no longer matches).

## Top 5 now (editor 2026-11-25: "an easy button that launches a Claude Code instruction to fetch the top 5 news")
RM Inbox → Plan → **Market now** → *Top 5 now* (optional focus note) commits `studio/schedule/now/now-<IST stamp>.json`
`{"mode": "brief", "note", "added", "status": "pending"}`. `.github/workflows/market-now.yml` runs at once: `engine/morning.py gather`
→ Claude Code headless with `engine/prompts/market-now.md` (phase-aware: pre-open / live / post-close / closed; two sources per
point; no buy/sell calls) → `news/morning/<date>/brief-<HHMM>.json` + `.md`, checked by `engine/market_now.py finish`
(exactly 5 points, sources, no calls) → the request gets `status: done|failed` (+ `error` in plain words) and the page shows the
5 points (≈ 3 min). *Make it a carousel* schedules a carousel from the brief at the next scheduler slot.
- **Auth:** the Actions repository secret `ANTHROPIC_API_KEY` holds the editor's **Claude plan OAuth token** (`sk-ant-oat…`, made with
  `claude setup-token`; editor 2026-11-26: "It's not a API key, it's a OAuth token"). Runs use the Pro plan's usage — no per-run
  billing; a run that hits the plan's usage limit says so. A secret named `CLAUDE_CODE_OAUTH_TOKEN` works too.
- From the chat: `python3 engine/market_now.py request --note "…"` + push to main, or just ask for the top 5 here.
- Claude in the Action gets Read/Write/Edit/Glob/Grep/WebFetch/WebSearch and two engine scripts; no git credentials.

## Build now (editor 2026-11-26: "get the above three, both optional")
RM Inbox → Add → News now takes an optional **Note** (→ meta.json `notes`) and an optional **Cover art reference** (→
`studio/editor-assets/<slug>/cover-inspiration.<ext>` + note.md, meta.json `cover_ref`; inspiration for the cover's treatment,
never its subject — COVER-PLAYBOOK §8). **Send & build now** also commits `studio/schedule/build/build-<IST stamp>-<slug>.json`
`{"slug", "kind", "note", "added", "status": "pending"}` → `.github/workflows/build-now.yml`: waits for the news Action to read
the link, installs the studio engine + Chromium + ffmpeg + Claude Code, runs `engine/prompts/build-now.md` (the house /carousel,
/poster or /reel-visual command, agents included, unattended), and pushes the result to main → RM Inbox → Studio; the request
gets `status: done|failed` (+ `verdict` / `error`), shown in Today → Coming up. `python3 engine/build_now.py request <slug>`
does the same from the chat.
- Auth: the same `ANTHROPIC_API_KEY` secret = the Claude plan OAuth token: builds use the Pro plan's usage, no per-run billing.
  A full carousel is a big run and can reach the plan's 5-hour usage limit: the work so far is saved; tap Build now again after
  the reset to continue.
- No voice, no ElevenLabs/OpenRouter spend, no posting (Seedream artwork via `engine/seedream.py` is pre-authorised, editor 2026-12-07); gates are fixed by the command's loops, never weakened.

## Tokens per finished post (Archit, 2026-12-24)

`engine/token_ledger.py <slug>` (one post, attempt by attempt) · `--all` (the last 14 days and the run of finished posts within the target).
`engine/dev_usage.py add <file>` · `report`: what the project's own sessions used while building the studio, kept apart in `studio/dev-usage.json` (measured per session, never per change; RM Inbox shows its `total`).
`build_now.finish` writes `studio/post-tokens.json` after every build; RM Inbox → Studio → Analytics shows it. Targets for one finished
post, failed attempts included: DeepSeek 25,000 · Sol 25,000 · Opus 20,000 · Sonnet 40,000 · all 110,000. Every receipt also says which
engine version, commit and switches made it (`engine`, `commit`, `phases`).

## Learning & Improvement (Archit, 2026-12-25)

RM Inbox → Studio → Analytics → Learning & Improvement shows today, yesterday, seven days (with the seven before) and lifetime. No model is asked and nothing is scheduled:
- `studio/learning-board.json` · `engine/learning_board.py save`, written by `build_now.finish`: one row per IST day (posts, first tries, tokens, dollars,
  reviews, repeats); every key is explained at the top of that file. Usage records began on 4 December 2026, so lifetime starts there. `learning_board.py day [date]` prints one day.
- `learnings/index.json` on the `learnings` branch (format: that branch's README): the page reads it directly and never writes it. Its texts are the other
  account's: shown as plain text only, pull requests linked by number only, areas starting with `handoff-test` left out.
- `studio/benchmarks/milestone.json` (written by the milestone scorecard's own code): the five-post milestone. The page prints its verdict and never counts a second one.
- Before and after = the same day rows: 15-21 December (agents still steered builds), the three days before the last three, and the last three.
- `studio/benchmarks/history.json` (recovered failures) and `studio/dev-usage.json` (our own sessions; a day has a figure only where two readings enclose it).

## Seedream artwork and usage

Manual requests, schedules, Pre-market, Post-market, Midday, Evening, Daily News, and chat fixes share the `build-now` queue.
Opus directs the cover and plans the slide visuals. The same brief gives every production entry point the keep, reimagine and new artwork routes, plus the fixed-camera motion plan in `engine/prompts/art-direction.md`. Sol calls the shared Seedream tool for all new and edited art, then lays out,
renders and reviews the result. Seedream 5.5 generates covers, slide 2, standalone poster and reel artwork. Seedream 5.0 Flash generates new image art
from slide 3 onward. The visual reviewer can request a targeted 5.5 refinement. Existing approved artwork is reused on
resumes and copy fixes when it still fits. Cover-only requests stay on slide 1. The alternate post-market provider trial is an isolated experiment outside this queue.

The role server receives the `SEEDANCE_API_KEYS` GitHub Actions secret. Activate Dola-Seedream 5.5 and Dola-Seedream 5.0 Flash in its BytePlus project.
The image tool accepts local references and saves a source receipt alongside each image. See `engine/prompts/seedream-art.md`.
An inactive Flash model falls back to 5.5 and records the reason in the usage receipt. Other provider errors block the affected art stage.

RM Inbox → Pre & Post → Provider usage reads monthly image counts and provider-reported output tokens from the Studio ledger in
IST. Studio Analytics displays the same receipts by post and attempt. Dollar values are estimates at published list rates before
credits or discounts. Optional GitHub Actions variables `SEEDREAM_MONTHLY_BUDGET_USD` and `SEEDREAM_MONTHLY_TOKEN_BUDGET`
add percentage bars against your Studio targets. These are tracker targets. Use BytePlus Free Credits Only Mode to pause
provider inference at the end of the free allowance.

## RM Inbox layout (editor 2026-11-26)
Tabs: **Pre & Post** · **Newsroom** · **Bookmarks** · **Studio** · **More**. There is no separate artwork upload any more
("make saving easy … only bookmark tab"): every picture is saved as a bookmark, and every artwork picker lists the
bookmarks that have pictures.
- **Pick a bookmark as artwork** (Pre/Post cover, Schedule artwork): one commit writes `studio/artwork/bm-<bookmark id>/`
  `art.json` + the bookmark's first picture (its blob reused) — `{"id": "bm-<id>", "file", "title", "note", "status": "saved",
  "use_on": "next"|null, "slot": "premarket|postmarket|any", "for": "cover", "by": "rm-inbox", "bookmark": "<id>"}`. Pre/Post:
  one per post; tapping it again (or picking another) deletes that folder. Runs take it with `art pick <date> --slot …`.
- **Pre & Post → Build now** commits `studio/schedule/build/build-<IST stamp>-<kind>-<date>.json` `{"slug": "<kind>-<date>",
  "kind": "premarket|postmarket", …}` → the build-now Action runs `/premarket` or `/postmarket` for today at once.
- **Newsroom** — News (cover art reference: upload or a bookmark → `studio/editor-assets/<slug>/cover-inspiration.<ext>`,
  meta.json `cover_ref` + `cover_bookmark`), Schedule (+ the scheduled list), Reference.
- **Studio** — newest version per post only (`engine/previews.py`) and **Delete** per post.
- **Pre & Post → Market calendar** (editor 2026-11-28: "add NSE calendar"): reads `recurring.json` (the six runs' `at` + `enabled`) and
  `market-holidays.json` (`"<year>": [dates]` lists = closed days the posts skip; `"names": {date: name}` = labels). Adding a year =
  one list + its names; the page needs no change.
- **More → Playbook** (editor 2026-11-28: "Playbook can be more, make sure it comes in app for me to see"): `studio/PLAYBOOK.md`
  rendered in full, each `## ` section collapsible; read live, so every learner edit shows on the next open.

## Carousels end to end from RM Inbox (editor 2026-11-26)
> "Let's target carousels only … so that everything can be done from there."

| In the app | Request (`studio/schedule/build/<stem>.json`, kind) | What runs |
|---|---|---|
| Newsroom → Send & build now | `carousel` / `poster` | `/carousel` or `/poster` end to end |
| Pre & Post → Build now | `premarket` / `postmarket` | `/premarket` or `/postmarket` for today |
| Pre & Post → Top 5 now → Make it a carousel | `carousel` (story `top5-<stamp>`, leads = the brief's sources) | `/carousel` |
| Studio → Edit… (sheet: words in place, areas drawn on the slide + action, colour mood or exact colour, replace picture, notes) | `revise` + `"edits"` + `<stem>-slideN.png` (marked) / `-picture.*` | apply exactly those edits (colour: moods → colorist, exact colour → editor palette), re-render, audit |
| Studio → Edit… → Save caption | — (writes `caption` in carousel.json + previews index) | nothing to rebuild |
| Studio → Published / Not posted | `rate` | `/rate` |
| Live bar → Needs you → Send | `resume` + the answer | `jobs.py unblock` + continue the job |
| Live bar → Needs you in the Claude app → Open the chat | — (job on a `claude/*` branch, `where: chat`, `session_url`) | you answer in that chat |
| Live bar → Retry | same kind again | — |
| (nothing — automatic) a chat job silent for 60 min | `continue` (`branch`, `from_updated`; by `jobs.py autoqueue` on every RM kick + hourly schedule.yml) | merge the chat's branch, `jobs.py adopt`, carry the job on (studio/jobs/README.md § 2) |
| Newsroom → Schedule (carousel/poster), daily pre/post | hourly `.github/workflows/schedule.yml` → `schedule.py github-queue` **and** the RM kick scheduled tasks → `engine/kick.sh` (E-057) | build-now |

- **build-now** runs requests one at a time, the scheduler's and the app's before those a chat queued, oldest first (E-510); a chat's build does not start in the 20 minutes before a scheduled post (E-511). It dispatches itself again while any wait.
- **Claude accounts** (`engine/claude_run.sh`, `engine/accounts.py`, state `studio/schedule/accounts.json`): secrets
  `CLAUDE_TOKEN_A`, `CLAUDE_TOKEN_B` (or `ANTHROPIC_API_KEY_2`) (+ the original `CLAUDE_CODE_OAUTH_TOKEN` / `ANTHROPIC_API_KEY` as `main`). A usage-limit
  notice marks that account limited (reset time read from the notice, else retried in 60 min — a 5-hour window counts from the
  session's start, so it can reset sooner) and the same task continues on the next account. Every account limited → the request
  is `limited` with `retry_at`; build-now's half-hourly schedule (:00/:11/:41) continues it by itself. Limited accounts are still
  tried last, never skipped. **A failed run fails over too** (editor 2026-11-30): a crash, non-zero exit, overload/5xx, an
  attempt that ran out of the step's time (`CLAUDE_RUN_BUDGET_S`) or an exit 0 without the post (`CLAUDE_RUN_CHECK` →
  `build_now.py check <id>`) is recorded (`accounts.json` `last_fail`, `last_fail_at`) and runs once more on the next account
  with the continue note; if the run had no time or account left, `finish` sets the request `status: retry` with `avoid`
  (that account goes last) and build-now runs it again. One failure retry per request; paid steps are never redone (the
  note says `jobs.py block`).
- **Session cost** (editor 2026-11-30): `claude_run.sh` reads the account's 5-hour % used before and after each attempt
  (`engine/claude_cost.py`) → `/tmp/claude_cost.json`; `build_now.py finish` stores it as `cost` = `{session_pct, weekly_pct,
  account, accounts, by_account:{<label>:{session_pct, weekly_pct, minutes}}, tokens:{input, output, cache_read, cache_write,
  total}?, minutes, failovers?, window_reset?, kind, total_pct?, runs?}` on the request, the job (`studio/jobs/<slug>.json`) and
  the post's entry in `studio/previews/index.json` (RM Inbox → Studio shows "54% of a session · Google"), and appends
  `studio/usage-runs.jsonl` (`{at, kind, slug, account, accounts, session_pct, weekly_pct, tokens, minutes, status}`, one line
  per run, union-merged; market-now as kind `top5`). % = used_after − used_before per attempt, summed over attempts and
  accounts; a window that reset mid-attempt counts used_after + (100 − used_before) (an upper bound). Other runs on the same
  account at the same time inflate it.
- **Publication state** (Phase 7 P1, 2026-12-19): `engine/jobs.py done` writes `state` (`ready`, or `needs-repair` when
  closed with `--force` past failing checks) and `issues` (≤ 12 lines) on the post's entry in `studio/previews/index.json`;
  `jobs.py published <slug>` → `published`. RM Inbox → Studio shows Needs repair · n / Ready to publish / Published. A figure
  no cited fact holds blocks `done` even with `--force` (engine/preflight.py).
- **Usage left** (editor 2026-11-27): `.github/workflows/usage.yml` (every 3 h, RM Inbox → Pre & Post → Claude usage left →
  Refresh → `repository_dispatch` `usage-refresh`, only Contents write needed; a change to the check on main; and the last step of every build-now / market-now run) runs `engine/claude_usage.py` → `studio/usage.json`
  `{updated, accounts:[{label, ok, session:{left, resets_at}, weekly:{left, resets_at}, error?, limited_until?}]}` (% left, ISO
  UTC) → `engine/usage_push.sh` force-pushes it as the only commit of the `usage` branch. Source: the undocumented
  `/api/oauth/usage` that Claude Code's /usage reads, else the `anthropic-ratelimit-unified-*` headers of a 1-token Haiku call.
- **Live bar:** `engine/live_push.sh` force-pushes `live.json` (stage, agent, progress, account, trail) as the only commit of the
  `live` branch every ~40 s during a run; the app polls it (20 s while something runs, 90 s idle) together with the request
  files and blocked jobs (`studio/jobs/*.json` `status: blocked`). Agents report with `jobs.py stage … --agent <who> --progress "n/m"`.
- `/run-due` (no scheduled task calls it: by hand, or a one-shot task made for that item) runs only reels and custom items; carousel kinds belong to the GitHub scheduler + RM kick.

**Setup for the second account:** on each account run `claude setup-token`, then Finance_Repo → Settings → Secrets and variables →
Actions → New repository secret: `CLAUDE_TOKEN_A` (first account) and `CLAUDE_TOKEN_B` (second). Nothing else changes; until then
the original secret is used alone.

## 2026-11-27 additions
- **Study from the app:** RM Inbox → **References** (its own tab). The hourly scheduler (`schedule.py github-queue`) queues one build-now request of kind `study` whenever `references/index.json` has unstudied or re-routed cards and no study request is waiting; build-now pulls the reference videos from LFS and runs `/study`.
- **Cover art picker:** Pre & Post → Choose cover art writes the same `studio/artwork/bm-<id>-<slot>/` as before, in one commit per choice (the old one deleted in the same commit); "No cover art" deletes it.

## Deep dives — four posts a day (editor 2026-11-27)
Pre-market 07:00 · **midday deep dive** (menu 11:30 → build 12:30, every day) · post-market 15:20 · **evening deep dive** (menu 18:30 → build 19:30),
market days (midday: every day). The agenda, the usually-not-a-repeat rule (the day's big story is the exception), the 8-slide format and the account plan: **`studio/schedule/DEEPDIVE.md`**.
- Runs: `recurring.json` ids `midday-menu`, `midday`, `evening-menu`, `evening` (kinds `menu`, `midday`, `evening`; `account` = the
  preferred Claude account); `schedule.yml` fires at 11:33 / 12:33 (every day) and 18:33 / 19:33 IST; build-now runs them
  (`/deepdive-menu`, `/deepdive`).
- Menu file `news/deepdive/<date>/<midday|evening>.json` (DEEPDIVE §4). RM Inbox → Pre & Post shows it: **Build this** writes
  `status: chosen`, `chosen`, `note`, `chosen_at` and a build request (`kind: midday|evening`, slug `<edition>-<date>`) in one commit;
  **Skip today** writes `status: skipped`. At the build time `schedule.py github-queue` → `deepdive_skip`: chosen/building/built/skipped
  → nothing; else `status: auto`, `chosen = top` → build. Evening only: every account < 15 % weekly → skipped.
- The app's Midday / Evening switch sets `enabled` on both runs of that edition (menu + build).
- Accounts: `engine/claude_run.sh` reads usage first (`engine/claude_usage.py`), then `accounts.py order` → the account with the most weekly usage left first (editor 2026-11-29; `prefer` is ignored).

## Two clocks (E-057, 2026-11-27)

GitHub drops most scheduled-workflow events (27 Nov: `schedule.yml` ran twice in ~20 expected slots; the 15:20 post-market
timer and the 10:30/11:30 deep-dive timers never fired). So every GitHub-kind run has a second clock: the claude.ai
scheduled tasks **RM kick** (07:02, 15:22, 18:32/19:32 IST Mon–Fri; 11:32/12:32 IST every day) fire "kick" into the **RM clock** session (it has the repo and push access; a fresh scheduled session has neither) — ids in `scheduler.json`, re-created 2026-11-27, E-059 run `engine/kick.sh`, which does what
`schedule.yml` does — `schedule.py ingest` + `github-queue` — and pushes the queue as a `schedule: kick` commit on a
claude/ branch; the automerge Action merges it into main and starts build-now. Both clocks are idempotent
(`studio/schedule/runs/<date>-<id>.json`), so whichever fires first wins and the other queues nothing.
`python3 engine/schedule.py missed` lists today's runs whose window closed unqueued; kick.sh prints it every time.

## Production models (editor 2026-12-04 — one routing, no groups)

**DeepSeek budget per post** (editor 2026-12-18): $0.20 ceiling for DeepSeek per completed post, retries and failed attempts
included; target $0.08–0.12. `engine/post_budget.py` reads the billed spend of every run of the post (balance deltas) and a
calibrated estimate for the run in progress; the relay (`engine/deepseek_proxy.py`) refuses requests past the ceiling and optional
work past $0.12, and the engine finishes the post. Images are tracked apart and reported combined:
`python3 engine/post_budget.py report [YYYY-MM]`. Repairs are the engine's (`engine/repair.py`: no-AI fixes, then one tool-free
call per slide for copy; mandatory gates in `studio/audit-classes.json`); a worker fix stage runs only after it, ≤ 40 calls.
The work never moves to Claude or GPT when the budget runs out.

`studio/model-routing.json` is the only routing. Every Build now request (pre-market, midday, post-market, evening, menus,
revisions, resumes — scheduled or from Studio buttons) runs it:

| Role | Model |
| --- | --- |
| Carousel cover, palette and visual strategy in one call. Standalone poster artist and colorist retain their own stages. | Claude Opus (Claude account pool; Codex Astra only if the pool is rate-limited) |
| **Planner** (editor 2026-12-09: "Claude/Codex should delegate jobs to Deepseek … sonnet doing minimal actual code reading … passes intention and plan with very well worded instructions to DS who actually does all the work … if sonnet is full > Sol can work and vice versa"): reads the job, writes short stage briefs (copy briefs per slide with VOICE.md lines), reviews Flash's reports and every line (`engine/copy_lines.py`), keeps the ledger | **Codex Sol first** (editor 2026-12-17: "Sol first as planner" — the Sonnet planner was 13–24 % of a Claude session a post) → Claude Sonnet (accounts by weekly usage left) only when Sol is limited; DeepSeek balance empty and Sol limited → parked until Sol resets, never the Claude coordinator (`primary.planner_order`; `engine/studio_run.sh` → `engine/planner_studio_run.sh`); both limited → parked until the earliest reset |
| **Workers**: every build step — facts, the words (storyteller stage), slides 2 onward, assets, Seedream/Seedance requests, layouts, renders, audits, fixes, desks, spacing, freshness | **DeepSeek Flash** (back from 2026-12-17 evening — the one Haiku day cost 26–31M Claude tokens a post, 108 % of a session for postmarket-2026-12-17, and its workers could not reach Seedream; `primary.workers.provider`, `RM_WORKERS=claude` still switches one run to Haiku). DeepSeek Flash, a fresh small context per stage (`engine/flash_agent.py`: our own tool loop, append-only history, tool output capped at 2.5 k chars, one deep trim past 90 k chars, a fresh context every 50 calls with a hand-over, a gate failing 3 audits sent back to the planner — E-094, E-106); Flash down → the old Sol coordinator (`engine/codex_studio_run.sh`, words on Claude Sonnet via the role server); Sol at its limit → the Claude Sonnet fallback |
| **Top 5 now** (Market Now) | DeepSeek Flash (`engine/flash_run.sh`), Sol if Flash fails |
| reel builder | DeepSeek Flash |

How much Claude a post uses: `python3 engine/claude_share.py` (per run: Claude tokens and session % for words / Opus / other,
Flash tokens and spend, images).

Claude limit is spent only where Opus is needed. The roles come from each agent's `model:` line in `.claude/agents/`
(`opus` → Opus route, `sonnet` → Sol, `haiku` → DeepSeek). A fresh request tries Opus again; if neither Opus nor Astra can
finish, the queue saves the work and retries after a provider resets. Secrets: the Claude tokens, `CODEX_AUTH_JSON`, `DEEPSEEK_API_KEY`.

### When Sol is rate-limited — the Claude Sonnet fallback (editor 2026-12-07)

If Codex Sol hits its usage limit (mid-run, or its quota is already spent when the run starts), the same request does not park
until Sol resets: the workflow's **Fallback — Claude Sonnet** step (`engine/claude_studio_run.sh`) takes it over at once.

1. **Who does Sol's work:** a Claude Sonnet coordinator runs the same prompt (`engine/studio_prompt.py … claude`). Every role Sol
   had (`model: sonnet` in `.claude/agents/`) is a native Claude subagent on Sonnet. Opus roles (poster-artist, colorist), DeepSeek
   and Seedream still go through the role server, unchanged. It continues from the job ledger and never redoes a finished stage
   or a finished Seedream asset; the Seedream provenance check still applies.
2. **Which Claude account:** `ACCOUNT_POLICY=weekly-left` — the account with the **most weekly usage left first** (a spent 5-hour
   window goes after the ones that can start), then, if it hits its limit, the next most, and the one with the **least weekly
   usage left last**. This policy is for the fallback only; other Claude runs keep the deadline/balance ranking.
3. **Everything limited:** Sol and every Claude account at their limits → the request is `limited` with `retry_at` = the earliest
   moment Sol *or* any Claude account is free; the queue's `:00/:11/:41` cron and every RM kick pick it up then.
4. **Late handover:** with under ~20 min left of the 150-min job the request is parked for 15 min instead; the next run continues
   on Claude Sonnet. A failure of the fallback that is not a limit is recorded as `failed` with its reason.
5. **Record:** the request gets `coordinator_used: claude-sonnet`; `studio/model-routing.json` → `coordinator_fallback` names the model.
6. **Skip a spent Sol:** `codex_studio_run.sh` checks Sol's quota snapshot first; at 0 % left it exits at once so the fallback starts
   without a doomed Sol turn.

## Post usage analytics

At 02:00 IST the usage workflow refreshes the provider readings it can access, and Build now
checks for queued work and retries whose reset has passed. Edition schedules still govern
when new pre-market, midday, post-market, and evening requests are created.

Studio → Analytics reads monthly JSON ledgers at `studio/model-usage/YYYY-MM.json`. Each receipt
records its triggering action, process, phase, time, outcome, model readings and role where observed.
Build requests use their request ID and attempt as a stable key. Chat also records each escalation
call. A live build is counted once when its finished receipt appears. The older rolling ledger,
`studio/carousel-usage.json`, remains readable for historical data and older clients.

RM Inbox actions that consume models include Build now, cover selection, edit, fix, rating, retry,
answering a blocked job, subject suggestions, Top 5, and Studio Chat. Learning Center submissions
carry their source action into the scheduled study. When several references are studied together,
the receipt lists all their source actions and counts the batch once. Scheduled jobs and GitHub
provider trials are also recorded. Browsing, copying, saving bookmarks and other controls that do
not start model work add no usage. Receipts omit prompts, attachments and credentials.

For a week-over-week report, pass two inclusive date ranges in IST:

```sh
python3 engine/usage_report.py 2026-12-07 2026-12-13 --compare 2026-11-30 2026-12-06
```

The report groups by action, process and phase, with model and role totals inside each group.
Token totals, observed quota, older estimates, and credit spend use separate fields. Missing
measurements remain visible through sample counts.

The dedicated Codex account is shared by Build Now, Studio Chat, Top 5 and provider trials. Their
jobs use the same GitHub Actions concurrency queue. They run one at a time, and up to 100 jobs
can wait. Keep other clients off that dedicated login while measurements are in use. GitHub
cannot serialize activity outside this repository.

The studio runner samples the account immediately before and after its Codex work. The
`codex-account` row records a measured 5-hour quota percentage only when both samples have the
same reset time and the remaining quota did not increase. If the window resets or a reading is
missing, the attempt shows the reason and remains in the coverage count. Totals sum the measured
attempts in percentage points. The dashboard average uses fully measured posts.

Sol and Astra rows carry countable tokens from their turn and session logs. The collector takes
one source for each thread, uses cumulative deltas for session logs and flags gaps it can detect.
The measured account quota stays at the account level. Legacy model quota attributions and
unallocated percentages remain visible as historical data and do not enter new account totals.
Live builds show tokens collected so far and wait for the final quota reading.

Claude keeps its separately measured 5-hour usage. The app labels mixed-model estimates when it
splits a Claude reading using provider-reported model cost weights. DeepSeek records API tokens
and the observed balance change in its original currency.

## Turning posts off · artwork from bookmarks · Claude accounts (editor 2026-11-27)

- **No "skip a day"** (removed, editor 2026-11-27: "Remove skips a day thing. If something off had to be done we will do it
  from 4 different posts"): to stop a post, use that post's own switch in RM Inbox → Pre & Post (pre-market, midday deep dive,
  post-market, evening deep dive → `recurring.json` `enabled`); a deep dive can also be skipped for today from its menu.
  `studio/schedule/pause.json` is gone and nothing reads it.
- **Artwork = bookmarks:** a scheduled run takes the editor's pick, else the oldest unused bookmark picture — never one that
  was used before. None left → no artwork (code-built cover) and `studio/artwork/status.json` `missed` + `exhausted`, which
  RM Inbox shows as a notification at the top. The "shelf" (`studio/artwork/`) is only the copy of the picture a post took.
- **Accounts:** `main` = **Account Google**, `B` = **Account Outlook**, `A` if ever added. Each request starts on the
  account with the most **weekly** usage left (editor 2026-11-29; ties → more 5-hour window left, a spent 5-hour window goes
  after); a usage
  limit mid-run → the same task continues on the next account from the files on disk; every account limited and the first
  reset ≤ 40 min away → the run waits for it; otherwise the request is parked until its reset and restarted by the build-now
  cron or the RM kick (`engine/kick.sh` nudges parked requests whose reset has passed).
- **RM Inbox → Artwork** (editor 2026-11-27): two sections only, Not used / Used (screenshots and uploads are the same). **Use again**
  sets that bookmark's `studio/artwork/*/art.json` to `status: released`, `released_by: editor`; the picker offers it again and
  `art settle` never flips it back.
- **Build now with a link** (pre, post, midday, evening): the request carries `link` and a note starting "Editor's story link: <url>";
  deep dives build that story instead of the menu pick, pre/post include it as a must-include story; cover art chosen for that run
  (slot premarket|postmarket|midday|evening) is in `art auto` picks.

## Palette library (RM Inbox → Artwork → Palettes, editor 2026-11-29)

> "install a section of colour palette which has been downloaded by agent … a button that I can ss a palette and upload for it to be
> considered in the palette choices … mention the source of it where it was saved from"
- **Read:** `studio/palettes/library.json` (raw; it outgrows the contents API's 1 MB) → `palettes[]` = `{id, name, hex[], tags, url,
  first_seen, last_seen, days_trending, best_rank, likes, used_by[{slug, date}], source{name, page, url, via[, file]}[, editor, upload,
  note, one_hue, removed]}` (no `tags` since 2026-11-29). `source.name` = `Coolors` · `Color Hunt` · `Your screenshot`; `source.via` =
  `daily run` · `daily top 20` / `palette search for …` (older Coolors) · `editor upload`. `days_trending` = days on any source's list,
  `best_rank` = best position on one.
- **Upload:** one commit, straight in (no queue, no Action): `studio/palettes/uploads/<id>/shot.jpg` + `palette.json` =
  `{"id", "name", "note", "hex": ["#RRGGBB", …], "file": "shot.jpg", "added": ISO, "by": "rm-inbox"}`; id = `YYYYMMDD-HHMMSS-<name
  slug>` (IST). The page reads the colours off the shot (the editor can drop/add swatches); `hex` may be empty — the engine then reads
  them itself. Every `engine/palette_seeds.py` run (`lib_load`, e.g. the RM kick's `daily`) joins new uploads to the library
  (`editor: true`, `upload: <id>`, tag `editor`), ranked above trending palettes for every post. Until then the page shows the upload
  as "waiting". From the chat: `python3 engine/palette_seeds.py upload <image> [--name] [--note] [--hex]`.
- **Delete** (every palette — editor 2026-11-29: "option if i want to delete a pallate shortlisted by agent"): an unused upload
  of the editor's → the page deletes its folder, the engine drops the entry. Any other palette (agent-saved, or an upload a post
  used) → the page appends `{id, name, hex[], at, by: "rm-inbox", note}` to `studio/palettes/removed.json` `{"removed": [...]}`
  (read fresh, one commit) and hides it at once (match on `hex`). Every `palette_seeds.py` run drops it from the library (kept,
  flagged `"removed": true`, if a post used it), never saves it again from Coolors, and never offers it to a post. From the chat:
  `python3 engine/palette_seeds.py remove <id>`.
- **Quality** (editor 2026-11-29: "some palettes are of same colour … I would usually want at least one colour to be different or of
  contrast"): the engine saves a palette only if it has a contrasting colour (two hues ≥ 60° apart and ΔE ≥ 30, or a strong colour
  against a neutral ≥ 30 lightness away; an all-dark low-range set fails). A palette whose colours all sit within ΔE 10 of a saved
  one refreshes that one instead of being added. Tag pages keep their top 10 qualifying palettes, the daily run the top 20
  qualifying. `palette_seeds.py tidy` cleans the library: near-duplicates merge into the first-saved id (`library.json` `merged`
  `{old id: kept id}`, posts' `used_by` move with them) and one-hue palettes leave (a used one stays, flagged `"one_hue": true` —
  the page hides it like `removed`). Editor uploads are never filtered or merged.
- **Sources + audit** (editor 2026-11-29: "add color hunt"; "audit … after 3 days sourcing of palettes is working fine and in the existing
  library no one source palettes are more or less"): the daily run reads Coolors trending (top 20) and Color Hunt (popular week · month
  top 10 · new top 5), halving an over-share source and topping up a short one from its back catalogue. `daily/<date>.json` =
  `{date, fetched, sources: {<name>: {ok, seen, saved, new, lists}}, mix: {<name>: n}, palettes: [{source, list, rank, id, name, hex,
  url, likes}]}`. `studio/palettes/audit.json` = `{date, ok, every_days: 3, mix, rows: ["✓ …" | "✗ …"]}` — written every 3 days by
  `palette_seeds.py audit` (RM kick); the page shows it above the list. Seeds carry no tags.

## Pop-culture shelf (RM Inbox → Artwork → Pop culture, editor 2026-11-28)

The page writes straight to `studio/popculture/<id>/` in one commit (no queue, no Action), like bookmarks:
- `cue.json` = `{"id", "name", "note", "images": ["01.jpg", …], "added": ISO, "by": "rm-inbox", "archived": false, "uses": []}`;
  id = `YYYYMMDD-HHMMSS-<name slug>` (IST). Pictures `01.jpg …` beside it.
- The page may set `archived` true/false and delete a cue folder that has no `uses`; it never edits `uses` (the engine owns them:
  `{slug, date, status: picked|used, how}`).
- State shown: archived → Archived · a `picked` use → In progress (<slug>) · last `used` date + `cooldown_days`
  (`studio/popculture/config.json`, default 14) in the future → Used <date> · back <date> · else Ready.
Engine and rules: `engine/popculture.py`, `studio/POPCULTURE.md`.

## Creative trials (RM Inbox → Studio → Trials, Archit 2026-12-30)

- Finished experiments, apart from the feed: `studio/creative-trials/index.json` `{version, trials: [...]}` and one folder of pictures per trial. Written only by
  `python3 engine/creative_trials.py add entry.json <folder>`; `check` proves that every file is there and that no trial stands in a register of the feed (previews, usage, palettes, sameness, schedule).
- Everything this work makes goes in, demonstrations as well (Archit 2026-12-30). One that no model directed carries `kind: "Offline demonstration"`, a title that starts with "Demonstration:" and a `certification` that says what it did not go through; without `kind` it is an experiment built by the engine.
- A trial: `slug, title, subject, when, finished, certified, certification, editorial, slides [{type image|video, src, poster?}], grid, covers [{id, src, idea, chosen}], film? {src, used, note}, corrections [{slide, src, why}],
  influence, references [{id, src, verdict, what?}], cost {tokens, target_tokens, usd, target_usd, runs, attempts [{at, ended, tokens, usd}]}`. Paths are relative to `studio/creative-trials/`; a saved artwork is named by its path under `bookmarks/` and never copied.
- Two scorecards on every trial, never added up into one (Archit 2027-01-01): `scores {copy {by, about, rows [{what, mark, slides, why}]}, visual {same}, reader {score, of, version this|earlier|unknown, current, note, read? {render, text?}}}`, written by `creative_trials.py score scores.json`. Marks:
  good, partial, weak, hold, unknown; each but unknown names its slides. A reader's score counts only for the slides it was given to: `read.render` is the mark of those slides (`creative_trials.py mark <slug>`), `version` and `current` are worked out from the files at `score` and again at `check`, never taken from the entry; no proof is `unknown`. `check` refuses a trial without them.
- The page only shows them: no publish, share, schedule, fix or delete there, and nothing in Analytics. A rating is one file, `ratings/<slug>.json` `{slug, verdict loved|fine|wrong, why, at}`. It starts no build and does not reach `/rate`, PLAYBOOK or the colour shelf.
- No scheduled task, workflow or publishing step reads this folder (`engine/test_creative_trials.py`).

## Notes (editor, 2026-11-30)

RM Inbox → More → Notes is a plain textpad (no checklist). The text lives in `notes/notes.txt` on `main` (private repo; nothing in the studio reads or processes it). The page keeps a copy in the browser (`rm.notes`, plus `rm.notes.base` = last synced text), commits ~15 s after typing stops and when the page is hidden, and pulls on open. Both sides changed → remote text, then `— from this device —`, then the local text; nothing is lost.
