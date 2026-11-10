---
description: Studio — run the style audit + critic, pacer and transitioner on a rendered reel, apply fixes (max 2 loops total)
argument-hint: <slug>
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Reel `studio/reels/$1/`. It needs `renders/$1.mp4`. If that's missing, say "render first: /reel $1" and stop.
1. If `shotlist.json` is newer than the render, run the **builder** agent ("build $1") first.
2. `python3 engine/style_audit.py $1`.
3. Loop number n = (number of `audit/critic-*.md`) + 1. If n > 2, show the last critic file's verdict and open issues and stop. The two-loop limit is per reel.
4. Run three judges in parallel (one message): the **critic** ("critique $1, loop n"), the **pacer** ("check $1, loop n") and the **transitioner** ("check $1, loop n").
5. Any FIX → merge the fix lines (critic ≤ 5, pacer ≤ 3, transitioner ≤ 3; a pacer/transitioner fix that contradicts a critic fix on the same shot is dropped and noted), run the **builder** agent once with all of them verbatim, then (if n = 1) go back to step 3. `SHOT:` → director, `ENGINE:` lines are never sent to the builder; list them for the editor.
6. Report: `critic <n>/2 · <verdict> · pacing <verdict> · transitions <verdict> · audit PASS|FAIL · preview studio/reels/$1/renders/$1.mp4`, open issues, tokens used. Then `npm run save -- "critique $1"`.
