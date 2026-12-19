---
description: Run every scheduled post whose time has come (studio/schedule) — reels and custom items only (pre/post-market and deep dives go through GitHub schedule.yml + RM kick → build-now); no scheduled task calls it now — run it by hand, or from a one-shot scheduled task made for a scheduled reel/custom item.
---
Scheduled runs (editor 2026-11-25: "scheduling the backend of a post for a run in the future"). Spec: `studio/schedule/README.md`.

0. **Kick the GitHub-kind runs first** (E-057): `bash engine/kick.sh`. It queues any due premarket / postmarket / menu / midday / evening / carousel / poster run for build-now and pushes it (`schedule: kick` → automerge → build-now), so a dropped GitHub cron never loses a post. Then `git checkout` back to this session's branch if you were elsewhere. `MISSED <id>` lines → include them in the end notification.
1. `python3 engine/schedule.py ingest` (anything RM Inbox queued that the Action hasn't processed), then `python3 engine/schedule.py due`.
   Carousel, poster, premarket and postmarket runs are NOT listed: the hourly GitHub scheduler (`.github/workflows/schedule.yml` → build-now, with Claude account failover) runs them since 2026-11-26; `due` here lists reels and custom runs only.
   `NONE` → `python3 engine/jobs.py next`: `RESUME …` → run `/resume`; otherwise end silently.
2. For each `DUE` line, oldest first, one at a time:
   - `python3 engine/schedule.py start <id>` → prints the slug.
   - kind `premarket` → `/premarket <date>`.
   - kind `postmarket` → `/postmarket <date>`.
   - kind `carousel` / `poster` / `reel` → the item's `links` first (`python3 engine/article.py <url> --slug <slug> --kind <kind>` for each; the first is the story, the rest are leads), its `brief` into `news/inbox/<slug>/meta.json` notes, its `artwork` ids → `python3 engine/schedule.py art use <id> <slug>`; then `/carousel <slug>`, `/poster <slug>` or `/reel <slug>` (visual mode only, never voice).
   - kind `custom` → do what its `brief` says, within the house rules.
   - Finished → `python3 engine/schedule.py finish <id>`; failed → `finish <id> --failed "<one line>"`.
3. Unattended (a scheduled run): never spend ElevenLabs/OpenRouter credits (Seedream is pre-authorised, editor 2026-12-07), never pass an editor gate (`jobs.py block` + notify + stop that item, carry on with the next), and land each finished job with `python3 engine/jobs.py merge <slug>`. One push notification at the end: what's ready for review in RM Inbox, what's blocked and why.
