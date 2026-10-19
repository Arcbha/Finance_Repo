---
description: Studio — run the style audit + critic on a rendered reel, apply fixes (max 2 loops total)
argument-hint: <slug>
---
Reel `studio/reels/$1/`. It needs `renders/$1.mp4`. If that's missing, say "render first: /reel $1" and stop.
1. If `shotlist.json` is newer than the render, run the **builder** agent ("build $1") first.
2. `python3 engine/style_audit.py $1`.
3. Loop number n = (number of `audit/critic-*.md`) + 1. If n > 2, show the last critic file's verdict and open issues and stop. The two-loop limit is per reel.
4. Run the **critic** agent: "critique $1, loop n".
5. FIX → run the **builder** agent with the fix lines verbatim, then (if n = 1) go back to step 3. `ENGINE:` lines are never sent to the builder; list them for the editor.
6. Report: `critic <n>/2 · <verdict> · audit PASS|FAIL · preview studio/reels/$1/renders/$1.mp4`, open issues, tokens used. Then `npm run save -- "critique $1"`.
