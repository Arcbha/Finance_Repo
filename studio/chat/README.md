# RM Inbox chat (editor 2026-12-01)

Chat with Claude inside the app (tab **Chat**). The page is static, so a message is a file and a GitHub Action answers it.
Engine: `engine/chat.py` · workflow `.github/workflows/chat.yml` · prompt `engine/prompts/chat.md`.

    studio/chat/<thread>/m-<IST yyyymmdd-HHMMSS>-<hex3>.json
        {id, thread, text, images:[file names next to it], mode: auto|fast|deep, added, status: pending, by: "rm-inbox"}   ← the page writes this
        …then the Action adds: status running|done|failed|limited, reply, account, why, model, model_word, tier, routed, route_why,
           escalated:[{from, why}], actions:[{kind: revise|pop|app|app-queued|studio, …}], retry_at, error, finished
    studio/chat/<thread>/m-….<n>.jpg     pictures attached to the message (the agent looks at them)
    studio/chat/<thread>/thread.json     {id, updated, messages:[…last 40…]} — written by chat.py only; the page reads this
    studio/chat/app-requests.json        app changes asked for while no RM_INBOX_TOKEN exists (a chat session does them)

The page only ever creates message files; `chat.py` is the one writer of everything else. A new chat = a new thread id.

## What a message can do
- **Answer** a question about the studio.
- **Edit a post in Studio** → a `revise` build request (`studio/schedule/build/`), so the full pipeline, agents and gates run (live bar shows it).
- **Save a pop-culture reference** → `studio/popculture/<id>/cue.json` (`engine/popculture.py add`).
- **Change the app** → edits `rm-inbox/` (checked out when the secret `RM_INBOX_TOKEN` exists: fine-grained PAT, Contents read/write on
  `Arcbha/rm-inbox`), `node --check`, pushed to `main` (Pages). A failed check goes to branch `chat-<id>` instead. No secret → queued in `app-requests.json`.

## Which Claude account (smart selection)
`engine/accounts.py rank()`, the same order every GitHub run uses (`explain` prints the reasons; `python3 -m unittest engine.test_accounts`):
1. **Weekly deadline first** — weekly % left ÷ hours until the weekly reset ("pressure"): use what is about to refill first.
2. **Equal → balance** — pressures within 20 %: the open 5-hour window keeps going, then the account with more weekly left, so both run dry together.
3. **Stagger the 5-hour windows** — never open two windows together; at < 25 % left a window hands over to the other account (if it has ≥ 40 %),
   so one is always fresh when the other runs out; a spent window (< 5 %) goes last.
A failure or a limit moves the message to the next account (`claude_run.sh`); chat never waits for a limited account (`CLAUDE_RUN_NOWAIT`) — status `limited`, the page offers Retry.

## Which model
`chat.py route`: quick (Haiku 5.5) greeting / one-liner · fast (Sonnet 5.5) everyday · deep (Opus 5.5) app code, whole-post redo, several edits, reasoning ·
max (Fable 5.2) an app change with several parts. The page's **Auto / Fast / Deep** switch overrides (Fast never goes above Sonnet, Deep starts at Opus).
The agent may hand a message up itself (`ESCALATE: why` before any edit, ≤ 2 steps); a model an account can't use steps one tier down. Page shows model + account on every reply.
