---
description: Studio reel — news/inbox/<slug> → script (your approval) → visual preview on free estimated timings → audit + critic. Voice comes later with "/reel <slug> voice".
argument-hint: <slug> [approve | voice]
---
Studio reel **$1** (HTML engine; spec `golden/MOTION-SYSTEM.md`). You orchestrate: you run the agents and engine commands, and show the editor only what the gates need. Never write the script, the shot list or the critique yourself.

Folder: `studio/reels/$1/`. Input: `news/inbox/$1/` (screenshots + `meta.json`). If it is missing, say so in one line and stop.

Two modes. **Visual** (default) never spends credits. **Voice** (`$2` = `voice`) runs later, once the visuals are signed off.

## Visual mode — work out the stage from the files, then continue

| State on disk | Stage |
|---|---|
| no `script.md` | A |
| `script.md` has `Status: draft` | GATE (or B if `$2` is `approve`, or the editor just wrote "approved"/"go") |
| `Status: approved`, no `timings.json` (or script newer than it) | B |
| estimated timings, no `shotlist.json` | C |
| `shotlist.json`, no `renders/$1.mp4` (or shotlist newer than it) | D |
| render exists, fewer than 2 `audit/critic-*.md` and the last verdict isn't PASS/ESCALATE | E |
| otherwise | F |

**A — plan.** `mkdir -p studio/reels/$1`. Run the **director** agent: "Phase A for $1". Then `python3 engine/assets.py $1`. If an asset fails, keep its message for the gate; never substitute.

**GATE — script approval.** Show, and nothing else:
1. The narration block from `script.md`.
2. The director's open questions (one line each) and its planned shot per line.
3. `studio/reels/$1/assets/contact.jpg`: view it, and send the file to the editor if this client can; otherwise give its path. List any failed fetches verbatim.
Then stop. Edits → apply them to `script.md`, re-run assets if the asset list changed, show the gate again. "approved"/"go" → set `Status: approved` → B.

**B — free timings.** `npm run vo -- $1 --studio --estimate`. This makes no API call and spends no credits.

**C — shot list.** Run the **director** agent: "Phase B (visual) for $1". It must end with a ✓ from `python3 engine/compile.py $1`.

**D — build.** Run the **builder** agent: "build $1 (visual preview)". It runs stills → `render.py $1 final --allow-estimate` → style audit. Every frame is stamped PREVIEW · ESTIMATED TIMING.

**E — critique loop (max 2).** Run the **critic** agent: "critique $1, loop <n>".
- PASS → F.
- FIX → run the **builder** agent with the fix lines verbatim, then loop once more.
- ESCALATE, or loop 2 still FIX → F, with the issues listed.
- `ENGINE:` lines never go to the builder.

**F — report.**
```
$1 · visual preview (estimated timing) · <duration>s · render <s>s · audit PASS|FAIL · critic <verdict> after <n> loop(s)
preview: studio/reels/$1/renders/$1.mp4
open issues: … (or none)
tokens: director <k> · builder <k> · critic <k> · total <k>
```
Send the preview if this client can, otherwise give the path. Write the token counts to `build/run.json` (`{"visual": {"tokens": {...}, "date": …}}`). Then `npm run save -- "reel $1: visual preview"`. Last line: `Visuals OK? Voice later: /reel $1 voice · or rate the visuals: /rate $1 "notes" not-published`.

## Voice mode — `/reel $1 voice` (only after the visuals are signed off)
1. **Ask once.** "Paid ElevenLabs take for $1: ≈<chars> characters (alias right-hand sides counted). Go?" Wait. This is the only credit question; don't ask again in this run.
2. Set `Status: locked`, run `npm run vo -- $1 --studio`. On an error, give it in one line plus the fallback link from AGENTS.md → Audio, and stop.
3. Run the **director** agent: "Phase B (voice) for $1". It re-anchors on the real take, cuts weak lines with voiceCut, and must get a ✓ from `python3 engine/compile.py $1 --final`.
4. Run the **builder** agent: "build $1 (final)". This is a normal final render with no stamp, then the style audit.
5. Critic loop as in E, with files `audit/critic-voice-<n>.md` (max 2).
6. Report as in F, with `voice` in place of `visual preview`. Save with `npm run save -- "reel $1: voiced"`. Last line: `Rate it: /rate $1 "notes" published|not-published`.
