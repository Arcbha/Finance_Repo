---
description: Resume unfinished studio work after a usage/credit limit — finds the open job in studio/jobs and continues at its stage
---
<!-- Port of .claude/commands/resume.md — keep the two in step. -->
1. Run `python3 engine/jobs.py next`. `NONE` → reply "Nothing to resume." and stop.
2. `python3 engine/jobs.py adopt <id>`, then run the job's recorded command and continue from its `stage` / `next` (don't redo finished stages). Checkpoint after every stage with `python3 engine/jobs.py stage <id> <stage> --next "…"`.
3. Never spend ElevenLabs/OpenRouter credits and never pass an editor gate in a resumed run: `python3 engine/jobs.py block <id> "<question>"` and stop. Colour needs `/color` in Claude Code → block the same way.
4. Finished → `python3 engine/jobs.py done <id>` and `npm run save -- "<slug>: resumed and finished"`.
