---
description: Studio reel — news/inbox/<slug> → script (stops for your approval) → paid VO → shot list → render → audit + critic → preview MP4
argument-hint: <slug> [approve]
---
Studio reel **$1** (HTML engine; spec `golden/MOTION-SYSTEM.md`). You are the orchestrator: you run agents and engine commands, and show the editor only what the gates need. Never write the script, the shot list or the critique yourself — that is the agents' job.

Folder: `studio/reels/$1/`. Input: `news/inbox/$1/` (screenshots + `meta.json`). If the input is missing, say so in one line and stop.

**Work out the stage from the files, then continue from there** (the command can be re-run at any point):

| State on disk | Stage |
|---|---|
| no `script.md` | A |
| `script.md` has `Status: draft` | GATE (or B if `$2` is `approve`, or the editor just wrote "approved"/"go") |
| `Status: locked`, `timings.json` missing or `"source": "estimate"` | B |
| real timings, no `shotlist.json` | C |
| `shotlist.json`, no `renders/$1.mp4` (or shotlist newer than it) | D |
| render exists, fewer than 2 `audit/critic-*.md` and the last verdict isn't PASS/ESCALATE | E |
| otherwise | F |

**A — plan.** `mkdir -p studio/reels/$1`. Run the **director** agent: "Phase A for $1". Then run `python3 engine/assets.py $1`. If an asset fails, keep its message for the gate — never substitute.

**GATE — script approval (the only stop).** Show, and nothing else:
1. The narration block from `script.md`.
2. The director's open questions (one line each) and its planned shot per line.
3. `studio/reels/$1/assets/contact.jpg`: view it, and send the file to the editor if this client can; otherwise give its path. List any failed fetches verbatim.
4. One line of cost: `Approving also runs the paid ElevenLabs take: ≈<chars> characters.` Count the characters of the narration as spoken, i.e. using alias right-hand sides.
Then stop. Edits from the editor → apply them to `script.md` and show the gate again. "approved", "go" or `/reel $1 approve` → B. That single approval is the editor's OK for the paid take (CLAUDE.md credit rule): don't ask again.

**B — lock + voice.** Set `Status: locked` in `script.md`, run `npm run vo -- $1 --studio`. On an ElevenLabs error, give the exact error in one line plus the fallback link from AGENTS.md → Audio, and stop.

**C — shot list.** Run the **director** agent: "Phase B for $1". It must end with a ✓ from `python3 engine/compile.py $1 --final`.

**D — build.** Run the **builder** agent: "build $1". It runs stills → final render → style audit. If assets fail here, stop and report them.

**E — critique loop (max 2).** Run the **critic** agent: "critique $1, loop <n>".
- PASS → F.
- FIX → run the **builder** agent with the critic's fix lines verbatim ("apply these fixes to $1: …"), then loop once more.
- ESCALATE, or loop 2 still FIX → F, with the open issues listed.
- `ENGINE:` lines are never sent to the builder. They go in the final report.

**F — report.** Keep it short:
```
$1 · <duration>s · render <s>s · audit PASS|FAIL · critic <verdict> after <n> loop(s)
preview: studio/reels/$1/renders/$1.mp4
open issues: … (or none)
tokens: director <k> · builder <k> · critic <k> · total <k>
```
Send the preview MP4 to the editor if this client can (otherwise the path is enough). Take token counts from each agent run's usage line, and also write them to `studio/reels/$1/build/run.json` as `{"tokens": {...}, "date": …}`. Then save: `npm run save -- "reel $1: preview"`. Last line: `Rate it with /rate $1 "notes" published|not-published`.
