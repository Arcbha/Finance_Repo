---
description: End-of-session handoff — rewrite studio/STATE.md so the next chat starts with full context, then save and merge
---
Run this before a long break, when the chat feels long, or when the editor says "wrap up".

1. Rewrite `studio/STATE.md` (≤ 80 lines, same sections): standing decisions (add any new one the editor gave this session, in their words), the reels table (stage, audit/critic, one-line note, next action), open items, anything half-done and exactly how to resume it.
2. Every taste verdict or rule the editor gave this session that isn't yet in `studio/PLAYBOOK.md` → add it there (P = policy, T = taste), one line each, with the date and the editor's words. Chat is not memory; the repo is.
3. Any new visual device not yet in `studio/novelty.json` → add it.
4. `python3 engine/tokens.py` — refresh the token ledger (studio/TOKENS.md).
4b. `python3 engine/rules_check.py` — every rule changed this session still agrees with the others and with the engine (times vs clocks, formats and limits vs gates, retired names); fix every ✗ before the commit. A new rule with a number, time or name written in more than one place → add a check there.
5. Commit (`npm run save -- "handoff: <one line>"` or git), open a PR from the claude/ branch and merge it into main.
6. Reply in 3 lines: what's done, what's next, what the editor needs to do (if anything).
