---
description: Resume unfinished studio work after a usage limit, a reclaimed container or a restart — finds the open job in studio/jobs (on any branch), merges its work and continues at its stage.
argument-hint: "[job id]"
---
Resume (editor 2026-11-25: "after the time limit the agents automatically start working again and resume where they left"). Rules: `studio/jobs/README.md`. A chat job left silent for an hour is also continued on GitHub by itself (`jobs.py autoqueue` → build-now `continue`); `/resume` is for continuing it here on purpose.

1. `python3 engine/jobs.py next` (with `$1`: `python3 engine/jobs.py list` and take job `$1`).
   - `NONE` → reply `Nothing to resume.` plus any BLOCKED job from `python3 engine/jobs.py brief` (its question, one line each). Stop.
   - `NONE (still running elsewhere …)` → another session holds it (touched < 30 min ago). Reply in one line and stop.
2. `python3 engine/jobs.py adopt <id>` — merges the job's branch into this session's branch and takes the job over. A merge conflict → stop and show it.
3. Continue the job: run its `command` exactly as recorded (e.g. the `reel` skill with `<slug> <mode>`). Those commands work out their stage from the files on disk; the ledger's `stage` and `next` say where the last session stopped — start there, don't redo finished stages, and keep checkpointing (`jobs.py stage …`) as the command says.
4. Nobody may be watching (a scheduled run): never spend ElevenLabs/OpenRouter credits (Seedream via `engine/seedream.py` is pre-authorised, editor 2026-12-07) and never pass an editor gate. When the work reaches one, `python3 engine/jobs.py block <id> "<the question>"`, send a push notification if you can (one line: job, what it needs), and stop.
5. Job finished → `python3 engine/jobs.py done <id>`, PR + merge as usual (a scheduled run has no GitHub tools → `python3 engine/jobs.py merge <id>`, the automerge Action lands it on main), then `python3 engine/jobs.py next` once more: another open job → continue it; none → stop.
