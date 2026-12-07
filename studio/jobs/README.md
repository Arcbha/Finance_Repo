# Jobs — stories by link, and work that survives usage limits (editor, 2026-11-25)

> "I give a link and the agent reads the story from that hyperlink, from the chat as well as RM Inbox, not just screenshots — Mint website, ET website."
> "Whenever tokens get finished, after 4 hours (whatever is the time limit) the agents automatically start working again and resume where they left."

## 1 · Story by link
- **Chat:** paste the link, with or without a command (`/reel <link>`, `/carousel <link> notes…`, `/poster <link>`, or just the link + "reel"/"carousel").
  The agent runs `python3 engine/article.py <url> [--slug S] --kind reel|carousel|poster` → `news/inbox/<slug>/article.md`,
  `article.json`, `meta.json` (url, headline, `source` + `source_aliases` so `engine/source_guard.py` keeps "Mint", "ET",
  "Livemint" and the byline off screen). Then the pipeline continues as if the screenshots had been dropped in.
- **RM Inbox:** any `news/inbox/<slug>/meta.json` committed with a `"url"` (or a `news/queue/<stem>.json` =
  `{"url", "slug"?, "kind"?, "note"?}`) is read by the **news** Action (`.github/workflows/news.yml`) within a minute.
  A failure is written in plain words to `meta.json` `read_error` (queue: `<stem>.error.txt`) — screenshots are the fallback.
- **How it reads:** a plain HTTPS fetch, then a headless Chromium if the page builds the story in JavaScript. The text
  comes from the page's NewsArticle JSON-LD (Mint, ET, Business Standard, Moneycontrol, BusinessToday … publish it),
  else the `<article>` paragraphs. Paywalled/short → `PARTIAL`: ask once for screenshots of the rest. It never
  disguises itself or works around a paywall or a refusal.
- **Second sources:** `meta.json` `"leads": [urls]` → `python3 engine/article.py --leads <slug>` → `leads/NN.md`. A
  link is one source; every on-screen figure still needs two (data rules). Screenshots and links mix freely.
- **Remotion reels:** `/script <slug>` reads `news/inbox/<slug>/article*.md` as well as `reels/<slug>/assets/` screenshots.

## 2 · Auto-resume
Every multi-step run (`/reel`, `/carousel`, `/poster`, `/study`, long fixes) is a job: `studio/jobs/<id>.json`.
- **Checkpoint at every stage:** `python3 engine/jobs.py stage <id> <stage> --next "…"` commits and pushes, so a
  usage limit, a reclaimed container or a restart loses at most the stage in progress. Long renders: `jobs.py beat`.
- **Resume:** `/resume` (Claude Code or OpenCode) → `jobs.py next` finds the open job on any `claude/*` branch or
  `main`, `jobs.py adopt` merges that branch into the new session's branch, and the job's command continues at its
  stage. A job touched in the last 30 min is still running somewhere and is left alone (`RM_JOB_LEASE_MIN`).
- **Automatic restart:**
  - *GitHub runs (build-now):* continue by themselves — a usage limit moves the task to the next Claude account, or parks the
    request until the reset; build-now's :00/:11/:41 cron and every RM kick (`engine/kick.sh`) restart it. A run that fails
    another way goes once to the next account (2026-11-30). The job record gets `cost` (the run's % of a Claude 5-hour
    session, per account; studio/schedule/README.md § Session cost).
  - *Cloud chat sessions (claude.ai/code, phone) — restart by themselves* (editor 2026-11-28: "make chat runs restart
    automatically too"): a chat job that is `open` (not blocked) with no checkpoint for 60 min (`RM_JOB_STALL_MIN`) is
    handed to GitHub: `python3 engine/jobs.py autoqueue` — run by every RM kick (`engine/kick.sh`, incl. the every-2-hours
    kick) and the hourly `schedule.yml` — writes a build-now request of kind `continue` (`branch`, `from_updated`). build-now
    merges the chat's claude/ branch into main, runs `jobs.py adopt <id>` and the job's command from its stage, with account
    failover and the usage-limit wait, then lands it on main. At most 3 continues per job (then `SKIP … needs a look`). A chat
    that comes back after the hand-over is stopped by `jobs.py` itself at its next checkpoint ("build-now is continuing it"):
    it tells the editor and stops (`RM_JOBS_FORCE=1` takes it back on purpose). So in a chat: checkpoint every stage, `beat`
    during long renders, and `jobs.py block` before any question to the editor — an open job that sits silent for an hour is
    taken as stopped. (The old RM auto-resume scheduled task, `trig_01FaDVV7rsEMt3g5pD7dgc6D`, no longer exists: a fresh scheduled
    session gets no checkout.)
  - *Codespace / own computer:* `npm run autoresume` (Claude Code) or `npm run autoresume -- --agent opencode`
    — runs `/resume`, reads the reset time from the limit message ("resets 3pm", `limit reached|<epoch>`), sleeps until
    then + 2 min and runs it again, until nothing is open. OpenRouter credits don't refill with time: it retries every
    30 min until topped up. Log: `studio/jobs/autoresume.log`.
  - *Any new chat:* the SessionStart hook (`.claude/settings.json`) prints the open jobs, so the agent offers `/resume`.
- **Never automatic:** paid credits (ElevenLabs, OpenRouter), the editor's sign-offs and colour without `color.json`.
  A resumed run that reaches one does `jobs.py block <id> "<question>"`, notifies, and stops; the editor answers,
  then `/resume`.

### Daily News carousel

The Add → News form can submit `kind: "carousel"` with `newsSlides` in `meta.json`. It is an ordered array of one to seven
`{headline, content, visual}` items, where `visual` is `"infographic"` or `"background"`. The queue still uses the normal
carousel request and the renderer reads the slide inputs from the inbox metadata. See `engine/CAROUSEL.md` for the build.
