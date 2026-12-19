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

## Which model (editor 2026-12-04: Sol, not Claude)
The chat runs on **Codex Sol** through `engine/codex_run.sh` (secret `CODEX_AUTH_JSON`); Claude limit is kept for Opus creative choices.
`chat.py route` sets the effort: quick (low) greeting / one-liner · fast (medium) everyday · deep (high) app code, whole-post redo, several edits,
reasoning · max (high) an app change with several parts. The page's **Auto / Fast / Deep** switch overrides (Fast never above medium, Deep starts at high).
The agent may hand a message up itself (`ESCALATE: why` before any edit, ≤ 2 steps). At a Codex usage limit the status is `limited` and the page offers Retry.
