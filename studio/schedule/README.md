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
| Daily runs | `studio/schedule/recurring.json` — `premarket`: Mon–Fri 07:45 IST · `postmarket`: Mon–Fri 17:45 IST (off until switched on); both skip `market-holidays.json` | same |
| Pre-market news | `news/morning/<date>/candidates.{json,md}` (ET + Mint RSS, Google News searches since the last 15:30 close; feeds and weights in `morning.json`) | `engine/morning.py gather` |
| The clock | **RM scheduler** scheduled task: 07:45 · 12:45 · 17:45 · 21:45 IST → fresh cloud session → `/run-due` | id in `studio/schedule/scheduler.json` |
| Landing on main | unattended runs call `jobs.py merge <slug>` → `.github/workflows/automerge.yml` merges the branch | RM Inbox previews read main |

- **07:45 IST, market days:** `/premarket` → gather → the storyteller picks 4–5 (global cues, flows, stocks in focus, macro,
  IPOs; two sources each; no buy/sell calls) → today's saved artwork goes in (cover / WILD / slide) → `/carousel` end to end →
  preview in RM Inbox → push notification "Pre-market post ready for review", aimed at ≈ 9:00 before the 9:15 open.
  Starts 07:45 rather than 08:00 so the carousel is ready before the open.
- **17:45 IST, market days (when on):** `/postmarket` → `morning.py gather --session post` (news since the 09:15 open) → the session's
  4–5 events + tomorrow's set-up → artwork with `slot: postmarket` → `/carousel postmarket-<date>`.
- **Any other scheduled run** starts at the first scheduler slot after its time (≤ 5 h late at most; 12:45/17:45/21:45 IST).
  Scheduled from the chat, it also gets its own one-shot scheduled task at the exact minute.
- Nothing is ever posted to Instagram by itself, and no credits are spent: voice, paid SFX and editor sign-offs stop the
  run with a question (`jobs.py block`) and a push notification. Usage limit mid-run → RM auto-resume continues it.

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
Changing the morning time there also needs the RM scheduler task moved (ask Claude) — the clock fires at 07:45 / 12:45 / 17:45 / 21:45 IST.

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
- No voice, no paid media, no posting; gates are fixed by the command's loops, never weakened.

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
